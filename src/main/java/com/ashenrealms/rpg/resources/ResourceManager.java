package com.ashenrealms.rpg.resources;

import com.ashenrealms.rpg.combat.AppliedLoss;

import com.ashenrealms.rpg.database.DatabaseManager;
import com.ashenrealms.rpg.database.ResourceRepository;
import com.ashenrealms.rpg.stats.CharacterStats;

import com.ashenrealms.rpg.database.ShutdownResult.FlushResult;
import java.io.IOException;
import java.sql.Connection;
import java.sql.SQLException;
import java.time.Clock;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Optional;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicLong;
import java.util.concurrent.atomic.AtomicReference;
import java.util.logging.Level;
import java.util.logging.Logger;

/**
 * Centralized manager for all active characters' {@link CharacterResources} with asynchronous
 * SQLite persistence (Option A) on {@code ashen-db-worker}.
 *
 * <p>Locking & concurrency invariants (FIX A1, B1, C1, D1):
 * <ul>
 *     <li><b>Session epoch atomicity (A1):</b> {@code activeSessionEpochs} coordinates install/remove via
 *     {@code ConcurrentHashMap.compute/computeIfPresent} without performing DB I/O inside map locks.</li>
 *     <li><b>Mutation + version atomicity (B1):</b> Lock order is always {@code synchronized (entry)} BEFORE
 *     {@link CharacterResources}'s internal monitor; listeners fire after releasing {@code entry}.</li>
 *     <li><b>Bounded retry & dead-letter recovery (C1):</b> Failed writes back off exponentially and export
 *     to {@link ResourceRecoveryLog} once {@link RetryPolicy#maxAttempts()} is reached.</li>
 *     <li><b>Bounded shutdown flush (D1):</b> {@link #saveAllBlocking()} never discards failed snapshots and
 *     exports any unpersisted records to {@link ResourceRecoveryLog}.</li>
 * </ul>
 */
public final class ResourceManager {

    public static final int DEFAULT_PENDING_RETRY_WARN_THRESHOLD = 100;
    public static final int DEFAULT_PENDING_RETRY_CRITICAL_THRESHOLD = 1_000;
    private static final String PENDING_LOGOUT_FLUSH_REASON = "Pending logout flush";

    private record VersionedSave(UUID uuid, long version, StoredResources stored) {
    }

    private static final class ManagedEntry {
        long generation;
        final CharacterResources resources;
        final long sessionEpoch;
        // Connection epoch from custody admission, distinct from the resource manager's epoch.
        final long custodySession;
        volatile boolean persistedCharacter;
        private long mutationVersion;
        private long persistedVersion;

        ManagedEntry(
                CharacterResources resources,
                long sessionEpoch,
                boolean persistedCharacter,
                long initialMutationVersion,
                long initialPersistedVersion, long generation
        ) {
            this(resources, sessionEpoch, persistedCharacter, initialMutationVersion, initialPersistedVersion,
                    generation, 0);
        }

        ManagedEntry(CharacterResources resources, long sessionEpoch, boolean persistedCharacter,
                     long initialMutationVersion, long initialPersistedVersion, long generation, long custodySession) {
            this.custodySession = custodySession;
            this.generation = generation;
            this.resources = resources;
            this.sessionEpoch = sessionEpoch;
            this.persistedCharacter = persistedCharacter;
            this.mutationVersion = initialMutationVersion;
            this.persistedVersion = initialPersistedVersion;
        }

        void markMutatedLocked(long version) {
            if (version > mutationVersion) {
                mutationVersion = version;
            }
        }

        synchronized boolean isDirty() {
            return persistedCharacter && mutationVersion > persistedVersion;
        }

        synchronized VersionedSave snapshotIfDirty(long nowMillis) {
            if (!isDirty()) {
                return null;
            }
            return new VersionedSave(
                    resources.getOwnerUuid(),
                    mutationVersion,
                    StoredResources.fromSnapshot(resources.snapshot(), nowMillis).forGeneration(generation)
            );
        }

        synchronized void markPersistedUpTo(long version) {
            if (version > persistedVersion) {
                persistedVersion = version;
            }
        }
    }

    private final ResourceMaxChangePolicy maxChangePolicy;
    private final DatabaseManager databaseManager;
    private final ResourceRepository repository;
    private final Logger logger;
    private final Clock clock;
    private final RetryPolicy retryPolicy;
    private final ResourceRecoveryLog recoveryLog;

    private final Map<UUID, ManagedEntry> activeEntries = new ConcurrentHashMap<>();
    private final Map<UUID, Long> activeSessionEpochs = new ConcurrentHashMap<>();
    private final Map<UUID, PendingRetryRecord> pendingRetrySaves = new ConcurrentHashMap<>();
    private record SaveOwner(UUID id,long generation) {}
    private final Map<SaveOwner, Long> lastCommittedVersionByUuid = new ConcurrentHashMap<>();
    private final Map<SaveOwner, Long> lastDeadLetteredVersionByUuid = new ConcurrentHashMap<>();
    private final List<ResourceChangeListener> listeners = new CopyOnWriteArrayList<>();

    private final AtomicLong globalVersionClock = new AtomicLong(0L);
    private final AtomicLong epochGenerator = new AtomicLong(0L);
    private final Object deadLetterExportLock = new Object();

    private volatile boolean pendingRetryWarned;
    private volatile boolean pendingRetryCriticalWarned;
    private volatile Runnable beforeInstallHookForTest;
    private volatile Runnable beforeVersionIncrementHookForTest;

    public ResourceManager(ResourceMaxChangePolicy maxChangePolicy) {
        this(maxChangePolicy, null, null, null);
    }

    public ResourceManager(
            ResourceMaxChangePolicy maxChangePolicy,
            DatabaseManager databaseManager,
            ResourceRepository repository,
            Logger logger
    ) {
        this(maxChangePolicy, databaseManager, repository, logger, Clock.systemUTC(), RetryPolicy.defaults(), null);
    }

    public ResourceManager(
            ResourceMaxChangePolicy maxChangePolicy,
            DatabaseManager databaseManager,
            ResourceRepository repository,
            Logger logger,
            Clock clock,
            RetryPolicy retryPolicy,
            ResourceRecoveryLog recoveryLog
    ) {
        this.maxChangePolicy = maxChangePolicy != null ? maxChangePolicy : ResourceMaxChangePolicy.CLAMP_CURRENT;
        this.databaseManager = databaseManager;
        this.repository = repository;
        this.logger = logger;
        this.clock = clock != null ? clock : Clock.systemUTC();
        this.retryPolicy = retryPolicy != null ? retryPolicy : RetryPolicy.defaults();
        this.recoveryLog = recoveryLog;
    }

    /**
     * Initializes resources if absent, or syncs new maximums without refilling current values if present.
     */
    // While custody is unresolved there is no mutable entry, even for autosave.
    public record Custody(UUID owner, long generation, long session, long epoch) {}
    public record Deferred(Custody token, StoredResources stored, long retryVersion) {}
    private final Map<UUID,Custody> waiting = new ConcurrentHashMap<>();

    private final Map<UUID,Long> loading = new ConcurrentHashMap<>();

    public void openingSession(UUID id,long session) { loading.put(id,session); }
    public boolean finishOpening(UUID id,long session) { return loading.remove(id,session); }

    public boolean isCustodyPending(UUID id) {
        return loading.containsKey(id) || waiting.containsKey(id);
    }

    public Custody beginCustody(UUID id, long life, long session) {
        var token = new Custody(id, life, session, epochGenerator.incrementAndGet());
        activeSessionEpochs.compute(id, (key, old) -> {
            if (life <= 0 || session <= 0 || databaseManager.generation(id) != life ||
                    old != null || activeEntries.containsKey(id) || waiting.putIfAbsent(id, token) != null)
                throw new IllegalStateException("Unsafe resource admission");
            return token.epoch();
        });
        return token;
    }

    public boolean currentCustody(Custody token) {
        return waiting.get(token.owner()) == token && isSessionEpochCurrent(token.owner(),token.epoch())
                && databaseManager.generation(token.owner()) == token.generation()
                && !databaseManager.requiresReconciliation();
    }

    public Deferred readCustody(Connection c, Custody token) throws SQLException {
        if (!currentCustody(token)) throw new SQLException("Retired join");
        var retry = pendingRetrySaves.get(token.owner());
        if (retry != null && retry.stored().generation() == token.generation())
            return new Deferred(token, retry.stored(), retry.version());
        return new Deferred(token, repository.findByUuid(c,token.owner()).orElse(null), 0);
    }

    public boolean completeCustody(Deferred raw, long session, CharacterStats stats) {
        var token = raw.token();
        var id = token.owner();
        var stored = raw.stored();
        if (token.session() != session || !id.equals(stats.getOwnerUuid()) ||
                stored != null && (!id.equals(stored.uuid()) || stored.generation() != token.generation())) return false;
        var installed = new AtomicBoolean();
        activeSessionEpochs.computeIfPresent(id, (key, epoch) -> {
            var retry = pendingRetrySaves.get(id);
            if (!currentCustody(token) || activeEntries.containsKey(id) ||
                    retry != null && retry.stored().generation() == token.generation() &&
                    retry.version() != raw.retryVersion()) return epoch;
            var max = stats.getMaxResources();
            var restored = stored == null ? null : CharacterResources.fromStored(id,max,stored,logger);
            var value = restored == null ? new CharacterResources(id,max) : restored.resources();
            long version = globalVersionClock.updateAndGet(v -> Math.max(v,raw.retryVersion()) + 1);
            boolean clean = restored != null && !restored.repaired() && raw.retryVersion() == 0;
            activeEntries.put(id,new ManagedEntry(value,epoch,true,version,clean ? version : 0,token.generation(),token.session()));
            waiting.remove(id,token);
            installed.set(true);
            return epoch;
        });
        return installed.get();
    }

    public CharacterResources initializeOrSync(UUID uuid, CharacterStats stats) {
        Objects.requireNonNull(uuid, "uuid must not be null");
        Objects.requireNonNull(stats, "stats must not be null");

        ManagedEntry existing = activeEntries.get(uuid);
        if (existing == null) {
            long ver = globalVersionClock.incrementAndGet();
            CharacterResources created = new CharacterResources(uuid, stats.getMaxResources());
            AtomicReference<ManagedEntry> winner = new AtomicReference<>();
            activeSessionEpochs.compute(uuid, (k, existingEpoch) -> {
                if (isCustodyPending(uuid)) throw new IllegalStateException("Equipment pending");
                ManagedEntry currentEntry = activeEntries.get(uuid);
                if (currentEntry != null) {
                    winner.set(currentEntry);
                    return existingEpoch != null ? existingEpoch : currentEntry.sessionEpoch;
                }
                long epoch = existingEpoch != null ? existingEpoch : epochGenerator.incrementAndGet();
                ManagedEntry candidate = new ManagedEntry(created, epoch, false, ver, ver, 0);
                activeEntries.put(uuid, candidate);
                winner.set(candidate);
                return epoch;
            });
            if (winner.get().resources == created) {
                return created;
            }
            existing = winner.get();
        }

        syncMaxResources(uuid, stats);
        return existing.resources;
    }

    /**
     * Asynchronously loads saved resources from SQLite on {@code ashen-db-worker}, restores them
     * against recalculated maximums using {@code CLAMP_CURRENT} sanitization, or initializes & persists
     * first-time resources for persisted characters.
     */
    public CompletableFuture<CharacterResources> loadOrInitializeAsync(
            UUID uuid,
            CharacterStats stats,
            boolean persistedCharacter
    ) {
        return loadOrInitializeAsync(uuid,stats,persistedCharacter,0);
    }

    public CompletableFuture<CharacterResources> loadOrInitializeAsync(
            UUID uuid,CharacterStats stats,boolean persistedCharacter,long life) {
        if (databaseManager!=null && databaseManager.usesIdentity() &&
                (persistedCharacter ? life<=0 || life!=databaseManager.generation(uuid) : databaseManager.generation(uuid)>0))
            return CompletableFuture.failedFuture(new IllegalStateException("Stale resource load"));
        Objects.requireNonNull(uuid, "uuid must not be null");
        Objects.requireNonNull(stats, "stats must not be null");

        long epoch = epochGenerator.incrementAndGet();
        activeSessionEpochs.compute(uuid,(key,old) -> isCustodyPending(uuid) ? old : Long.valueOf(epoch));
        if (!isSessionEpochCurrent(uuid,epoch)) return CompletableFuture.completedFuture(null);


        if (persistedCharacter && databaseManager!=null && databaseManager.usesIdentity() && life<=0)
            return CompletableFuture.failedFuture(new IllegalStateException("No confirmed life"));
        if (!persistedCharacter || databaseManager == null || repository == null) {
            CharacterResources resources = new CharacterResources(uuid, stats.getMaxResources());
            if (!installEntryIfEpochCurrent(uuid, epoch, life, resources, persistedCharacter, 0L, 0L)) {
                return CompletableFuture.completedFuture(null);
            }
            return CompletableFuture.completedFuture(resources);
        }

        Map<ResourceType, Double> maxMap = stats.getMaxResources();

        return databaseManager.forGeneration(uuid,life,conn -> {
            if (!isSessionEpochCurrent(uuid, epoch)) {
                return null;
            }

            PendingRetryRecord pendingRetry = pendingRetrySaves.get(uuid);
            if (pendingRetry != null && pendingRetry.stored().generation()==life) {
                CharacterResources.RestoreResult restored = CharacterResources.fromStored(
                        uuid, maxMap, pendingRetry.stored(), logger);
                long ver = restored.repaired()
                        ? Math.max(pendingRetry.version() + 1L, globalVersionClock.incrementAndGet())
                        : pendingRetry.version();
                if (installEntryIfEpochCurrent(uuid, epoch, life, restored.resources(), true, ver, 0L)) {
                    return restored.resources();
                }
                return null;
            }

            Optional<StoredResources> storedOpt = repository.findByUuid(conn, uuid);
            if (storedOpt.isPresent()) {
                CharacterResources.RestoreResult restored = CharacterResources.fromStored(
                        uuid, maxMap, storedOpt.get(), logger);
                long ver = globalVersionClock.incrementAndGet();
                long persistedVer = restored.repaired() ? 0L : ver;
                if (installEntryIfEpochCurrent(uuid, epoch, life, restored.resources(), true, ver, persistedVer)) {
                    return restored.resources();
                }
                return null;
            }

            CharacterResources created = new CharacterResources(uuid, maxMap);
            long ver = globalVersionClock.incrementAndGet();
            long persistedVer = 0L;
            if (!isSessionEpochCurrent(uuid, epoch)) {
                return null;
            }

            try {
                if (repository.characterExists(conn, uuid)) {
                    StoredResources initial = StoredResources.fromSnapshot(created.snapshot(), clock.millis()).forGeneration(life);
                    repository.upsert(conn, initial);
                    lastCommittedVersionByUuid.merge(new SaveOwner(uuid,life), ver, Math::max);
                    persistedVer = ver;
                }
            } catch (SQLException ex) {
                logError("Failed initial resource save for " + uuid + "; keeping dirty state for retry", ex);
                StoredResources initial = StoredResources.fromSnapshot(created.snapshot(), clock.millis()).forGeneration(life);
                recordFailureForSave(new VersionedSave(uuid, ver, initial), "INITIAL_SAVE", ex.getMessage());
            }

            if (installEntryIfEpochCurrent(uuid, epoch, life, created, true, ver, persistedVer)) {
                return created;
            }
            return null;
        });
    }

    /**
     * Marks a player as having a persisted {@code players} record (e.g., after selecting initial Race),
     * syncs recalculated maximums, and persists their initial {@code character_resources} row.
     */
    public CompletableFuture<Boolean> markPersistedAndSaveAsync(UUID uuid, CharacterStats stats) {
        return markPersistedAndSaveAsync(uuid,stats,0);
    }

    public CompletableFuture<Boolean> markPersistedAndSaveAsync(UUID uuid,CharacterStats stats,long life) {
        if (isCustodyPending(uuid)) return CompletableFuture.completedFuture(false);
        Objects.requireNonNull(uuid, "uuid must not be null");
        Objects.requireNonNull(stats, "stats must not be null");

        if (databaseManager!=null && databaseManager.usesIdentity() && (life<=0 || databaseManager.generation(uuid)!=life)) return CompletableFuture.completedFuture(false);
        ManagedEntry entry = activeEntries.get(uuid);
        if (entry == null) {
            CharacterResources created = new CharacterResources(uuid, stats.getMaxResources());
            long ver = globalVersionClock.incrementAndGet();
            activeSessionEpochs.compute(uuid, (k, existingEpoch) -> {
                if (isCustodyPending(uuid)) return existingEpoch;
                long epoch = existingEpoch != null ? existingEpoch : epochGenerator.incrementAndGet();
                activeEntries.put(uuid, new ManagedEntry(created, epoch, true, ver, 0L, life));
                return epoch;
            });
        } else {
            List<ResourceMaxEvent> maxEvents = new ArrayList<>();
            synchronized (entry) {
                if (entry.generation!=0 && entry.generation!=life) return CompletableFuture.completedFuture(false);
                entry.generation = life;
                entry.persistedCharacter = true;
                applyMaxSyncLocked(entry, uuid, stats, maxEvents);
                entry.markMutatedLocked(globalVersionClock.incrementAndGet());
            }
            notifyMaxListeners(uuid, maxEvents);
        }
        return savePlayerAsync(uuid);
    }

    /**
     * Updates all 4 maximum values from {@link CharacterStats} using the configured policy
     * without auto-refilling depleted resources.
     */
    public void syncMaxResources(UUID uuid, CharacterStats stats) {
        Objects.requireNonNull(uuid, "uuid must not be null");
        Objects.requireNonNull(stats, "stats must not be null");
        syncEntry(uuid, stats, 0L, "stats");
    }

    /** Use the installed resource entry's own epoch, independent of the Paper session counter. */
    public boolean syncEquipmentMax(UUID uuid, long generation, CharacterStats stats, String reason) {
        if (generation <= 0 || !uuid.equals(stats.getOwnerUuid())) return false;
        return syncEntry(uuid, stats, generation, reason);
    }

    private boolean syncEntry(UUID uuid, CharacterStats stats, long generation, String reason) {
        ManagedEntry entry = activeEntries.get(uuid);
        if (entry == null) return false;
        double beforeHp, afterHp, oldMax, newMax;
        List<ResourceMaxEvent> maxEvents = new ArrayList<>(ResourceType.values().length);
        synchronized (entry) {
            if (activeEntries.get(uuid) != entry || !isSessionEpochCurrent(uuid, entry.sessionEpoch)
                    || (generation > 0 && entry.generation != generation)) return false;
            beforeHp = entry.resources.getCurrent(ResourceType.HP);
            oldMax = entry.resources.getMax(ResourceType.HP);
            boolean anyCurrentChanged = applyMaxSyncLocked(entry, uuid, stats, maxEvents);
            afterHp = entry.resources.getCurrent(ResourceType.HP);
            newMax = entry.resources.getMax(ResourceType.HP);
            if (anyCurrentChanged) {
                runBeforeVersionIncrementHook();
                entry.markMutatedLocked(globalVersionClock.incrementAndGet());
            }
        }
        if (logger != null && Double.compare(beforeHp, afterHp) != 0) {
            logger.info("[HP] " + reason + " owner=" + uuid + " generation=" + entry.generation
                    + " policy=" + maxChangePolicy + " current=" + beforeHp + "->" + afterHp
                    + " max=" + oldMax + "->" + newMax);
        }
        notifyMaxListeners(uuid, maxEvents);
        return activeEntries.get(uuid) == entry && isSessionEpochCurrent(uuid, entry.sessionEpoch);
    }

    public Optional<ResourceSnapshot> getSnapshot(UUID uuid) {
        if (uuid == null) {
            return Optional.empty();
        }
        ManagedEntry entry = activeEntries.get(uuid);
        return entry != null ? Optional.of(entry.resources.snapshot()) : Optional.empty();
    }

    /**
     * Reads current persisted resources for offline admin lookup or returns the live in-memory snapshot if online.
     */
    public CompletableFuture<Optional<ResourceSnapshot>> findPersistedSnapshot(UUID uuid, CharacterStats stats) {
        Objects.requireNonNull(uuid, "uuid must not be null");
        Objects.requireNonNull(stats, "stats must not be null");

        ManagedEntry entry = activeEntries.get(uuid);
        if (entry != null) {
            return CompletableFuture.completedFuture(Optional.of(entry.resources.snapshot()));
        }
        PendingRetryRecord pending = pendingRetrySaves.get(uuid);
        if (pending != null && currentOwner(pending.stored())) {
            CharacterResources.RestoreResult restored = CharacterResources.fromStored(
                    uuid, stats.getMaxResources(), pending.stored(), logger);
            return CompletableFuture.completedFuture(Optional.of(restored.resources().snapshot()));
        }
        if (databaseManager == null || repository == null || databaseManager.isShuttingDown()) {
            return CompletableFuture.completedFuture(Optional.empty());
        }
        return databaseManager.forCharacter(uuid,conn -> repository.findByUuid(conn, uuid)
                .map(stored -> CharacterResources.fromStored(uuid, stats.getMaxResources(), stored, logger)
                        .resources()
                        .snapshot()));
    }

    /** Non-custody entries still rely on the caller's live session admission check. */
    public Optional<CharacterResources> recoveryPools(UUID uuid, long generation, long session) {
        ManagedEntry entry = activeEntries.get(uuid);
        if (entry == null || session <= 0 || generation <= 0 || entry.generation != generation
                || (entry.custodySession != 0 && entry.custodySession != session)
                || !isSessionEpochCurrent(uuid, entry.sessionEpoch) || isCustodyPending(uuid))
            return Optional.empty();
        return Optional.of(entry.resources);
    }

    public Optional<CharacterResources> getResources(UUID uuid) {
        if (uuid == null) {
            return Optional.empty();
        }
        ManagedEntry entry = activeEntries.get(uuid);
        return entry != null ? Optional.of(entry.resources) : Optional.empty();
    }

    public double getCurrent(UUID uuid, ResourceType type) {
        Objects.requireNonNull(type, "type must not be null");
        ManagedEntry entry = activeEntries.get(uuid);
        return entry != null ? entry.resources.getCurrent(type) : 0.0;
    }

    public double getMax(UUID uuid, ResourceType type) {
        Objects.requireNonNull(type, "type must not be null");
        ManagedEntry entry = activeEntries.get(uuid);
        return entry != null ? entry.resources.getMax(type) : type.getMinMaximum();
    }

    public AppliedLoss applyLossUpToCurrent(UUID uuid, ResourceType type, double requested) {
        CharacterResources.validateLoss(type, requested);
        ManagedEntry entry = activeEntries.get(Objects.requireNonNull(uuid));
        if (entry == null) return new AppliedLoss(AppliedLoss.Status.UNAVAILABLE, 0, 0, 0, false);
        AppliedLoss loss;
        synchronized (entry) {
            if (activeEntries.get(uuid) != entry) return new AppliedLoss(AppliedLoss.Status.UNAVAILABLE, 0, 0, 0, false);
            loss = entry.resources.applyLossUpToCurrent(type, requested);
            if (loss.applied() > 0) {
                runBeforeVersionIncrementHook();
                entry.markMutatedLocked(globalVersionClock.incrementAndGet());
            }
        }
        if (loss.applied() > 0) {
            for (ResourceChangeListener listener : listeners) {
                listener.onResourceConsumed(uuid, type, loss.applied(), loss.after());
            }
        }
        return loss;
    }

    public ResourceOperationResult consume(UUID uuid, ResourceType type, double amount) {
        Objects.requireNonNull(uuid, "uuid must not be null");
        Objects.requireNonNull(type, "type must not be null");
        ManagedEntry entry = activeEntries.get(uuid);
        if (entry == null) {
            return ResourceOperationResult.RESOURCE_NOT_FOUND;
        }
        ResourceOperationResult result;
        double newCurrent = 0.0;
        synchronized (entry) {
            result = entry.resources.consume(type, amount);
            if (result.isSuccess()) {
                runBeforeVersionIncrementHook();
                entry.markMutatedLocked(globalVersionClock.incrementAndGet());
                newCurrent = entry.resources.getCurrent(type);
            }
        }
        if (result.isSuccess()) {
            for (ResourceChangeListener listener : listeners) {
                listener.onResourceConsumed(uuid, type, amount, newCurrent);
            }
        }
        return result;
    }

    public ResourceOperationResult restore(UUID uuid, ResourceType type, double amount) {
        return restore(uuid, type, amount, null, 0, null);
    }

    /** A passive credit is valid only for the exact live pool used in the calculation. */
    public boolean restorePassive(CharacterResources expected, long generation, ResourceSnapshot basis,
                                  ResourceType type, double amount) {
        if (expected == null || basis == null || generation <= 0 || !Double.isFinite(amount) || amount <= 0
                || !expected.getOwnerUuid().equals(basis.getOwnerUuid())) return false;
        return restore(basis.getOwnerUuid(), type, amount, expected, generation, basis).isSuccess();
    }

    private ResourceOperationResult restore(UUID uuid, ResourceType type, double amount,
                                            CharacterResources expected, long generation, ResourceSnapshot basis) {
        Objects.requireNonNull(uuid, "uuid must not be null");
        Objects.requireNonNull(type, "type must not be null");
        ManagedEntry entry = activeEntries.get(uuid);
        if (entry == null) {
            return ResourceOperationResult.RESOURCE_NOT_FOUND;
        }
        ResourceOperationResult result;
        double newCurrent = 0.0;
        synchronized (entry) {
            if (expected != null && (entry.resources != expected || activeEntries.get(uuid) != entry
                    || entry.generation != generation || !entry.persistedCharacter
                    || !isSessionEpochCurrent(uuid, entry.sessionEpoch) || isCustodyPending(uuid)
                    || databaseManager == null || databaseManager.generation(uuid) != generation
                    || expected.getCurrent(ResourceType.HP) <= 0
                    || expected.getMax(type) != basis.getMax(type)
                    || expected.getCurrent(type) != basis.getCurrent(type)
                    || amount > basis.getMax(type) - basis.getCurrent(type))) {
                return ResourceOperationResult.RESOURCE_NOT_FOUND;
            }
            result = entry.resources.restore(type, amount);
            if (result.isSuccess()) {
                runBeforeVersionIncrementHook();
                entry.markMutatedLocked(globalVersionClock.incrementAndGet());
                newCurrent = entry.resources.getCurrent(type);
            }
        }
        if (result.isSuccess()) {
            for (ResourceChangeListener listener : listeners) {
                listener.onResourceRestored(uuid, type, amount, newCurrent);
            }
        }
        return result;
    }

    public ResourceOperationResult setMax(UUID uuid, ResourceType type, double newMax) {
        Objects.requireNonNull(uuid, "uuid must not be null");
        Objects.requireNonNull(type, "type must not be null");
        ManagedEntry entry = activeEntries.get(uuid);
        if (entry == null) {
            return ResourceOperationResult.RESOURCE_NOT_FOUND;
        }
        ResourceOperationResult result;
        double clampedMax = 0.0;
        double newCurrent = 0.0;
        synchronized (entry) {
            double beforeCurrent = entry.resources.getCurrent(type);
            result = entry.resources.updateMax(type, newMax, maxChangePolicy);
            if (result.isSuccess()) {
                clampedMax = entry.resources.getMax(type);
                newCurrent = entry.resources.getCurrent(type);
                if (Double.compare(beforeCurrent, newCurrent) != 0) {
                    runBeforeVersionIncrementHook();
                    entry.markMutatedLocked(globalVersionClock.incrementAndGet());
                }
            }
        }
        if (result.isSuccess()) {
            for (ResourceChangeListener listener : listeners) {
                listener.onResourceMaxUpdated(uuid, type, clampedMax, newCurrent);
            }
        }
        return result;
    }

    /**
     * Asynchronously saves a single player's dirty resource state on {@code ashen-db-worker}.
     */
    public CompletableFuture<Boolean> savePlayerAsync(UUID uuid) {
        Objects.requireNonNull(uuid, "uuid must not be null");
        if (databaseManager == null || repository == null || databaseManager.isShuttingDown()) {
            return CompletableFuture.completedFuture(false);
        }

        ManagedEntry entry = activeEntries.get(uuid);
        long now = clock.millis();
        VersionedSave candidate = entry != null ? entry.snapshotIfDirty(now) : null;
        PendingRetryRecord retry = pendingRetrySaves.get(uuid);
        VersionedSave retrySave = retry != null && currentOwner(retry.stored()) ? new VersionedSave(retry.uuid(), retry.version(), retry.stored()) : null;
        VersionedSave selected = pickNewer(candidate, retrySave);
        if (selected == null) {
            return CompletableFuture.completedFuture(false);
        }

        return databaseManager.supplyAsync(conn -> commitSingleIfLatest(conn, selected))
                .exceptionally(ex -> {
                    logError("Failed async resource save for " + uuid, ex);
                    recordFailureForSave(selected, "SINGLE_SAVE", extractCauseMessage(ex));
                    return false;
                });
    }

    /**
     * Flushes all currently dirty active characters and retry-eligible snapshots in a SQLite batch
     * transaction on {@code ashen-db-worker}. Skips all DB I/O if nothing is eligible.
     */
    public CompletableFuture<Integer> flushDirtyAsync() {
        if (databaseManager == null || repository == null || databaseManager.isShuttingDown()) {
            return CompletableFuture.completedFuture(0);
        }

        List<VersionedSave> batch = collectDirtySaves(false);
        if (batch.isEmpty()) {
            return CompletableFuture.completedFuture(0);
        }

        return databaseManager.supplyAsync(conn -> commitBatchWithIsolation(conn, batch, "PERIODIC_FLUSH"))
                .exceptionally(ex -> {
                    String reason = extractCauseMessage(ex);
                    logError("Failed periodic dirty resource flush", ex);
                    for (VersionedSave save : batch) {
                        recordFailureForSave(save, "PERIODIC_FLUSH", reason);
                    }
                    return 0;
                });
    }

    /**
     * Atomically removes the player's active resource session and schedules an asynchronous SQLite flush
     * on {@code ashen-db-worker} if their state is dirty. Invalidates any in-flight join loads.
     */
    public CompletableFuture<Void> unloadAndSaveAsync(UUID uuid) {
        if (uuid == null) {
            return CompletableFuture.completedFuture(null);
        }
        ManagedEntry removed = removeSessionAtomic(uuid);

        long now = clock.millis();
        VersionedSave removedSave = removed != null ? removed.snapshotIfDirty(now) : null;
        PendingRetryRecord retry = pendingRetrySaves.get(uuid);
        VersionedSave retrySave = retry != null && currentOwner(retry.stored()) ? new VersionedSave(retry.uuid(), retry.version(), retry.stored()) : null;
        VersionedSave toPersist = pickNewer(removedSave, retrySave);

        if (toPersist == null || !sameGeneration(toPersist)
                || toPersist.version() <= lastDeadLetteredVersionByUuid.getOrDefault(new SaveOwner(uuid,toPersist.stored().generation()), 0L)) {
            return CompletableFuture.completedFuture(null);
        }

        // Preserve immediately in pendingRetrySaves with attemptCount=1 until DB commit succeeds,
        // or keep existing higher-attempt/newer record; prevents data loss if quit fails.
        pendingRetrySaves.compute(uuid, (k, existing) -> {
            if (!sameGeneration(toPersist) || existing!=null && existing.stored().generation()!=toPersist.stored().generation()) return existing;
            if (existing != null && existing.version() >= toPersist.version()) {
                return existing;
            }
            return new PendingRetryRecord(
                    uuid,
                    toPersist.version(),
                    toPersist.stored(),
                    1,
                    now,
                    now + retryPolicy.computeBackoffMillis(1),
                    PENDING_LOGOUT_FLUSH_REASON
            );
        });
        checkPendingRetryMemoryAlerts();

        if (databaseManager == null || repository == null || databaseManager.isShuttingDown()) {
            return CompletableFuture.completedFuture(null);
        }

        return databaseManager.runAsync(conn -> commitSingleIfLatest(conn, toPersist))
                .exceptionally(ex -> {
                    String reason = sanitizeErrorMessage(extractCauseMessage(ex));
                    logError("Failed to persist resources on logout for " + uuid + "; scheduled retry", ex);
                    long failNow = clock.millis();
                    AtomicReference<PendingRetryRecord> deadLetterCandidate = new AtomicReference<>();

                    pendingRetrySaves.compute(uuid, (k, existing) -> {
            if (!sameGeneration(toPersist) || existing!=null && existing.stored().generation()!=toPersist.stored().generation()) return existing;
                        if (existing != null && existing.version() > toPersist.version()) {
                            return existing;
                        }
                        if (toPersist.version() <= lastDeadLetteredVersionByUuid.getOrDefault(new SaveOwner(uuid,toPersist.stored().generation()), 0L)) {
                            return null;
                        }
                        int attempts = (existing != null
                                && PENDING_LOGOUT_FLUSH_REASON.equals(existing.lastFailureReason())
                                && existing.version() == toPersist.version())
                                ? 1
                                : (existing != null ? Math.min(retryPolicy.maxAttempts(), existing.attemptCount() + 1) : 1);
                        long firstFail = existing != null ? existing.firstFailedAt() : failNow;
                        if (attempts >= retryPolicy.maxAttempts()) {
                            PendingRetryRecord exhausted = new PendingRetryRecord(
                                    uuid,
                                    toPersist.version(),
                                    toPersist.stored(),
                                    retryPolicy.maxAttempts(),
                                    firstFail,
                                    failNow + retryPolicy.maxDelayMillis(),
                                    reason
                            );
                            deadLetterCandidate.set(exhausted);
                            // Keep retained in pendingRetrySaves until durable export succeeds!
                            return exhausted;
                        }
                        return new PendingRetryRecord(
                                uuid,
                                toPersist.version(),
                                toPersist.stored(),
                                attempts,
                                firstFail,
                                failNow + retryPolicy.computeBackoffMillis(attempts),
                                reason
                        );
                    });

                    checkPendingRetryMemoryAlerts();
                    PendingRetryRecord toExport = deadLetterCandidate.get();
                    if (toExport != null) {
                        attemptDeadLetterExportAndEvict(toExport, "LOGOUT");
                    }
                    return null;
                });
    }

    /**
     * Synchronously flushes all remaining dirty and pending retry resources during plugin shutdown before
     * closing SQLite. Preserves failed snapshots and records recovery entries if any write fails.
     *
     * @return {@code true} if nothing was dirty or all dirty/retry snapshots persisted cleanly
     */
    public boolean saveAllBlocking() {
        return flushForShutdown().flushSucceeded();
    }

    public FlushResult flushForShutdown() {
        long timeoutMs = databaseManager != null
                ? databaseManager.getShutdownLockTimeoutMillis()
                : DatabaseManager.DEFAULT_LOCK_TIMEOUT_MS;
        return flushForShutdown(timeoutMs);
    }

    public boolean saveAllBlocking(long lockTimeoutMs) {
        return flushForShutdown(lockTimeoutMs).flushSucceeded();
    }

    private FlushResult flushForShutdown(long lockTimeoutMs) {
        List<VersionedSave> remaining = collectDirtySaves(true);
        if (remaining.isEmpty()) {
            clearAll();
            return FlushResult.persisted();
        }
        if (databaseManager == null || repository == null || !databaseManager.isInitialized()) {
            return FlushResult.failed(exportAllShutdownFailures(remaining, "DatabaseManager not initialized or already closed during shutdown"));
        }

        try {
            int written = databaseManager.executeSyncWithTimeout(conn -> {
                List<VersionedSave> freshSaves = filterFreshSaves(remaining);
                if (freshSaves.isEmpty()) {
                    return 0;
                }
                List<StoredResources> records = freshSaves.stream().map(VersionedSave::stored).toList();
                int count = repository.upsertBatch(conn, records, true);
                for (VersionedSave save : freshSaves) {
                    markCommitSuccess(save);
                }
                return count;
            }, lockTimeoutMs);

            List<VersionedSave> stillDirty = collectDirtySaves(true);
            if (!stillDirty.isEmpty()) {
                return FlushResult.failed(exportAllShutdownFailures(stillDirty, "Snapshots remained dirty after shutdown batch (written=" + written + ")"));
            }
            clearAll();
            return FlushResult.persisted();
        } catch (SQLException | RuntimeException ex) {
            logError("Failed to flush character resources during server shutdown", ex);
            return FlushResult.failed(exportAllShutdownFailures(remaining, extractCauseMessage(ex)));
        }
    }

    /** Run before registering players or timers. Equal or newer SQLite rows are preserved. */
    public void restoreShutdownSnapshots() throws IOException, SQLException {
        if (recoveryLog == null) return;
        List<StoredResources> snapshots = recoveryLog.shutdownSnapshots();
        if (snapshots.isEmpty()) return;
        databaseManager.executeSyncWithTimeout(conn -> {
            for (StoredResources snapshot : snapshots) repository.restoreIfNewer(conn, snapshot);
            return null;
        }, DatabaseManager.DEFAULT_LOCK_TIMEOUT_MS);
    }

    public boolean isDirty(UUID uuid) {
        if (uuid == null) {
            return false;
        }
        ManagedEntry entry = activeEntries.get(uuid);
        return (entry != null && entry.isDirty()) || pendingRetrySaves.containsKey(uuid);
    }

    public boolean hasPendingRetry(UUID uuid) {
        return uuid != null && pendingRetrySaves.containsKey(uuid);
    }

    public int getPendingRetryCount() {
        return pendingRetrySaves.size();
    }

    public boolean isPendingRetryExhausted(UUID uuid) {
        if (uuid == null) {
            return false;
        }
        PendingRetryRecord record = pendingRetrySaves.get(uuid);
        return record != null && record.attemptCount() >= retryPolicy.maxAttempts();
    }

    public long getLastDeadLetteredVersion(UUID uuid) {
        return uuid != null ? lastDeadLetteredVersionByUuid.getOrDefault(new SaveOwner(uuid,databaseManager==null?0:databaseManager.generation(uuid)), 0L) : 0L;
    }

    public Optional<PendingRetryRecord> getPendingRetry(UUID uuid) {
        return uuid != null ? Optional.ofNullable(pendingRetrySaves.get(uuid)) : Optional.empty();
    }

    public boolean hasActiveEntry(UUID uuid) {
        return uuid != null && activeEntries.containsKey(uuid);
    }

    public void registerListener(ResourceChangeListener listener) {
        Objects.requireNonNull(listener, "listener must not be null");
        listeners.add(listener);
    }

    public void retireAfterReset(UUID uuid,long generation) {
        if (databaseManager==null || !databaseManager.usesIdentity()) {
            remove(uuid);
            return;
        }
        if (generation<=0 || databaseManager.generation(uuid)!=-generation) return;
        activeSessionEpochs.computeIfPresent(uuid,(key,epoch)->{
            var token=waiting.get(key);
            if (token!=null && token.generation()==generation && waiting.remove(key,token)) return null;
            ManagedEntry entry=activeEntries.get(key);
            if (entry!=null && entry.generation==generation && entry.sessionEpoch==epoch &&
                    activeEntries.remove(key,entry)) return null;
            return epoch;
        });
        // Pending writes are evidence. A stale callback cannot clear a new generation's retry.
        lastCommittedVersionByUuid.remove(new SaveOwner(uuid,generation));
        lastDeadLetteredVersionByUuid.remove(new SaveOwner(uuid,generation));
    }

    public void remove(UUID uuid) {
        if (uuid != null) {
            removeSessionAtomic(uuid);
            pendingRetrySaves.remove(uuid);
        }
    }

    public void clearAll() {
        loading.clear();
        waiting.clear();
        activeSessionEpochs.clear();
        activeEntries.clear();
        pendingRetrySaves.clear();
        lastDeadLetteredVersionByUuid.clear();
        pendingRetryWarned = false;
        pendingRetryCriticalWarned = false;
    }

    public ResourceMaxChangePolicy getMaxChangePolicy() {
        return maxChangePolicy;
    }

    public void setBeforeInstallHookForTest(Runnable hook) {
        this.beforeInstallHookForTest = hook;
    }

    public void setBeforeVersionIncrementHookForTest(Runnable hook) {
        this.beforeVersionIncrementHookForTest = hook;
    }

    public long captureDirtySnapshotVersionForTest(UUID uuid) {
        ManagedEntry entry = activeEntries.get(uuid);
        if (entry == null) {
            return -1L;
        }
        VersionedSave save = entry.snapshotIfDirty(clock.millis());
        return save != null ? save.version() : -1L;
    }

    private boolean isSessionEpochCurrent(UUID uuid, long epoch) {
        return Objects.equals(activeSessionEpochs.get(uuid), epoch);
    }

    private boolean installEntryIfEpochCurrent(
            UUID uuid,
            long expectedEpoch,
            long life,
            CharacterResources resources,
            boolean persistedCharacter,
            long mutationVersion,
            long persistedVersion
    ) {
        Runnable hook = beforeInstallHookForTest;
        if (hook != null) {
            hook.run();
        }
        AtomicBoolean installed = new AtomicBoolean(false);
        activeSessionEpochs.computeIfPresent(uuid, (k, currentEpoch) -> {
            if (currentEpoch == expectedEpoch) {
                activeEntries.put(uuid, new ManagedEntry(
                        resources, expectedEpoch, persistedCharacter, mutationVersion, persistedVersion, life));
                installed.set(true);
            }
            return currentEpoch;
        });
        return installed.get();
    }

    private ManagedEntry removeSessionAtomic(UUID uuid) {
        ManagedEntry[] holder = new ManagedEntry[1];
        activeSessionEpochs.compute(uuid, (k, existingEpoch) -> {
            waiting.remove(uuid);
            holder[0] = activeEntries.remove(uuid);
            return null;
        });
        return holder[0];
    }

    private boolean applyMaxSyncLocked(
            ManagedEntry entry,
            UUID uuid,
            CharacterStats stats,
            List<ResourceMaxEvent> outEvents
    ) {
        boolean anyCurrentChanged = false;
        for (ResourceType type : ResourceType.values()) {
            double beforeCurrent = entry.resources.getCurrent(type);
            double newMax = stats.getMaxResource(type);
            // A later mailbox notification for the same snapshot must not reapply the policy.
            if (Double.compare(entry.resources.getMax(type), newMax) == 0) continue;
            ResourceOperationResult result = entry.resources.updateMax(type, newMax, maxChangePolicy);
            if (result.isSuccess()) {
                double newCurrent = entry.resources.getCurrent(type);
                if (Double.compare(beforeCurrent, newCurrent) != 0) {
                    anyCurrentChanged = true;
                }
                outEvents.add(new ResourceMaxEvent(type, entry.resources.getMax(type), newCurrent));
            }
        }
        return anyCurrentChanged;
    }

    private void notifyMaxListeners(UUID uuid, List<ResourceMaxEvent> events) {
        for (ResourceMaxEvent ev : events) {
            for (ResourceChangeListener listener : listeners) {
                listener.onResourceMaxUpdated(uuid, ev.type(), ev.newMax(), ev.newCurrent());
            }
        }
    }

    private void runBeforeVersionIncrementHook() {
        Runnable hook = beforeVersionIncrementHookForTest;
        if (hook != null) {
            hook.run();
        }
    }

    private List<VersionedSave> collectDirtySaves(boolean ignoreBackoff) {
        Map<UUID, VersionedSave> byUuid = new LinkedHashMap<>();
        long now = clock.millis();

        for (ManagedEntry entry : activeEntries.values()) {
            VersionedSave activeSave = entry.snapshotIfDirty(now);
            if (activeSave != null && sameGeneration(activeSave)) {
                if (!ignoreBackoff
                        && activeSave.version() <= lastDeadLetteredVersionByUuid.getOrDefault(new SaveOwner(activeSave.uuid(),activeSave.stored().generation()), 0L)) {
                    // Already durably dead-lettered; avoid infinite reset/retry loops unless mutated again.
                    continue;
                }
                PendingRetryRecord retry = pendingRetrySaves.get(activeSave.uuid());
                if (!ignoreBackoff
                        && retry != null && currentOwner(retry.stored())
                        && retry.version() >= activeSave.version()
                        && now < retry.nextRetryAt()) {
                    continue;
                }
                byUuid.put(activeSave.uuid(), activeSave);
            }
        }

        for (PendingRetryRecord retry : pendingRetrySaves.values()) {
            if (!currentOwner(retry.stored())) continue;
            if (!ignoreBackoff
                    && retry.version() <= lastDeadLetteredVersionByUuid.getOrDefault(new SaveOwner(retry.uuid(),retry.stored().generation()), 0L)) {
                pendingRetrySaves.computeIfPresent(
                        retry.uuid(), (k, cur) -> cur==retry ? null : cur);
                continue;
            }
            VersionedSave existingActive = byUuid.get(retry.uuid());
            if (existingActive != null && existingActive.version() > retry.version()) {
                continue;
            }
            if (!ignoreBackoff && now < retry.nextRetryAt()) {
                continue;
            }
            // If an active entry exists at <= retry version and wasn't added due to backoff above, respect backoff;
            // if no active entry exists, retry offline snapshot directly once due.
            byUuid.putIfAbsent(retry.uuid(), new VersionedSave(retry.uuid(), retry.version(), retry.stored()));
        }

        return new ArrayList<>(byUuid.values());
    }

    private List<VersionedSave> filterFreshSaves(List<VersionedSave> batch) {
        List<VersionedSave> freshSaves = new ArrayList<>(batch.size());
        for (VersionedSave save : batch) {
            if (!sameGeneration(save)) continue;
            long committed = lastCommittedVersionByUuid.getOrDefault(new SaveOwner(save.uuid(),save.stored().generation()), 0L);
            if (save.version() <= committed) {
                clearRetryIfSuperseded(save);
                continue;
            }
            freshSaves.add(save);
        }
        return freshSaves;
    }

    private int commitBatchWithIsolation(Connection conn, List<VersionedSave> batch, String source) {
        List<VersionedSave> freshSaves = filterFreshSaves(batch);
        if (freshSaves.isEmpty()) {
            return 0;
        }
        List<StoredResources> records = freshSaves.stream().map(VersionedSave::stored).toList();
        try {
            int written = repository.upsertBatch(conn, records, true);
            for (VersionedSave save : freshSaves) {
                markCommitSuccess(save);
            }
            return written;
        } catch (SQLException batchEx) {
            if (freshSaves.size() == 1) {
                VersionedSave single = freshSaves.get(0);
                logError("Batch resource flush failed for " + single.uuid(), batchEx);
                recordFailureForSave(single, source, extractCauseMessage(batchEx));
                return 0;
            }
            // Isolate failing UUID(s) so healthy players still persist cleanly
            int isolatedSuccesses = 0;
            for (VersionedSave save : freshSaves) {
                try {
                    if (commitSingleIfLatest(conn, save)) {
                        isolatedSuccesses++;
                    }
                } catch (SQLException singleEx) {
                    logError("Isolated retry/flush failed for " + save.uuid(), singleEx);
                    recordFailureForSave(save, source, extractCauseMessage(singleEx));
                }
            }
            return isolatedSuccesses;
        }
    }

    private boolean commitSingleIfLatest(Connection conn, VersionedSave save) throws SQLException {
        if (!sameGeneration(save)) return false;
        long committed = lastCommittedVersionByUuid.getOrDefault(new SaveOwner(save.uuid(),save.stored().generation()), 0L);
        if (save.version() <= committed) {
            clearRetryIfSuperseded(save);
            return false;
        }
        if (!repository.characterExists(conn, save.uuid())) {
            clearRetryIfSuperseded(save);
            return false;
        }
        repository.upsert(conn, save.stored());
        markCommitSuccess(save);
        return true;
    }

    private boolean currentOwner(StoredResources row) {
        return databaseManager==null || !databaseManager.usesIdentity() ||
                row.generation()>0 && databaseManager.generation(row.uuid())==row.generation();
    }

    private boolean sameGeneration(VersionedSave save) { return currentOwner(save.stored()); }

    private void markCommitSuccess(VersionedSave save) {
        if (!sameGeneration(save)) return;
        lastCommittedVersionByUuid.merge(new SaveOwner(save.uuid(),save.stored().generation()), save.version(), Math::max);
        ManagedEntry active = activeEntries.get(save.uuid());
        if (active != null && active.generation==save.stored().generation()) {
            active.markPersistedUpTo(save.version());
        }
        clearRetryIfSuperseded(save);
    }

    private void clearRetryIfSuperseded(VersionedSave save) {
        pendingRetrySaves.computeIfPresent(
                save.uuid(),
                (k, existing) -> existing.stored().generation()==save.stored().generation() && existing.version() <= save.version() ? null : existing
        );
    }

    private void recordFailureForSave(VersionedSave save, String source, String reason) {
        if (!sameGeneration(save)) return;
        long now = clock.millis();
        String safeReason = sanitizeErrorMessage(reason);
        AtomicReference<PendingRetryRecord> deadLetterCandidate = new AtomicReference<>();

        pendingRetrySaves.compute(save.uuid(), (uuid, existing) -> {
            if (!sameGeneration(save) || existing!=null && !currentOwner(existing.stored())) return existing;
            if (existing != null && existing.version() > save.version()) {
                return existing;
            }
            if (save.version() <= lastDeadLetteredVersionByUuid.getOrDefault(new SaveOwner(uuid,save.stored().generation()), 0L)) {
                return null;
            }
            int nextAttempt = existing != null
                    ? Math.min(retryPolicy.maxAttempts(), existing.attemptCount() + 1)
                    : 1;
            long firstFailedAt = existing != null ? existing.firstFailedAt() : now;
            if (nextAttempt >= retryPolicy.maxAttempts()) {
                PendingRetryRecord exhausted = new PendingRetryRecord(
                        uuid,
                        save.version(),
                        save.stored(),
                        retryPolicy.maxAttempts(),
                        firstFailedAt,
                        now + retryPolicy.maxDelayMillis(),
                        safeReason
                );
                deadLetterCandidate.set(exhausted);
                // Durability-before-eviction: retain until durable recovery write succeeds.
                return exhausted;
            }
            long delay = retryPolicy.computeBackoffMillis(nextAttempt);
            return new PendingRetryRecord(
                    uuid, save.version(), save.stored(), nextAttempt, firstFailedAt, now + delay, safeReason);
        });

        checkPendingRetryMemoryAlerts();
        PendingRetryRecord exhausted = deadLetterCandidate.get();
        if (exhausted != null) {
            attemptDeadLetterExportAndEvict(exhausted, source);
        }
    }

    private void attemptDeadLetterExportAndEvict(PendingRetryRecord exhausted, String source) {
        synchronized (deadLetterExportLock) {
            if (!currentOwner(exhausted.stored())) return;
            long alreadyDeadLettered = lastDeadLetteredVersionByUuid.getOrDefault(new SaveOwner(exhausted.uuid(),exhausted.stored().generation()), 0L);
            if (exhausted.version() <= alreadyDeadLettered) {
                pendingRetrySaves.computeIfPresent(
                        exhausted.uuid(), (k, cur) -> cur==exhausted ? null : cur);
                return;
            }

            if (recoveryLog == null) {
                logError("Retry limit reached (" + exhausted.attemptCount() + "/" + retryPolicy.maxAttempts()
                        + ") for " + exhausted.uuid()
                        + ", but no ResourceRecoveryLog is configured; retaining snapshot in memory.", null);
                return;
            }

            boolean durable = recoveryLog.recordFailure(
                    source + "_RETRY_EXHAUSTED",
                    exhausted.stored(),
                    exhausted.version(),
                    exhausted.attemptCount(),
                    exhausted.firstFailedAt(),
                    exhausted.lastFailureReason()
            );

            if (durable) {
                lastDeadLetteredVersionByUuid.merge(new SaveOwner(exhausted.uuid(),exhausted.stored().generation()), exhausted.version(), Math::max);
                pendingRetrySaves.computeIfPresent(
                        exhausted.uuid(), (k, cur) -> cur==exhausted ? null : cur);
            } else {
                logError("Durable dead-letter export failed for " + exhausted.uuid()
                        + " (version=" + exhausted.version()
                        + "); retaining exhausted snapshot in pendingRetrySaves.", null);
            }
        }
    }

    private void checkPendingRetryMemoryAlerts() {
        int count = pendingRetrySaves.size();
        if (count >= DEFAULT_PENDING_RETRY_CRITICAL_THRESHOLD) {
            if (!pendingRetryCriticalWarned) {
                pendingRetryCriticalWarned = true;
                logError("CRITICAL: pendingRetrySaves reached " + count
                        + " unpersisted snapshots (threshold=" + DEFAULT_PENDING_RETRY_CRITICAL_THRESHOLD
                        + "); retaining snapshots without silent drop — inspect SQLite/disk health immediately.", null);
            }
        } else if (count >= DEFAULT_PENDING_RETRY_WARN_THRESHOLD) {
            if (!pendingRetryWarned) {
                pendingRetryWarned = true;
                if (logger != null) {
                    logger.warning("pendingRetrySaves reached " + count
                            + " unpersisted snapshots (threshold=" + DEFAULT_PENDING_RETRY_WARN_THRESHOLD + ").");
                }
            }
        } else if (count < DEFAULT_PENDING_RETRY_WARN_THRESHOLD / 2) {
            pendingRetryWarned = false;
            pendingRetryCriticalWarned = false;
        }
    }

    private static String sanitizeErrorMessage(String reason) {
        if (reason == null || reason.isBlank()) {
            return "SQLite write failure";
        }
        String singleLine = reason.replace('\r', ' ').replace('\n', ' ').trim();
        if (singleLine.length() <= ResourceRecoveryLog.MAX_REASON_LENGTH) {
            return singleLine;
        }
        return singleLine.substring(0, ResourceRecoveryLog.MAX_REASON_LENGTH - 3) + "...";
    }

    private boolean exportAllShutdownFailures(List<VersionedSave> remaining, String reason) {
        boolean exported = true;
        long now = clock.millis();
        for (VersionedSave save : remaining) {
            PendingRetryRecord retry = pendingRetrySaves.get(save.uuid());
            int attempts = retry != null ? retry.attemptCount() : 1;
            long firstFail = retry != null ? retry.firstFailedAt() : now;
            if (recoveryLog != null) {
                exported &= recoveryLog.recordFailure("SHUTDOWN_FAILURE", save.stored(), save.version(), attempts, firstFail, reason);
            } else {
                exported = false;
                logError("UNPERSISTED SHUTDOWN SNAPSHOT: uuid=" + save.uuid()
                        + " hp=" + save.stored().currentHp()
                        + " mp=" + save.stored().currentMp()
                        + " sta=" + save.stored().currentSta()
                        + " poise=" + save.stored().currentPoise()
                        + " version=" + save.version()
                        + " updatedAt=" + save.stored().updatedAt()
                        + " reason=" + reason, null);
            }
        }
        return exported;
    }

    private static VersionedSave pickNewer(VersionedSave a, VersionedSave b) {
        if (a == null) {
            return b;
        }
        if (b == null) {
            return a;
        }
        return a.version() >= b.version() ? a : b;
    }

    private static String extractCauseMessage(Throwable throwable) {
        if (throwable == null) {
            return "Unknown error";
        }
        Throwable cur = throwable;
        while (cur.getCause() != null && cur.getCause() != cur) {
            cur = cur.getCause();
        }
        String msg = cur.getMessage();
        return (msg != null && !msg.isBlank()) ? cur.getClass().getSimpleName() + ": " + msg : cur.getClass().getSimpleName();
    }

    private void logError(String message, Throwable error) {
        if (logger != null) {
            if (error != null) {
                logger.log(Level.SEVERE, message, error);
            } else {
                logger.severe(message);
            }
        }
    }

    private record ResourceMaxEvent(ResourceType type, double newMax, double newCurrent) {
    }

    /** Removes one registration. A callback already in flight still needs its session fence. */
    public boolean unregisterListener(ResourceChangeListener listener) {
        return listeners.remove(Objects.requireNonNull(listener));
    }

    /** Registers a listener and returns an idempotent handle that detaches only that registration. */
    public AutoCloseable registerListenerAutoCloseable(ResourceChangeListener listener) {
        registerListener(listener);
        var detached = new java.util.concurrent.atomic.AtomicBoolean();
        return () -> {
            if (detached.compareAndSet(false, true)) {
                unregisterListener(listener);
            }
        };
    }
}

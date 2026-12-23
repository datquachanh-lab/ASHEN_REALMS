package com.ashenrealms.rpg.character;

import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.database.BatchUpdateResult;
import com.ashenrealms.rpg.database.CharacterRepository;
import com.ashenrealms.rpg.database.DatabaseManager;
import com.ashenrealms.rpg.race.Race;

import com.ashenrealms.rpg.character.recovery.AppliedRecoveryLedger;
import com.ashenrealms.rpg.character.recovery.CharacterRecoveryLog;
import com.ashenrealms.rpg.database.ShutdownResult.FlushResult;
import java.io.IOException;
import java.nio.file.Path;
import java.sql.SQLException;
import java.sql.Connection;
import com.ashenrealms.rpg.stats.StatManager;
import static com.ashenrealms.rpg.character.XpResult.Status;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.time.Instant;
import java.util.Map;
import java.util.Objects;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.TimeUnit;
import java.util.function.BooleanSupplier;
import java.util.logging.Level;
import java.util.logging.Logger;

/**
 * Coordinates character loading, caching, progression rules, and asynchronous SQLite persistence.
 *
 * <p>All cache mutations and database operations are ordered on {@code ashen-db-worker} and guarded
 * by the shared session registry so rapid disconnects cannot overwrite newer DB state or leak offline entries.
 */
public final class CharacterManager {

    private final DatabaseManager databaseManager;
    private final CharacterRepository repository;
    private final ProgressionRuleConfig ruleConfig;
    private final Logger logger;
    private final CharacterRecoveryLog recovery;
    private final Map<UUID, CharacterData> cache = new ConcurrentHashMap<>();
    private final SessionRegistry sessions = new SessionRegistry();
    private final Map<UUID, Long> loadingPlayers = new ConcurrentHashMap<>();
    // A death ID denotes one event for this UUID throughout the running game process.
    private static final Set<DeathKey> acceptedDeaths = ConcurrentHashMap.newKeySet();
    private volatile StatManager statManager;
    private final XpCheckpoint checkpoint;
    private volatile BooleanSupplier shutdownStopHook = () -> false;

    enum XpPhase { BEFORE_UPDATE, BEFORE_PUBLISH }

    @FunctionalInterface
    interface XpCheckpoint {
        void reached(XpPhase phase);
    }

    private record DeathKey(UUID uuid, long id) {}
    private record Publication(XpResult result, CharacterData data) {}

    public SessionRegistry sessions() {
        return sessions;
    }

    public void attachStatManager(StatManager manager) {
        this.statManager = Objects.requireNonNull(manager);
    }

    public CharacterManager(
            DatabaseManager databaseManager,
            CharacterRepository repository,
            ProgressionRuleConfig ruleConfig,
            Logger logger
    ) {
        this(databaseManager, repository, ruleConfig, logger, null);
    }

    private CharacterManager(DatabaseManager databaseManager, CharacterRepository repository,
                             ProgressionRuleConfig ruleConfig, Logger logger, CharacterRecoveryLog recovery) {
        this(databaseManager, repository, ruleConfig, logger, recovery, phase -> {});
    }

    CharacterManager(DatabaseManager databaseManager, CharacterRepository repository, ProgressionRuleConfig ruleConfig,
                     Logger logger, CharacterRecoveryLog recovery, XpCheckpoint checkpoint) {
        this.checkpoint = Objects.requireNonNull(checkpoint);
        this.recovery = recovery;
        this.databaseManager = Objects.requireNonNull(databaseManager, "databaseManager must not be null");
        this.repository = Objects.requireNonNull(repository, "repository must not be null");
        this.ruleConfig = ruleConfig != null ? ruleConfig : ProgressionRuleConfig.defaults();
        this.logger = logger;
    }

    /** Replay both verified files before exposing the new manager or installing listeners. */
    public static CharacterManager open(DatabaseManager db, CharacterRepository repository, ProgressionRuleConfig rules,
                                        Logger logger, Path directory) throws IOException, SQLException {
        AppliedRecoveryLedger ledger = new AppliedRecoveryLedger(directory, logger);
        CharacterRecoveryLog recovery = new CharacterRecoveryLog(directory, logger);
        db.executeSyncWithTimeout(conn -> {
            try {
                recovery.replay(conn, ledger);
            } catch (IOException ex) {
                throw new SQLException("Character startup recovery failed", ex);
            }
            return null;
        }, DatabaseManager.DEFAULT_LOCK_TIMEOUT_MS);
        return new CharacterManager(db, repository, rules, logger, recovery);
    }

    /**
     * Marks a player session as active/loading and loads their character asynchronously by UUID.
     *
     * @param uuid     Minecraft player UUID
     * @param username current player username (refreshed if changed)
     * @return future completing with the loaded character, or empty for brand-new players
     */
    public CompletableFuture<Optional<CharacterData>> loadPlayer(UUID uuid, String username) {
        Objects.requireNonNull(uuid, "uuid must not be null");
        Objects.requireNonNull(username, "username must not be null");

        synchronized (sessions) {
            return loadPlayer(uuid, username, sessions.beginSession(uuid).sessionEpoch());
        }
    }

    public CompletableFuture<Optional<CharacterData>> loadPlayer(UUID uuid, String username, long epoch) {
        Objects.requireNonNull(username);
        synchronized (sessions) {
            if (!sessions.isCurrent(uuid, epoch)) return CompletableFuture.completedFuture(Optional.empty());
            reviews.remove(uuid);
            loadingPlayers.put(uuid, epoch);
            return databaseManager.forCharacter(uuid, conn -> {
                Optional<CharacterData> loaded = repository.findByUuid(conn, uuid);
                if (loaded.isPresent() && !username.equals(loaded.get().getUsername())) {
                    repository.updateUsername(conn, uuid, username);
                    loaded = repository.findByUuid(conn, uuid);
                }
                synchronized (sessions) {
                    if (sessions.isCurrent(uuid, epoch)) {
                        if (loaded.isPresent()) cache.put(uuid, loaded.get());
                        else cache.remove(uuid);
                    }
                }
                return loaded.map(CharacterData::copy);
            }).whenComplete((res, err) -> loadingPlayers.remove(uuid, epoch));
        }
    }

    public boolean isLoading(UUID uuid) {
        return uuid != null && loadingPlayers.containsKey(uuid);
    }

    public boolean isOnlineSession(UUID uuid) {
        return uuid != null && sessions.currentEpoch(uuid) > 0;
    }

    /**
     * Returns the cached character snapshot for an online player, if present.
     */
    public Optional<CharacterData> getCached(UUID uuid) {
        if (uuid == null) {
            return Optional.empty();
        }
        CharacterData data = cache.get(uuid);
        return data != null ? Optional.of(data.copy()) : Optional.empty();
    }

    /**
     * Finds a character from cache first, falling back to an asynchronous database lookup.
     * Continuations attached to the returned future may run on {@code ashen-db-worker}; callers
     * that use Bukkit APIs must dispatch those operations to Paper's Main Thread.
     */
    public CompletableFuture<Optional<CharacterData>> findCharacter(UUID uuid) {
        Objects.requireNonNull(uuid, "uuid must not be null");
        CharacterData cached = cache.get(uuid);
        if (cached != null) {
            return CompletableFuture.completedFuture(Optional.of(cached.copy()));
        }
        return databaseManager.forCharacter(uuid, conn -> repository.findByUuid(conn, uuid));
    }

    /**
     * Assigns the player's initial race, creating their character record if they are new.
     * Prevents duplicate character creation for the same UUID and disallows re-picking once set.
     */
    public CompletableFuture<SelectionResult> selectRace(UUID uuid, String username, Race race) {
        Objects.requireNonNull(uuid, "uuid must not be null");
        Objects.requireNonNull(username, "username must not be null");
        if (race == null) {
            return CompletableFuture.completedFuture(SelectionResult.INVALID_SELECTION);
        }

        return databaseManager.forCharacter(uuid, conn -> {
            Optional<CharacterData> existingOpt = repository.findByUuid(conn, uuid);
            long now = Instant.now().toEpochMilli();

            if (existingOpt.isEmpty()) {
                CharacterData created = CharacterData.createNew(
                        uuid,
                        username,
                        race,
                        ruleConfig.startingFloor(),
                        now
                );
                boolean inserted = repository.insert(conn, created);
                if (!inserted) {
                    return SelectionResult.DUPLICATE_CHARACTER;
                }
                if (isOnlineSession(uuid)) {
                    cache.put(uuid, created);
                }
                return SelectionResult.SUCCESS;
            }

            CharacterData existing = existingOpt.get();
            if (existing.hasRace()) {
                if (isOnlineSession(uuid) || cache.containsKey(uuid)) {
                    cache.put(uuid, existing);
                }
                return SelectionResult.ALREADY_SELECTED;
            }

            if (!repository.updateRace(conn, uuid, race, false)) {
                return SelectionResult.ALREADY_SELECTED;
            }
            existing.setRace(race);
            existing.setUsername(username);
            existing.setUpdatedAt(now);
            if (isOnlineSession(uuid) || cache.containsKey(uuid)) {
                cache.put(uuid, existing);
            }
            return SelectionResult.SUCCESS;
        }).exceptionally(ex -> {
            logError("Failed to select race for " + uuid, ex);
            return SelectionResult.DATABASE_ERROR;
        });
    }

    /**
     * Evaluates progression prerequisites for choosing a {@link PlayerClass}.
     */
    public SelectionResult canSelectClass(CharacterData data) {
        if (data == null || !data.hasRace()) {
            return SelectionResult.RACE_REQUIRED;
        }
        if (data.hasPlayerClass()) {
            return SelectionResult.ALREADY_SELECTED;
        }
        if (ruleConfig.requireTutorialForClass() && !data.isTutorialCompleted()) {
            return SelectionResult.TUTORIAL_NOT_COMPLETED;
        }
        if (data.getLevel() < ruleConfig.minLevelForClass()) {
            return SelectionResult.LEVEL_TOO_LOW;
        }
        return SelectionResult.SUCCESS;
    }

    /**
     * Assigns a player's class after validating progression rules, then persists to SQLite.
     */
    public CompletableFuture<SelectionResult> selectClass(UUID uuid, PlayerClass playerClass) {
        Objects.requireNonNull(uuid, "uuid must not be null");
        if (playerClass == null) {
            return CompletableFuture.completedFuture(SelectionResult.INVALID_SELECTION);
        }

        return databaseManager.forCharacter(uuid, conn -> {
            Optional<CharacterData> existingOpt = repository.findByUuid(conn, uuid);
            if (existingOpt.isEmpty()) {
                return SelectionResult.RACE_REQUIRED;
            }

            CharacterData existing = existingOpt.get();
            SelectionResult eligibility = canSelectClass(existing);
            if (!eligibility.isSuccess()) {
                if (isOnlineSession(uuid) || cache.containsKey(uuid)) {
                    cache.put(uuid, existing);
                }
                return eligibility;
            }

            if (!repository.updatePlayerClass(conn, uuid, playerClass, false)) {
                return SelectionResult.ALREADY_SELECTED;
            }
            existing.setPlayerClass(playerClass);
            existing.setUpdatedAt(Instant.now().toEpochMilli());
            if (isOnlineSession(uuid) || cache.containsKey(uuid)) {
                cache.put(uuid, existing);
            }
            return SelectionResult.SUCCESS;
        }).exceptionally(ex -> {
            logError("Failed to select class for " + uuid, ex);
            return SelectionResult.DATABASE_ERROR;
        });
    }

    public CompletableFuture<Boolean> mayEnterTraining(UUID id, long generation, long epoch) {
        if (!sessions.isCurrent(id, epoch) || !trainingEligible(cache.get(id), generation))
            return CompletableFuture.completedFuture(false);
        return databaseManager.forGeneration(id, generation, conn ->
                trainingEligible(repository.findByUuid(conn, id).orElse(null), generation)
                && repository.hasValtheraAccess(conn, id) && sessions.isCurrent(id, epoch));
    }

    /** Only the server-side training observer submits a completed pair of actions. */
    public CompletableFuture<Boolean> completeValtheraTraining(UUID id, long generation, long epoch) {
        return completeValtheraTraining(id, generation, epoch, false)
                .thenApply(CharacterRepository.TrainingResult::completed);
    }

    public CompletableFuture<CharacterRepository.TrainingResult> completeValtheraTraining(
            UUID id, long generation, long epoch, boolean smithGrant) {
        var rejected = CharacterRepository.TrainingResult.REJECTED;
        if (generation <= 0 || !sessions.isCurrent(id, epoch) || !trainingEligible(cache.get(id), generation))
            return CompletableFuture.completedFuture(rejected);
        return databaseManager.forGeneration(id, generation, conn -> {
            CharacterData row = repository.findByUuid(conn, id).orElse(null);
            if (!trainingEligible(row, generation) || !sessions.isCurrent(id, epoch)) return rejected;
            var result = smithGrant ? repository.finishTraining(conn, id, generation)
                    : new CharacterRepository.TrainingResult(repository.updateTutorialCompleted(conn, id, true), false, 0);
            if (!result.completed()) return rejected;
            synchronized (sessions) {
                if (sessions.isCurrent(id, epoch)) {
                    cache.computeIfPresent(id, (key, current) -> {
                        if (current.generation() != generation) return current;
                        CharacterData next = current.copy();
                        next.setTutorialCompleted(true);
                        if (result.awarded()) next.setGold(result.gold());
                        next.setUpdatedAt(Instant.now().toEpochMilli());
                        return next;
                    });
                }
            }
            return result;
        });
    }

    public static boolean dawnwatchEligible(CharacterData row, long generation) {
        return row != null && generation > 0 && row.generation() == generation && row.hasRace()
                && row.getCurrentFloor() == 1 && row.hasPlayerClass() && row.isTutorialCompleted();
    }

    public CompletableFuture<Boolean> mayEnterDawnwatch(UUID id, long generation, long epoch) {
        if (!sessions.isCurrent(id, epoch) || !dawnwatchEligible(cache.get(id), generation))
            return CompletableFuture.completedFuture(false);
        return databaseManager.forGeneration(id, generation, conn ->
                dawnwatchEligible(repository.findByUuid(conn, id).orElse(null), generation)
                && repository.hasValtheraAccess(conn, id) && sessions.isCurrent(id, epoch));
    }

    public static boolean trainingEligible(CharacterData row, long generation) {
        return row != null && generation > 0 && row.generation() == generation && row.hasRace()
                && row.getCurrentFloor() == 1 && !row.hasPlayerClass() && !row.isTutorialCompleted();
    }

    public CompletableFuture<Boolean> setTutorialCompleted(UUID uuid, boolean completed) {
        Objects.requireNonNull(uuid, "uuid must not be null");
        return databaseManager.forCharacter(uuid, conn -> {
            boolean updated = repository.updateTutorialCompleted(conn, uuid, completed);
            if (updated) {
                CharacterData cached = cache.get(uuid);
                if (cached != null) {
                    cache.computeIfPresent(uuid, (ignored, current) -> {
                        CharacterData updatedSnapshot = current.copy();
                        updatedSnapshot.setTutorialCompleted(completed);
                        updatedSnapshot.setUpdatedAt(Instant.now().toEpochMilli());
                        return updatedSnapshot;
                    });
                }
            }
            return updated;
        });
    }

    public CompletableFuture<XpResult> addXpAsync(UUID uuid, long amount, long sessionEpoch) {
        return submitXp(uuid, amount, sessionEpoch, null);
    }

    public CompletableFuture<XpResult> applyDeathXpPenaltyAsync(UUID uuid, long sessionEpoch, long deathId) {
        return submitXp(uuid, 0, sessionEpoch, deathId);
    }

    private CompletableFuture<XpResult> submitXp(UUID uuid, long amount, long epoch, Long deathId) {
        Objects.requireNonNull(uuid, "uuid");
        DeathKey death = deathId == null ? null : new DeathKey(uuid, deathId);
        synchronized (sessions) {
            Status rejected = null;
            if (amount < 0) rejected = Status.INVALID_AMOUNT;
            else if (deathId != null && deathId < 0) rejected = Status.INVALID_DEATH_ID;
            else if (!sessions.isCurrent(uuid, epoch)) rejected = Status.STALE_SESSION;
            else if (death != null && !acceptedDeaths.add(death)) rejected = Status.DUPLICATE_DEATH_ID;
            if (rejected != null) {
                return CompletableFuture.completedFuture(unchanged(rejected, cache.get(uuid), epoch, deathId));
            }

            // The successful writer acquires this monitor to publish. Its continuation is
            // registered before releasing the monitor and thus runs on the worker, after JDBC unlock.
            long life = generation(uuid);
            var operation = databaseManager.forGeneration(uuid,life, conn -> persistXp(conn, uuid, amount, epoch, deathId))
                    .handle((publication, failure) -> {
                        if (failure != null) {
                            if (death != null) acceptedDeaths.remove(death);
                            logError("Failed to persist XP for " + uuid, failure);
                            return unchanged(Status.PERSISTENCE_FAILED, cache.get(uuid), epoch, deathId);
                        }
                        XpResult result = publication.result();
                        if (death != null && (result.status() == Status.NOT_FOUND
                                || result.status() == Status.PERSISTENCE_FAILED)) {
                            acceptedDeaths.remove(death);
                        }
                        if (result.publishedToCache() && result.levelUps() > 0) {
                            notifyLevelChange(publication.data(), epoch);
                        } else if (result.status() == Status.STALE_SESSION_COMMITTED) {
                            refreshReconnectedPlayer(uuid,life);
                        }
                        return result;
                    });
            // Caller cancellation must not cancel the internal commit/claim completion.
            return operation.copy();
        }
    }

    private static XpResult unchanged(Status status, CharacterData data, long epoch, Long deathId) {
        return XpResult.unchanged(status, data == null ? 0 : data.getLevel(), data == null ? 0 : data.getXp(),
                epoch, deathId);
    }

    /** Staged on the generation-fenced DB worker. Publish only after the enclosing loot commit. */
    public final class EncounterGain {
        private final CharacterData row;
        private final int previousLevel;
        private final long xp;
        private EncounterGain(CharacterData row,int previousLevel,long xp) {
            this.row=row;
            this.previousLevel=previousLevel;
            this.xp=xp;
        }
        public long xp(){return xp;}
        public UUID recipient(){return row.getUuid();}
        public long generation(){return row.generation();}
        public void publish() {
            UUID owner=row.getUuid();
            long epoch;
            synchronized (sessions) {
                epoch=sessions.currentEpoch(owner);
                var current=cache.get(owner);
                if(epoch<=0 || current==null || current.generation()!=row.generation()
                        || com.ashenrealms.rpg.database.GenerationFence.expected(owner)!=row.generation())return;
                cache.put(owner,row);
            }
            if(previousLevel!=row.getLevel())notifyLevelChange(row,epoch);
        }
    }

    public EncounterGain stageEncounter(Connection c,UUID owner,long generation,long xp,long gold) throws SQLException {
        if(c.getAutoCommit() || generation<=0 || xp<0 || gold<0 ||
                com.ashenrealms.rpg.database.GenerationFence.expected(owner)!=generation)
            throw new SQLException("Unfenced encounter reward");
        var row=repository.findByUuid(c,owner).orElseThrow(()->new SQLException("Missing recipient"));
        if(row.generation()!=generation)throw new SQLException("Stale recipient");
        var change=XpProgression.gain(row.getLevel(),row.getXp(),xp);
        if(change.status()!=Status.COMMITTED && change.status()!=Status.NO_CHANGE || change.delta()<0)
            throw new SQLException("Invalid encounter XP");
        var next=row.copy();
        next.setGold(Math.addExact(row.getGold(),gold));
        next.setLevel(change.level());
        next.setXp(change.xp());
        next.setUpdatedAt(Instant.now().toEpochMilli());
        if(!repository.update(c,next))throw new SQLException("Encounter reward update rejected");
        return new EncounterGain(next,row.getLevel(),change.delta());
    }

    public long deathXpBalance(Connection conn, UUID owner, long generation) throws SQLException {
        var row = repository.findByUuid(conn,owner).orElseThrow(() -> new SQLException("Missing player"));
        if (row.generation() != generation) throw new SQLException("Death generation mismatch");
        return row.getXp();
    }

    /** Invoked only inside the generation-fenced death transaction. Never publish before commit. */
    public CharacterData stageDeathXp(Connection conn, UUID owner, long generation, boolean exempt)
            throws SQLException {
        if (conn.getAutoCommit() || !databaseManager.usesIdentity()) throw new SQLException("Missing death transaction");
        CharacterData row = repository.findByUuid(conn, owner).orElseThrow(() -> new SQLException("Missing player"));
        if (row.generation() != generation) throw new SQLException("Death generation mismatch");
        if (!exempt) {
            var change = XpProgression.penalty(row.getLevel(),row.getXp());
            if (change.status() == Status.COMMITTED) {
                var next = row.copy();
                next.setXp(change.xp());
                next.setUpdatedAt(Instant.now().toEpochMilli());
                if (!repository.update(conn,next)) throw new SQLException("Death XP update failed");
            }
        }
        return row;
    }

    public void publishDeathXp(Connection conn, UUID owner, long generation, long epoch) throws SQLException {
        if (!conn.getAutoCommit()) throw new SQLException("Unconfirmed death");
        var row = repository.findByUuid(conn,owner).orElseThrow(() -> new SQLException("Missing player"));
        synchronized (sessions) {
            if (row.generation() == generation && sessions.isCurrent(owner,epoch)) cache.put(owner,row);
        }
    }

    private Publication persistXp(Connection conn, UUID uuid, long amount, long epoch, Long deathId)
            throws SQLException {
        CharacterData row = repository.findByUuid(conn, uuid).orElse(null);
        if (row == null) return new Publication(unchanged(Status.NOT_FOUND, null, epoch, deathId), null);
        var change = deathId == null ? XpProgression.gain(row.getLevel(), row.getXp(), amount)
                : XpProgression.penalty(row.getLevel(), row.getXp());
        if (change.status() != Status.COMMITTED) {
            return new Publication(unchanged(change.status(), row, epoch, deathId), null);
        }

        CharacterData next = row.copy();
        next.setLevel(change.level());
        next.setXp(change.xp());
        next.setUpdatedAt(Instant.now().toEpochMilli());
        checkpoint.reached(XpPhase.BEFORE_UPDATE);
        try {
            if (!repository.update(conn, next)) {
                return new Publication(unchanged(Status.NOT_FOUND, null, epoch, deathId), null);
            }
        } catch (SQLException failure) {
            // SQLite constraint failures (including RAISE(ABORT)) roll back the statement.
            // For other JDBC write errors the outcome may be unknown. Retain the death claim.
            boolean rolledBack = (failure.getErrorCode() & 0xff) == org.sqlite.SQLiteErrorCode.SQLITE_CONSTRAINT.code;
            Status status = rolledBack ? Status.PERSISTENCE_FAILED : Status.RECONCILIATION_REQUIRED;
            logError("SQLite XP update for " + uuid + " returned " + status, failure);
            return new Publication(unchanged(status, row, epoch, deathId), null);
        }
        checkpoint.reached(XpPhase.BEFORE_PUBLISH);
        synchronized (sessions) {
            boolean publish = sessions.isCurrent(uuid, epoch);
            if (publish) cache.put(uuid, next);
            else if (!isOnlineSession(uuid)) cache.remove(uuid);
            var result = new XpResult(publish ? Status.COMMITTED : Status.STALE_SESSION_COMMITTED,
                    row.getLevel(), next.getLevel(), row.getXp(), next.getXp(), change.delta(),
                    next.getLevel() - row.getLevel(), true, publish, epoch, deathId);
            return new Publication(result, next);
        }
    }

    private void notifyLevelChange(CharacterData data, long epoch) {
        var stats = statManager;
        if (stats == null || !sessions.isCurrent(data.getUuid(), epoch)) return;
        try {
            stats.recalculate(data.copy(), epoch);
        } catch (RuntimeException ex) {
            logError("Stat recalculation failed after XP commit for " + data.getUuid(), ex);
        } finally {
            if (!sessions.isCurrent(data.getUuid(), epoch)) stats.invalidateIfEpoch(data.getUuid(), epoch);
        }
    }

    /** Re-read on the same queue for the replacement token. A later quit invalidates this refresh too. */
    private void refreshReconnectedPlayer(UUID uuid,long life) {
        long replacement = sessions.currentEpoch(uuid);
        if (replacement == 0) return;
        databaseManager.forGeneration(uuid,life, conn -> {
            CharacterData row = repository.findByUuid(conn, uuid).orElse(null);
            synchronized (sessions) {
                if (row == null || !sessions.isCurrent(uuid, replacement)) return null;
                CharacterData previous = cache.put(uuid, row);
                return previous != null && previous.getLevel() != row.getLevel() ? row : null;
            }
        }).thenAccept(changedLevel -> {
            if (changedLevel != null) notifyLevelChange(changedLevel, replacement);
        }).exceptionally(ex -> {
            logError("Failed to refresh reconnected character " + uuid, ex);
            return null;
        });
    }

    public CompletableFuture<Boolean> adminSetRace(UUID uuid, String username, Race race) {
        Objects.requireNonNull(uuid, "uuid must not be null");
        Objects.requireNonNull(username, "username must not be null");
        Objects.requireNonNull(race, "race must not be null");

        return databaseManager.forCharacter(uuid, conn -> {
            long now = Instant.now().toEpochMilli();
            Optional<CharacterData> existingOpt = repository.findByUuid(conn, uuid);
            if (existingOpt.isEmpty()) {
                CharacterData created = CharacterData.createNew(uuid, username, race, ruleConfig.startingFloor(), now);
                boolean inserted = repository.insert(conn, created);
                if (inserted && isOnlineSession(uuid)) {
                    cache.put(uuid, created);
                }
                return inserted;
            }

            boolean updated = repository.updateRace(conn, uuid, race, true);
            if (updated) {
                CharacterData existing = existingOpt.get();
                existing.setRace(race);
                existing.setUpdatedAt(now);
                if (isOnlineSession(uuid) || cache.containsKey(uuid)) {
                    cache.put(uuid, existing);
                }
            }
            return updated;
        });
    }

    /**
     * Updates a player's Class via admin command while enforcing that the character exists
     * and already has a valid {@link Race} assigned.
     */
    public CompletableFuture<Boolean> adminSetClass(UUID uuid, PlayerClass playerClass) {
        Objects.requireNonNull(uuid, "uuid must not be null");
        Objects.requireNonNull(playerClass, "playerClass must not be null");

        return databaseManager.forCharacter(uuid, conn -> {
            Optional<CharacterData> existingOpt = repository.findByUuid(conn, uuid);
            if (existingOpt.isEmpty() || !existingOpt.get().hasRace()) {
                return false;
            }
            boolean updated = repository.updatePlayerClass(conn, uuid, playerClass, true);
            if (updated) {
                CharacterData existing = existingOpt.get();
                existing.setPlayerClass(playerClass);
                existing.setUpdatedAt(Instant.now().toEpochMilli());
                if (isOnlineSession(uuid) || cache.containsKey(uuid)) {
                    cache.put(uuid, existing);
                }
            }
            return updated;
        });
    }

    public CompletableFuture<Boolean> adminSetLevel(UUID uuid, int level) {
        Objects.requireNonNull(uuid, "uuid must not be null");
        int clampedLevel = Math.max(1, Math.min(1000, level));

        return databaseManager.forCharacter(uuid, conn -> {
            Optional<CharacterData> existingOpt = repository.findByUuid(conn, uuid);
            if (existingOpt.isEmpty()) {
                return false;
            }
            CharacterData existing = existingOpt.get();
            existing.setLevel(clampedLevel);
            existing.setUpdatedAt(Instant.now().toEpochMilli());
            boolean updated = repository.update(conn, existing);
            if (updated && (isOnlineSession(uuid) || cache.containsKey(uuid))) {
                cache.put(uuid, existing);
            }
            return updated;
        });
    }

    void publishGuild(UUID id,long generation,String guild){
        if(com.ashenrealms.rpg.database.GenerationFence.expected(id)!=generation)return;
        cache.computeIfPresent(id,(ignored,old)->{
            if(old.generation()!=generation)return old;
            var updated=old.copy();
            updated.setGuildId(guild);
            return updated;
        });
    }
    public long generation(UUID uuid) { return databaseManager.generation(uuid); }

    public CompletableFuture<Boolean> adminResetCharacter(UUID uuid) {
        // No UUID-only reset in a generation-enabled store.
        if (databaseManager.usesIdentity()) return CompletableFuture.completedFuture(false);
        return resetConfirmed(uuid, 0);
    }

    private record AuthorizedDelete(Connection connection,UUID id) {}
    private static final ThreadLocal<AuthorizedDelete> deleting = new ThreadLocal<>();
    public static boolean resetAuthorized(Connection c, UUID id) {
        var permit=deleting.get();
        return permit!=null && permit.connection()==c && permit.id().equals(id);
    }
    private record IssuedReview(ResetReview review,long issuedAt) {}
    private final Map<UUID,IssuedReview> reviews = new ConcurrentHashMap<>();

    public record ResetReview(UUID id, long generation, long gold, int instances, int unresolved,
                              int offers, int legacy, String balances, String pity, boolean guildMember) {
        public ResetReview(UUID id,long generation,long gold,int instances,int unresolved,int offers,int legacy,String balances,String pity){
            this(id,generation,gold,instances,unresolved,offers,legacy,balances,pity,false);
        }
        public boolean blocked() { return guildMember || instances!=0 || unresolved!=0 || offers!=0 || legacy!=0; }
    }

    public CompletableFuture<ResetReview> reviewReset(UUID id) {
        return reviewReset(id,generation(id));
    }

    public CompletableFuture<ResetReview> reviewReset(UUID id,long life) {
        if (!databaseManager.usesIdentity() || life<=0 || isOnlineSession(id))
            return CompletableFuture.completedFuture(null);
        return databaseManager.forGeneration(id,life,c->{
            reviews.remove(id);
            ResetReview review=reviewReset(c,id,life);
            if (review!=null && !review.blocked() && !isOnlineSession(id))
                reviews.put(id,new IssuedReview(review,System.nanoTime()));
            return review;
        });
    }

    private ResetReview reviewReset(Connection c,UUID id,long life) throws SQLException {
        try (var q=c.prepareStatement("""
                SELECT p.gold,
                  (SELECT count(*) FROM item_instances WHERE owner_uuid=p.uuid),
                  (SELECT count(*) FROM item_tx_ledger WHERE owner_uuid=p.uuid AND
                    (owner_generation_id IS NULL OR delivery_attempt IS NOT NULL OR
                     state='COMMITTED_PENDING_DELIVERY' OR action='CRAFT_T1')),
                  (SELECT count(*) FROM auction_listings WHERE seller_uuid=p.uuid),
                  (SELECT count(*) FROM legacy_material_balances WHERE owner_uuid=p.uuid) +
                  (SELECT count(*) FROM legacy_pity_state WHERE owner_uuid=p.uuid) +
                  (SELECT count(*) FROM legacy_durability_death_ledger WHERE owner_uuid=p.uuid),
                  (SELECT group_concat(hex(material_id)||'='||quantity,',') FROM material_balances
                     WHERE owner_uuid=p.uuid AND owner_generation_id=g.generation_id),
                  (SELECT group_concat(target_tier||'='||fail_count,',') FROM pity_state
                     WHERE owner_uuid=p.uuid AND owner_generation_id=g.generation_id), p.guild_id IS NOT NULL
                FROM players p JOIN character_generations g ON p.uuid=g.uuid WHERE p.uuid=? AND g.generation_id=?
                """)) {
            q.setString(1,id.toString());
            q.setLong(2,life);
            try (var r=q.executeQuery()) {
                return r.next()?new ResetReview(id,life,r.getLong(1),r.getInt(2),r.getInt(3),r.getInt(4),
                        r.getInt(5),r.getString(6),r.getString(7),r.getBoolean(8)):null;
            }
        }
    }

    public CompletableFuture<Boolean> resetConfirmed(UUID uuid, long expected) {
        if (databaseManager.usesIdentity()) return CompletableFuture.completedFuture(false);
        return resetConfirmed(uuid,expected,null);
    }

    public CompletableFuture<Boolean> resetConfirmed(UUID uuid,long expected,ResetReview review) {
        if (!databaseManager.usesIdentity()) {
            return databaseManager.forCharacter(uuid,c->{
                boolean deleted=repository.deleteByUuid(c,uuid);
                if (deleted) cache.remove(uuid);
                return deleted;
            });
        }
        if (review!=null && review.blocked())
            return CompletableFuture.failedFuture(new SQLException("Unresolved RPG ownership"));
        IssuedReview issued=reviews.get(uuid);
        if (expected<=0 || review==null || issued==null || issued.review()!=review ||
                review.blocked() || !uuid.equals(review.id()) || expected!=review.generation() ||
                !reviews.remove(uuid,issued) || isOnlineSession(uuid))
            return CompletableFuture.completedFuture(false);
        // The worker owns the reservation. Cancelling the caller's future must not release it.
        var reserved = new java.util.concurrent.atomic.AtomicBoolean();
        var result = databaseManager.forGeneration(uuid,expected,c->{
            if (System.nanoTime()-issued.issuedAt()>=TimeUnit.SECONDS.toNanos(30) ||
                    !sessions.reserveReset(uuid)) return false;
            reserved.set(true);
            return resetInTransaction(c,review);
        });
        // Release only after the generation cache reflects the transaction outcome.
        return result.whenComplete((deleted,failure)->{
            if (reserved.get() && !databaseManager.requiresReconciliation()) sessions.releaseReset(uuid);
        }).copy();
    }

    private boolean resetInTransaction(Connection c,ResetReview review) throws SQLException {
        UUID id=review.id();
        if (!c.getAutoCommit()) throw new SQLException("Reset needs a dedicated transaction");
        // Committed separately. Any interruption before cleanup leaves a durable startup stop.
        try (var insert=c.prepareStatement("INSERT INTO reset_holds VALUES (?,?)")) {
            insert.setString(1,id.toString());
            insert.setLong(2,review.generation());
            if (insert.executeUpdate()!=1) throw new SQLException("Reset already reserved");
        } catch (SQLException | RuntimeException | Error ex) {
            databaseManager.freezeForReconciliation();
            throw ex;
        }
        boolean committing=false;
        boolean resolved=false;
        try {
            c.setAutoCommit(false);
            if (!review.equals(reviewReset(c,id,review.generation()))) {
                c.rollback();
                resolved=true;
                return false;
            }
            deleting.set(new AuthorizedDelete(c,id));
            try {
                if (!repository.deleteByUuid(c,id)) throw new SQLException("Reset target missing");
            } finally {
                deleting.remove();
            }
            committing=true;
            c.commit();
            cache.computeIfPresent(id,(key,data)->data.generation()==review.generation()?null:data);
            resolved=true;
            return true;
        } catch (SQLException | RuntimeException | Error ex) {
            try {
                c.rollback();
                resolved=!committing;
            } catch (SQLException rollback) { ex.addSuppressed(rollback); }
            throw ex;
        } finally {
            if (!resolved) databaseManager.freezeForReconciliation();
            else {
                try {
                    c.setAutoCommit(true);
                    try (var clear=c.prepareStatement("DELETE FROM reset_holds WHERE uuid=? AND generation_id=?")) {
                        clear.setString(1,id.toString());
                        clear.setLong(2,review.generation());
                        if (clear.executeUpdate()!=1) throw new SQLException("Unresolved reset");
                    }
                } catch (SQLException | RuntimeException | Error failure) {
                    databaseManager.freezeForReconciliation();
                    throw failure;
                }
            }
        }
    }

    public CompletableFuture<Boolean> selectGender(UUID id, long generation, long epoch, CharacterGender gender) {
        if (!sessions.isCurrent(id,epoch) || generation<=0) return CompletableFuture.completedFuture(false);
        return databaseManager.forGeneration(id,generation,conn -> {
            if (!sessions.isCurrent(id,epoch) || gender==null || getCached(id).filter(row -> row.hasRace() && row.generation()==generation).isEmpty()) return false;
            if (!repository.updateGender(conn,id,generation,gender)) return false;
            cache.computeIfPresent(id,(k,row) -> row.generation()==generation
                    ? row.copy().withIdentity(generation,gender) : row);
            return true;
        });
    }

    /**
     * Marks the player offline and schedules cache removal + persistence on the DB worker thread
     * so all prior in-flight writes (e.g. {@link #selectRace} or {@link #selectClass}) complete
     * first and are never overwritten by a stale snapshot.
     */
    public CompletableFuture<Void> unloadPlayer(UUID uuid) {
        if (uuid == null) {
            return CompletableFuture.completedFuture(null);
        }
        synchronized (sessions) {
            return unloadPlayer(uuid, sessions.currentEpoch(uuid));
        }
    }

    public CompletableFuture<Void> unloadPlayer(UUID uuid, long epoch) {
        synchronized (sessions) {
            if (!sessions.endSession(uuid, epoch)) return CompletableFuture.completedFuture(null);
            loadingPlayers.remove(uuid, epoch);
            CharacterData saved=cache.get(uuid);
            long retiring=saved==null?generation(uuid):saved.generation();
            return databaseManager.<Void>forGeneration(uuid, retiring, conn -> {
                CharacterData removed;
                synchronized (sessions) {
                    if (isOnlineSession(uuid)) return null;
                    removed = cache.get(uuid);
                    if (removed==null || removed.generation()!=retiring || !cache.remove(uuid,removed)) return null;
                }
                if (removed == null) return null;
                // Accepted XP writes may have committed while this session was offline.
                // Every character mutation is write-through. Flush the latest row on this queue.
                var latest = repository.findByUuid(conn, uuid);
                if (latest.isPresent()) {
                    CharacterData snapshot = latest.get();
                    snapshot.setUpdatedAt(Instant.now().toEpochMilli());
                    repository.update(conn, snapshot);
                }
                return null;
            }).exceptionally(ex -> {
                logError("Failed to unload character cleanly for " + uuid, ex);
                return null;
            });
        }
    }

    /**
     * Synchronously flushes all cached characters on server shutdown before closing SQLite.
     * Must be invoked after {@code ashen-db-worker} drains pending async tasks.
     *
     * @return {@code true} if cache was empty or all cached records flushed cleanly
     */
    public boolean saveAllBlocking() {
        return flushForShutdown().flushSucceeded();
    }

    void setShutdownStopHookForTest(BooleanSupplier hook) {
        this.shutdownStopHook = hook != null ? hook : () -> false;
    }

    public FlushResult flushForShutdown() {
        if (databaseManager.getShutdownState() != DatabaseManager.ShutdownState.FINAL_PERSISTENCE) {
            return FlushResult.failed(false);
        }
        List<CharacterData> snapshots = cache.values().stream().map(CharacterData::copy)
                .sorted(Comparator.comparing(CharacterData::getUuid)).toList();
        long now = repository.clock().millis();
        // Preserve the existing shutdown timestamp and export the exact bytes attempted for SQLite.
        snapshots.forEach(snapshot -> snapshot.setUpdatedAt(now));
        boolean hasFailures = false;
        try {
            if (!snapshots.isEmpty()) {
                long budgetMillis = Math.max(1L, databaseManager.getShutdownLockTimeoutMillis());
                long deadlineNanos = System.nanoTime() + TimeUnit.MILLISECONDS.toNanos(budgetMillis);
                BatchUpdateResult result = databaseManager.executeSyncWithTimeout(conn ->
                        repository.updateShutdownBatch(
                                conn,
                                snapshots,
                                CharacterRepository.DEFAULT_BATCH_CHUNK_SIZE,
                                () -> Thread.currentThread().isInterrupted()
                                        || System.nanoTime() - deadlineNanos >= 0L
                                        || shutdownStopHook.getAsBoolean()
                        ),
                        budgetMillis
                );
                hasFailures = !result.failures().isEmpty();
            }
        } catch (SQLException | RuntimeException ex) {
            logError("Character shutdown flush failed", ex);
            hasFailures = true;
        }
        if (hasFailures) {
            boolean exported = recovery != null;
            if (recovery != null) {
                for (CharacterData snapshot : snapshots) {
                    try {
                        exported &= recovery.export(snapshot).recoveryExportSucceeded();
                    } catch (RuntimeException failure) {
                        exported = false;
                        logError("Character recovery export failed for " + snapshot.getUuid(), failure);
                    }
                }
            }
            if (!exported && logger != null) {
                logger.severe("[DATA_RECOVERY_UNSAFE] Incomplete character export for shutdown snapshots "
                        + snapshots.stream().map(CharacterData::getUuid).toList());
            }
            return FlushResult.failed(exported);
        }
        cache.clear();
        sessions.clear();
        loadingPlayers.clear();
        return FlushResult.persisted();
    }

    public BasicStats computeBasicStats(CharacterData data) {
        return BasicStats.compute(data, ruleConfig);
    }

    public ProgressionRuleConfig getRuleConfig() {
        return ruleConfig;
    }

    public enum GoldMutationStatus {
        SUCCESS,
        INSUFFICIENT_FUNDS,
        NOT_FOUND,
        INVALID_AMOUNT,
        DATABASE_ERROR
    }

    public record GoldMutationResult(GoldMutationStatus status, long newGold) {
        public boolean isSuccess() {
            return status == GoldMutationStatus.SUCCESS;
        }
    }

    /**
     * Updates the cached Copy-on-Write {@link CharacterData} gold snapshot if present in cache.
     * Must only be called on {@code ashen-db-worker} after SQLite commit so {@link #flushForShutdown()}
     * never overwrites committed Gold with a stale snapshot.
     */
    public void syncCachedGold(UUID uuid, long newGold, long updatedAtMillis) {
        if (uuid == null) {
            return;
        }
        cache.computeIfPresent(uuid, (ignored, current) -> {
            if (databaseManager.usesIdentity() && current.generation()!=
                    com.ashenrealms.rpg.database.GenerationFence.expected(uuid)) return current;
            CharacterData copy = current.copy();
            copy.setGold(newGold);
            copy.setUpdatedAt(updatedAtMillis);
            return copy;
        });
    }

    /**
     * Atomically debits {@code amount} Gold in SQLite and updates the Copy-on-Write cache snapshot
     * on {@code ashen-db-worker}.
     */
    public CompletableFuture<GoldMutationResult> debitGoldAsync(UUID uuid, long amount) {
        Objects.requireNonNull(uuid, "uuid must not be null");
        if (amount < 0L) {
            return CompletableFuture.completedFuture(new GoldMutationResult(GoldMutationStatus.INVALID_AMOUNT, 0L));
        }
        return databaseManager.forCharacter(uuid, conn -> {
            long now = repository.clock().millis();
            Optional<Long> existing = repository.findGold(conn, uuid);
            if (existing.isEmpty()) {
                return new GoldMutationResult(GoldMutationStatus.NOT_FOUND, 0L);
            }
            if (amount == 0L) {
                return new GoldMutationResult(GoldMutationStatus.SUCCESS, existing.get());
            }
            Optional<Long> updated = repository.debitGold(conn, uuid, amount, now);
            if (updated.isEmpty()) {
                return new GoldMutationResult(GoldMutationStatus.INSUFFICIENT_FUNDS, existing.get());
            }
            syncCachedGold(uuid, updated.get(), now);
            return new GoldMutationResult(GoldMutationStatus.SUCCESS, updated.get());
        }).exceptionally(ex -> {
            logError("Failed to debit gold for " + uuid, ex);
            return new GoldMutationResult(GoldMutationStatus.DATABASE_ERROR, 0L);
        });
    }

    /**
     * Atomically credits {@code amount} Gold in SQLite and updates the Copy-on-Write cache snapshot
     * on {@code ashen-db-worker}.
     */
    public CompletableFuture<GoldMutationResult> creditGoldAsync(UUID uuid, long amount) {
        Objects.requireNonNull(uuid, "uuid must not be null");
        if (amount < 0L) {
            return CompletableFuture.completedFuture(new GoldMutationResult(GoldMutationStatus.INVALID_AMOUNT, 0L));
        }
        return databaseManager.forCharacter(uuid, conn -> {
            long now = repository.clock().millis();
            Optional<Long> updated = repository.creditGold(conn, uuid, amount, now);
            if (updated.isEmpty()) {
                return new GoldMutationResult(GoldMutationStatus.NOT_FOUND, 0L);
            }
            syncCachedGold(uuid, updated.get(), now);
            return new GoldMutationResult(GoldMutationStatus.SUCCESS, updated.get());
        }).exceptionally(ex -> {
            logError("Failed to credit gold for " + uuid, ex);
            return new GoldMutationResult(GoldMutationStatus.DATABASE_ERROR, 0L);
        });
    }

    private void logError(String message, Throwable error) {
        if (logger != null) {
            logger.log(Level.SEVERE, message, error);
        }
    }
}

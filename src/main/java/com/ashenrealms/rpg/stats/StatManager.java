package com.ashenrealms.rpg.stats;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.resources.ResourceModifier;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Optional;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.atomic.AtomicReference;

/**
 * Centralized authority for computing, caching, and reading {@link CharacterStats}.
 *
 * <p>Reads Race/Class/Level directly from {@link CharacterData} without creating a second
 * character data source and guarantees modifiers are deduplicated on every recalculation.
 */
public final class StatManager {

    private final StatConfig statConfig;
    private final RaceModifierRegistry raceModifiers;
    private final ClassModifierRegistry classModifiers;
    private static final long UNBOUND_SESSION_EPOCH = Long.MIN_VALUE;

    private record CachedStats(CharacterStats stats, long sessionEpoch) {
    }

    private final Map<UUID, CachedStats> statsCache = new ConcurrentHashMap<>();
    private final Map<UUID, Map<String, StatModifier>> customModifiers = new ConcurrentHashMap<>();
    private final Map<UUID, Map<String, ResourceModifier>> customResourceModifiers = new ConcurrentHashMap<>();
    private final List<StatModifierProvider> providers = new CopyOnWriteArrayList<>();
    private final CopyOnWriteArrayList<StatChangeListener> listeners = new CopyOnWriteArrayList<>();

    public StatManager(
            StatConfig statConfig,
            RaceModifierRegistry raceModifiers,
            ClassModifierRegistry classModifiers
    ) {
        this.statConfig = statConfig != null ? statConfig : StatConfig.defaults();
        this.raceModifiers = raceModifiers != null ? raceModifiers : RaceModifierRegistry.blueprintDefaults();
        this.classModifiers = classModifiers != null ? classModifiers : ClassModifierRegistry.blueprintDefaults();
    }

    /**
     * Recomputes all 9 stats and 4 max resources for the given {@link CharacterData}.
     */
    public CharacterStats recalculate(CharacterData data) {
        return recalculate(data, UNBOUND_SESSION_EPOCH);
    }

    /** Recomputes and caches stats tagged to the online session that requested the work. */
    // Serialize provider evaluation with cache publication, including same-epoch gear changes.
    public synchronized CharacterStats recalculate(CharacterData data, long sessionEpoch) {
        Objects.requireNonNull(data, "data must not be null");
        return recalculateAndCache(data.getUuid(), calculate(data), sessionEpoch);
    }

    /** Computes stats without changing the cache or notifying listeners. */
    public CharacterStats calculateSnapshotOnly(CharacterData data) {
        Objects.requireNonNull(data, "data must not be null");
        return calculate(data);
    }

    private CharacterStats calculate(CharacterData data) {
        UUID uuid = data.getUuid();
        BaseStats base = statConfig.baseStatsForLevel(data.getLevel());

        List<StatModifier> allStatMods = new ArrayList<>();
        List<ResourceModifier> allResMods = new ArrayList<>();
        if (data.hasRace()) {
            allStatMods.addAll(raceModifiers.getStatModifiers(data.getRace()));
            allResMods.addAll(raceModifiers.getResourceModifiers(data.getRace()));
        }
        if (data.hasPlayerClass()) {
            allStatMods.addAll(classModifiers.getStatModifiers(data.getPlayerClass()));
            allResMods.addAll(classModifiers.getResourceModifiers(data.getPlayerClass()));
        }
        for (StatModifierProvider provider : providers) {
            var providedStats = provider.getStatModifiers(data);
            if (providedStats != null) allStatMods.addAll(providedStats);
            var providedResources = provider.getResourceModifiers(data);
            if (providedResources != null) allResMods.addAll(providedResources);
        }
        Map<String, StatModifier> customStatMap = customModifiers.get(uuid);
        if (customStatMap != null) allStatMods.addAll(customStatMap.values());
        Map<String, ResourceModifier> customResourceMap = customResourceModifiers.get(uuid);
        if (customResourceMap != null) allResMods.addAll(customResourceMap.values());
        return CharacterStats.calculate(uuid, base, allStatMods, allResMods, statConfig);
    }

    private CharacterStats recalculateAndCache(UUID uuid, CharacterStats computed, long sessionEpoch) {
        AtomicReference<CachedStats> previous = new AtomicReference<>();
        AtomicBoolean accepted = new AtomicBoolean();
        CachedStats stored = statsCache.compute(uuid, (ignored, existing) -> {
            previous.set(existing);
            if (sessionEpoch != UNBOUND_SESSION_EPOCH && existing != null
                    && existing.sessionEpoch() != UNBOUND_SESSION_EPOCH
                    && existing.sessionEpoch() > sessionEpoch) {
                return existing;
            }
            accepted.set(true);
            long storedEpoch = sessionEpoch == UNBOUND_SESSION_EPOCH && existing != null
                    ? existing.sessionEpoch() : sessionEpoch;
            return new CachedStats(computed, storedEpoch);
        });
        if (accepted.get()) {
            CachedStats old = previous.get();
            notifyListeners(uuid, old != null ? old.stats() : null, computed);
            return computed;
        }
        return stored.stats();
    }

    /**
     * Computes baseline stats safely for a player who has not yet created a {@link CharacterData}
     * (e.g. connected for the first time before choosing a Race).
     */
    public CharacterStats recalculateUnassigned(UUID uuid) {
        return recalculateUnassigned(uuid, UNBOUND_SESSION_EPOCH);
    }

    public CharacterStats recalculateUnassigned(UUID uuid, long sessionEpoch) {
        Objects.requireNonNull(uuid, "uuid must not be null");
        BaseStats base = statConfig.baseStatsForLevel(1);
        Map<String, StatModifier> customStatMap = customModifiers.get(uuid);
        Map<String, ResourceModifier> customResMap = customResourceModifiers.get(uuid);

        CharacterStats computed = CharacterStats.calculate(
                uuid,
                base,
                customStatMap != null ? customStatMap.values() : List.of(),
                customResMap != null ? customResMap.values() : List.of(),
                statConfig
        );
        return recalculateAndCache(uuid, computed, sessionEpoch);
    }

    /** Validates the exact notification and its originating session before dispatching it. */
    public boolean isSnapshotForSession(UUID uuid, long epoch, CharacterStats snapshot) {
        CachedStats entry = statsCache.get(uuid);
        return entry != null && entry.sessionEpoch() == epoch && entry.stats() == snapshot;
    }

    public Optional<CharacterStats> getStats(UUID uuid) {
        if (uuid == null) {
            return Optional.empty();
        }
        CachedStats entry = statsCache.get(uuid);
        return entry != null ? Optional.of(entry.stats()) : Optional.empty();
    }

    public CharacterStats getOrCalculate(CharacterData data) {
        Objects.requireNonNull(data, "data must not be null");
        CachedStats cached = statsCache.get(data.getUuid());
        return cached != null ? cached.stats() : recalculate(data);
    }

    public void addCustomModifier(UUID uuid, StatModifier modifier) {
        Objects.requireNonNull(uuid, "uuid must not be null");
        Objects.requireNonNull(modifier, "modifier must not be null");
        customModifiers.computeIfAbsent(uuid, ignored -> new ConcurrentHashMap<>())
                .put(modifier.id(), modifier);
    }

    public boolean removeCustomModifier(UUID uuid, String modifierId) {
        if (uuid == null || modifierId == null) {
            return false;
        }
        Map<String, StatModifier> map = customModifiers.get(uuid);
        return map != null && map.remove(modifierId) != null;
    }

    public void addCustomResourceModifier(UUID uuid, ResourceModifier modifier) {
        Objects.requireNonNull(uuid, "uuid must not be null");
        Objects.requireNonNull(modifier, "modifier must not be null");
        customResourceModifiers.computeIfAbsent(uuid, ignored -> new ConcurrentHashMap<>())
                .put(modifier.id(), modifier);
    }

    public boolean removeCustomResourceModifier(UUID uuid, String modifierId) {
        if (uuid == null || modifierId == null) {
            return false;
        }
        Map<String, ResourceModifier> map = customResourceModifiers.get(uuid);
        return map != null && map.remove(modifierId) != null;
    }

    public void registerProvider(StatModifierProvider provider) {
        Objects.requireNonNull(provider, "provider must not be null");
        providers.add(provider);
    }

    public void registerListener(StatChangeListener listener) {
        Objects.requireNonNull(listener, "listener must not be null");
        listeners.addIfAbsent(listener);
    }

    public boolean unregisterListener(StatChangeListener listener) {
        return listener != null && listeners.remove(listener);
    }

    /** Removes cached stats only when they still belong to the specified player session. */
    public void invalidateIfEpoch(UUID uuid, long expectedSessionEpoch) {
        if (uuid != null) {
            statsCache.computeIfPresent(uuid, (ignored, entry) ->
                    entry.sessionEpoch() == expectedSessionEpoch ? null : entry);
        }
    }

    public void invalidate(UUID uuid) {
        if (uuid != null) {
            statsCache.remove(uuid);
            customModifiers.remove(uuid);
            customResourceModifiers.remove(uuid);
        }
    }

    public void clearAll() {
        statsCache.clear();
        customModifiers.clear();
        customResourceModifiers.clear();
    }

    public StatConfig getStatConfig() {
        return statConfig;
    }

    public RaceModifierRegistry getRaceModifiers() {
        return raceModifiers;
    }

    public ClassModifierRegistry getClassModifiers() {
        return classModifiers;
    }

    private void notifyListeners(UUID uuid, CharacterStats previous, CharacterStats current) {
        for (StatChangeListener listener : listeners) {
            try {
                listener.onStatsRecalculated(uuid, previous, current);
            } catch (RuntimeException ex) {
                java.util.logging.Logger.getLogger(StatManager.class.getName()).log(
                        java.util.logging.Level.WARNING,
                        "StatChangeListener " + listener.getClass().getName()
                                + " failed for player " + uuid,
                        ex
                );
            }
        }
    }
}

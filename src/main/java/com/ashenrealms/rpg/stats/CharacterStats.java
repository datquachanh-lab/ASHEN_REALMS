package com.ashenrealms.rpg.stats;

import com.ashenrealms.rpg.resources.ResourceModifier;
import com.ashenrealms.rpg.resources.ResourceType;

import java.util.Collection;
import java.util.Collections;
import java.util.EnumMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.UUID;

/**
 * Immutable calculated snapshot of a character's base stats, deduplicated modifiers,
 * final 9 stats, and computed maximum values for the 4 resources.
 */
public final class CharacterStats {

    private final UUID ownerUuid;
    private final BaseStats baseStats;
    private final Map<String, StatModifier> statModifiers;
    private final Map<String, ResourceModifier> resourceModifiers;
    private final Map<StatType, Double> finalStats;
    private final Map<ResourceType, Double> maxResources;

    private CharacterStats(
            UUID ownerUuid,
            BaseStats baseStats,
            Map<String, StatModifier> statModifiers,
            Map<String, ResourceModifier> resourceModifiers,
            Map<StatType, Double> finalStats,
            Map<ResourceType, Double> maxResources
    ) {
        this.ownerUuid = Objects.requireNonNull(ownerUuid, "ownerUuid must not be null");
        this.baseStats = Objects.requireNonNull(baseStats, "baseStats must not be null");
        this.statModifiers = Collections.unmodifiableMap(new LinkedHashMap<>(statModifiers));
        this.resourceModifiers = Collections.unmodifiableMap(new LinkedHashMap<>(resourceModifiers));
        this.finalStats = Collections.unmodifiableMap(new EnumMap<>(finalStats));
        this.maxResources = Collections.unmodifiableMap(new EnumMap<>(maxResources));
    }

    /**
     * Deterministically computes final stats and maximum resources:
     * <ol>
     *   <li>Deduplicate modifiers by unique {@code id}.</li>
     *   <li>For each {@link StatType}: {@code final = clamp((base + sumFlat) * (1.0 + sumPercent))}.</li>
     *   <li>For each {@link ResourceType}: {@code max = clamp((baseMax + statScale + sumFlat) * (1.0 + sumPercent))}.</li>
     * </ol>
     */
    public static CharacterStats calculate(
            UUID ownerUuid,
            BaseStats baseStats,
            Collection<StatModifier> rawStatModifiers,
            Collection<ResourceModifier> rawResourceModifiers,
            StatConfig config
    ) {
        Objects.requireNonNull(ownerUuid, "ownerUuid must not be null");
        Objects.requireNonNull(baseStats, "baseStats must not be null");
        StatConfig cfg = config != null ? config : StatConfig.defaults();

        // Deduplicate by modifier ID so re-applying the same modifier never stacks twice.
        Map<String, StatModifier> uniqueStatMods = new LinkedHashMap<>();
        if (rawStatModifiers != null) {
            for (StatModifier mod : rawStatModifiers) {
                if (mod != null) {
                    uniqueStatMods.putIfAbsent(mod.id(), mod);
                }
            }
        }

        Map<String, ResourceModifier> uniqueResMods = new LinkedHashMap<>();
        if (rawResourceModifiers != null) {
            for (ResourceModifier mod : rawResourceModifiers) {
                if (mod != null) {
                    uniqueResMods.putIfAbsent(mod.id(), mod);
                }
            }
        }

        EnumMap<StatType, Double> flatStats = new EnumMap<>(StatType.class);
        EnumMap<StatType, Double> pctStats = new EnumMap<>(StatType.class);
        for (StatModifier mod : uniqueStatMods.values()) {
            if (mod.operation() == ModifierOperation.FLAT) {
                flatStats.merge(mod.statType(), mod.value(), Double::sum);
            } else {
                pctStats.merge(mod.statType(), mod.value(), Double::sum);
            }
        }

        EnumMap<StatType, Double> computedStats = new EnumMap<>(StatType.class);
        for (StatType type : StatType.values()) {
            double base = baseStats.get(type);
            double flat = flatStats.getOrDefault(type, 0.0);
            double pct = pctStats.getOrDefault(type, 0.0);
            double result = computeOrdered(base, flat, pct, type.getMinValue(), type.getMaxValue());
            computedStats.put(type, result);
        }

        EnumMap<ResourceType, Double> flatRes = new EnumMap<>(ResourceType.class);
        EnumMap<ResourceType, Double> pctRes = new EnumMap<>(ResourceType.class);
        for (ResourceModifier mod : uniqueResMods.values()) {
            if (mod.operation() == ModifierOperation.FLAT) {
                flatRes.merge(mod.resourceType(), mod.value(), Double::sum);
            } else {
                pctRes.merge(mod.resourceType(), mod.value(), Double::sum);
            }
        }

        EnumMap<ResourceType, Double> computedMaxRes = new EnumMap<>(ResourceType.class);
        for (ResourceType type : ResourceType.values()) {
            double baseMax = cfg.getBaseResource(type) + statScalingFor(type, computedStats, cfg);
            double flat = flatRes.getOrDefault(type, 0.0);
            double pct = pctRes.getOrDefault(type, 0.0);
            double maxVal = computeOrdered(baseMax, flat, pct, type.getMinMaximum(), type.getMaxCap());
            computedMaxRes.put(type, maxVal);
        }

        return new CharacterStats(
                ownerUuid,
                baseStats,
                uniqueStatMods,
                uniqueResMods,
                computedStats,
                computedMaxRes
        );
    }

    private static double statScalingFor(
            ResourceType type,
            Map<StatType, Double> finalStats,
            StatConfig cfg
    ) {
        return switch (type) {
            case HP -> finalStats.getOrDefault(StatType.VIT, 0.0) * cfg.getVitToHp();
            case MP -> finalStats.getOrDefault(StatType.WIS, 0.0) * cfg.getWisToMp();
            case STA -> finalStats.getOrDefault(StatType.AGI, 0.0) * cfg.getAgiToSta();
            case POISE -> finalStats.getOrDefault(StatType.DEF, 0.0) * cfg.getDefToPoise();
        };
    }

    private static double computeOrdered(
            double base,
            double sumFlat,
            double sumPercent,
            double minAllowed,
            double maxAllowed
    ) {
        double withFlat = base + sumFlat;
        if (!Double.isFinite(withFlat)) {
            withFlat = maxAllowed;
        }
        double multiplier = Math.max(0.0, 1.0 + sumPercent);
        double scaled = withFlat * multiplier;
        if (!Double.isFinite(scaled)) {
            scaled = maxAllowed;
        }
        return Math.max(minAllowed, Math.min(maxAllowed, scaled));
    }

    public UUID getOwnerUuid() {
        return ownerUuid;
    }

    public BaseStats getBaseStats() {
        return baseStats;
    }

    public double getBase(StatType type) {
        return baseStats.get(type);
    }

    public double getFinal(StatType type) {
        Objects.requireNonNull(type, "type must not be null");
        return finalStats.getOrDefault(type, type.getMinValue());
    }

    public int getFinalRounded(StatType type) {
        return (int) Math.round(getFinal(type));
    }

    public Map<StatType, Double> getFinalStats() {
        return finalStats;
    }

    public double getMaxResource(ResourceType type) {
        Objects.requireNonNull(type, "type must not be null");
        return maxResources.getOrDefault(type, type.getMinMaximum());
    }

    public int getMaxResourceRounded(ResourceType type) {
        return (int) Math.round(getMaxResource(type));
    }

    public Map<ResourceType, Double> getMaxResources() {
        return maxResources;
    }

    public Collection<StatModifier> getModifiers() {
        return statModifiers.values();
    }

    public Collection<ResourceModifier> getResourceModifiers() {
        return resourceModifiers.values();
    }

    public List<StatModifier> getModifiersBySource(StatModifierSource source) {
        return statModifiers.values().stream()
                .filter(mod -> mod.source() == source)
                .toList();
    }

    public boolean hasModifier(String modifierId) {
        return modifierId != null && statModifiers.containsKey(modifierId);
    }
}

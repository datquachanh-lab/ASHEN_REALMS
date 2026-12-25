package com.ashenrealms.rpg.items;

import com.ashenrealms.rpg.stats.StatType;

import java.util.Collections;
import java.util.EnumMap;
import java.util.Map;
import java.util.Objects;
import java.util.Set;

/**
 * Equipment set definition supporting 2/4/6 piece threshold bonuses (M3-Q07 Option B).
 */
public record SetDefinition(
        String id,
        String displayName,
        Set<String> pieceTemplateIds,
        Map<StatType, Double> bonus2,
        Map<StatType, Double> bonus4,
        Map<StatType, Double> bonus6
) {
    public SetDefinition {
        if (id == null || id.isBlank()) {
            throw new IllegalArgumentException("set id must not be blank");
        }
        if (displayName == null || displayName.isBlank()) {
            throw new IllegalArgumentException("set displayName must not be blank");
        }
        Objects.requireNonNull(pieceTemplateIds, "pieceTemplateIds must not be null");
        pieceTemplateIds = Set.copyOf(pieceTemplateIds);
        bonus2 = immutableStats(bonus2);
        bonus4 = immutableStats(bonus4);
        bonus6 = immutableStats(bonus6);
    }

    /**
     * Returns cumulative stat bonuses active when {@code equippedCount} pieces of this set are worn.
     */
    public Map<StatType, Double> activeBonuses(int equippedCount) {
        if (equippedCount < 2) {
            return Map.of();
        }
        EnumMap<StatType, Double> total = new EnumMap<>(StatType.class);
        mergeInto(total, bonus2);
        if (equippedCount >= 4) {
            mergeInto(total, bonus4);
        }
        if (equippedCount >= 6) {
            mergeInto(total, bonus6);
        }
        return Collections.unmodifiableMap(total);
    }

    private static Map<StatType, Double> immutableStats(Map<StatType, Double> source) {
        if (source == null || source.isEmpty()) {
            return Map.of();
        }
        EnumMap<StatType, Double> copy = new EnumMap<>(StatType.class);
        for (Map.Entry<StatType, Double> entry : source.entrySet()) {
            Objects.requireNonNull(entry.getKey(), "stat key must not be null");
            double val = Objects.requireNonNull(entry.getValue(), "stat value must not be null");
            if (!Double.isFinite(val)) {
                throw new IllegalArgumentException("set bonus must be finite: " + entry.getKey());
            }
            copy.put(entry.getKey(), val);
        }
        return Collections.unmodifiableMap(copy);
    }

    private static void mergeInto(EnumMap<StatType, Double> target, Map<StatType, Double> source) {
        for (Map.Entry<StatType, Double> entry : source.entrySet()) {
            target.merge(entry.getKey(), entry.getValue(), Double::sum);
        }
    }
}

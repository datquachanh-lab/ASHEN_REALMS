package com.ashenrealms.rpg.items;

import com.ashenrealms.rpg.stats.StatType;

import java.util.Collections;
import java.util.EnumMap;
import java.util.Map;
import java.util.Objects;

/**
 * Immutable rune definition loaded from {@code config/runes.yml}.
 */
public record RuneDefinition(
        String id,
        RuneType runeType,
        String displayName,
        Map<StatType, Double> statBonuses,
        AssetDescriptor asset
) {
    public RuneDefinition {
        if (id == null || id.isBlank()) {
            throw new IllegalArgumentException("rune id must not be blank");
        }
        Objects.requireNonNull(runeType, "runeType must not be null");
        if (displayName == null || displayName.isBlank()) {
            throw new IllegalArgumentException("rune displayName must not be blank");
        }
        Objects.requireNonNull(statBonuses, "statBonuses must not be null");
        Objects.requireNonNull(asset, "asset must not be null");

        EnumMap<StatType, Double> copy = new EnumMap<>(StatType.class);
        for (Map.Entry<StatType, Double> entry : statBonuses.entrySet()) {
            Objects.requireNonNull(entry.getKey(), "stat key must not be null");
            double val = Objects.requireNonNull(entry.getValue(), "stat value must not be null");
            if (!Double.isFinite(val)) {
                throw new IllegalArgumentException("stat bonus must be finite: " + entry.getKey());
            }
            copy.put(entry.getKey(), val);
        }
        statBonuses = Collections.unmodifiableMap(copy);
    }
}

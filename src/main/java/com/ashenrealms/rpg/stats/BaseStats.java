package com.ashenrealms.rpg.stats;

import java.util.Collections;
import java.util.EnumMap;
import java.util.Map;
import java.util.Objects;

/**
 * Immutable container holding validated base values for all 9 RPG {@link StatType}s.
 */
public final class BaseStats {

    private final Map<StatType, Double> values;

    public BaseStats(Map<StatType, Double> values) {
        Objects.requireNonNull(values, "values must not be null");
        EnumMap<StatType, Double> validated = new EnumMap<>(StatType.class);
        for (StatType type : StatType.values()) {
            Double raw = values.get(type);
            if (raw == null) {
                throw new IllegalArgumentException("Missing base stat value for: " + type.name());
            }
            if (!Double.isFinite(raw) || raw < type.getMinValue()) {
                throw new IllegalArgumentException("Invalid base stat value for " + type.name() + ": " + raw);
            }
            validated.put(type, type.clamp(raw));
        }
        this.values = Collections.unmodifiableMap(validated);
    }

    public static BaseStats defaults() {
        EnumMap<StatType, Double> map = new EnumMap<>(StatType.class);
        map.put(StatType.STR, 10.0);
        map.put(StatType.INT, 10.0);
        map.put(StatType.VIT, 10.0);
        map.put(StatType.AGI, 10.0);
        map.put(StatType.DEX, 10.0);
        map.put(StatType.WIS, 10.0);
        map.put(StatType.DEF, 10.0);
        map.put(StatType.CRIT, 5.0);
        map.put(StatType.RES, 10.0);
        return new BaseStats(map);
    }

    public double get(StatType statType) {
        Objects.requireNonNull(statType, "statType must not be null");
        return values.getOrDefault(statType, statType.getMinValue());
    }

    public BaseStats with(StatType statType, double value) {
        Objects.requireNonNull(statType, "statType must not be null");
        if (!Double.isFinite(value) || value < statType.getMinValue()) {
            throw new IllegalArgumentException("Invalid base stat value for " + statType.name() + ": " + value);
        }
        EnumMap<StatType, Double> updated = new EnumMap<>(values);
        updated.put(statType, statType.clamp(value));
        return new BaseStats(updated);
    }

    public Map<StatType, Double> asMap() {
        return values;
    }
}

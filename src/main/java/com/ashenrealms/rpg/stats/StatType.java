package com.ashenrealms.rpg.stats;

import java.util.Arrays;
import java.util.Locale;
import java.util.Optional;

/**
 * The 9 RPG character attributes defined in MASTER_BLUEPRINT.md (Phần II.1).
 */
public enum StatType {

    STR("str", "STR", 0.0, 1_000_000.0),
    INT("int", "INT", 0.0, 1_000_000.0),
    VIT("vit", "VIT", 0.0, 1_000_000.0),
    AGI("agi", "AGI", 0.0, 1_000_000.0),
    DEX("dex", "DEX", 0.0, 1_000_000.0),
    WIS("wis", "WIS", 0.0, 1_000_000.0),
    DEF("def", "DEF", 0.0, 1_000_000.0),
    CRIT("crit", "CRIT", 0.0, 100.0),
    RES("res", "RES", 0.0, 1_000_000.0);

    private final String key;
    private final String displayName;
    private final double minValue;
    private final double maxValue;

    StatType(String key, String displayName, double minValue, double maxValue) {
        this.key = key;
        this.displayName = displayName;
        this.minValue = minValue;
        this.maxValue = maxValue;
    }

    public String getKey() {
        return key;
    }

    public String getDisplayName() {
        return displayName;
    }

    public double getMinValue() {
        return minValue;
    }

    public double getMaxValue() {
        return maxValue;
    }

    public double clamp(double value) {
        if (!Double.isFinite(value)) {
            return minValue;
        }
        return Math.max(minValue, Math.min(maxValue, value));
    }

    public static Optional<StatType> fromKey(String raw) {
        if (raw == null || raw.isBlank()) {
            return Optional.empty();
        }
        String normalized = raw.trim().toLowerCase(Locale.ROOT);
        return Arrays.stream(values())
                .filter(type -> type.key.equals(normalized) || type.name().equalsIgnoreCase(normalized))
                .findFirst();
    }
}

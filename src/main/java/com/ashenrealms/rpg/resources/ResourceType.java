package com.ashenrealms.rpg.resources;

import java.util.Arrays;
import java.util.Locale;
import java.util.Optional;

/**
 * The 4 combat/character resources defined in MASTER_BLUEPRINT.md (Phần II.1).
 */
public enum ResourceType {

    HP("hp", "HP", 1.0, 10_000_000.0),
    MP("mp", "MP", 0.0, 10_000_000.0),
    STA("sta", "STA", 0.0, 10_000_000.0),
    POISE("poise", "Poise", 0.0, 10_000_000.0);

    private final String key;
    private final String displayName;
    private final double minMaximum;
    private final double maxCap;

    ResourceType(String key, String displayName, double minMaximum, double maxCap) {
        this.key = key;
        this.displayName = displayName;
        this.minMaximum = minMaximum;
        this.maxCap = maxCap;
    }

    public String getKey() {
        return key;
    }

    public String getDisplayName() {
        return displayName;
    }

    public double getMinMaximum() {
        return minMaximum;
    }

    public double getMaxCap() {
        return maxCap;
    }

    public double clampMaximum(double value) {
        if (!Double.isFinite(value)) {
            return minMaximum;
        }
        return Math.max(minMaximum, Math.min(maxCap, value));
    }

    public static Optional<ResourceType> fromKey(String raw) {
        if (raw == null || raw.isBlank()) {
            return Optional.empty();
        }
        String normalized = raw.trim().toLowerCase(Locale.ROOT);
        return Arrays.stream(values())
                .filter(type -> type.key.equals(normalized) || type.name().equalsIgnoreCase(normalized))
                .findFirst();
    }
}

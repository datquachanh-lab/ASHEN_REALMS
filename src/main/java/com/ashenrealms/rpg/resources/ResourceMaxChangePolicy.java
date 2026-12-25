package com.ashenrealms.rpg.resources;

import java.util.Locale;

/**
 * Centralized policy governing how a resource's {@code current} value reacts
 * when its {@code maximum} value changes.
 *
 * <p>Default policy is {@link #CLAMP_CURRENT}: current value is preserved when maximum
 * increases (never auto-refilled) and clamped down when maximum decreases.
 */
public enum ResourceMaxChangePolicy {

    /**
     * Preserves current value on max increase and clamps {@code current <= newMax} on decrease.
     */
    CLAMP_CURRENT,

    /**
     * Preserves the previous {@code current / oldMax} ratio, clamped to {@code [0, newMax]}.
     */
    PRESERVE_RATIO;

    public static ResourceMaxChangePolicy fromString(String raw, ResourceMaxChangePolicy fallback) {
        if (raw == null || raw.isBlank()) {
            return fallback;
        }
        String normalized = raw.trim().toUpperCase(Locale.ROOT);
        for (ResourceMaxChangePolicy policy : values()) {
            if (policy.name().equals(normalized)) {
                return policy;
            }
        }
        return fallback;
    }
}

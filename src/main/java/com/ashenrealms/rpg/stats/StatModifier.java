package com.ashenrealms.rpg.stats;

import java.util.Objects;

/**
 * Immutable modifier targeting a single {@link StatType}.
 *
 * <p>Unique {@code id} prevents double-stacking the same modifier source during recalculation.
 */
public record StatModifier(
        String id,
        StatModifierSource source,
        StatType statType,
        ModifierOperation operation,
        double value
) {

    public StatModifier {
        if (id == null || id.isBlank()) {
            throw new IllegalArgumentException("StatModifier id must not be blank");
        }
        Objects.requireNonNull(source, "source must not be null");
        Objects.requireNonNull(statType, "statType must not be null");
        Objects.requireNonNull(operation, "operation must not be null");
        if (!Double.isFinite(value)) {
            throw new IllegalArgumentException("StatModifier value must be finite: " + value);
        }
    }
}

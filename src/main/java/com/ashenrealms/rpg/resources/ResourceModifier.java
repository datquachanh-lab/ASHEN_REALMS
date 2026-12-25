package com.ashenrealms.rpg.resources;

import com.ashenrealms.rpg.stats.ModifierOperation;
import com.ashenrealms.rpg.stats.StatModifierSource;

import java.util.Objects;

/**
 * Immutable modifier targeting a single {@link ResourceType} maximum value.
 */
public record ResourceModifier(
        String id,
        StatModifierSource source,
        ResourceType resourceType,
        ModifierOperation operation,
        double value
) {

    public ResourceModifier {
        if (id == null || id.isBlank()) {
            throw new IllegalArgumentException("ResourceModifier id must not be blank");
        }
        Objects.requireNonNull(source, "source must not be null");
        Objects.requireNonNull(resourceType, "resourceType must not be null");
        Objects.requireNonNull(operation, "operation must not be null");
        if (!Double.isFinite(value)) {
            throw new IllegalArgumentException("ResourceModifier value must be finite: " + value);
        }
    }
}

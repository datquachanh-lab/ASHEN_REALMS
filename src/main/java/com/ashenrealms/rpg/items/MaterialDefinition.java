package com.ashenrealms.rpg.items;

import java.util.Objects;

/**
 * Crafting material definition (7 worlds x 2 materials per world = 14 materials).
 */
public record MaterialDefinition(
        String id,
        String displayName,
        int floor,
        AssetDescriptor asset
) {
    public static final int MIN_FLOOR = 1;
    public static final int MAX_FLOOR = 7;

    public MaterialDefinition {
        if (id == null || id.isBlank()) {
            throw new IllegalArgumentException("material id must not be blank");
        }
        if (displayName == null || displayName.isBlank()) {
            throw new IllegalArgumentException("material displayName must not be blank");
        }
        if (floor < MIN_FLOOR || floor > MAX_FLOOR) {
            throw new IllegalArgumentException("material world/floor must be in [1..7], got: " + floor);
        }
        Objects.requireNonNull(asset, "asset must not be null");
    }
}

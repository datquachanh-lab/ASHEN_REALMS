package com.ashenrealms.rpg.items;

import java.util.Objects;

/**
 * Bukkit-independent asset descriptor (M3-Q08 Option A).
 *
 * <p>Pure-Java domain objects carry string keys only; the Paper adapter layer resolves them to
 * {@code Material}, {@code NamespacedKey}, or armor layer textures.
 */
public record AssetDescriptor(
        String placeholderKey,
        String modelKey,
        String armorLayerKey
) {
    public AssetDescriptor {
        placeholderKey = requireNonBlank(placeholderKey, "placeholderKey");
        modelKey = normalizeOptional(modelKey);
        armorLayerKey = normalizeOptional(armorLayerKey);
    }

    public static AssetDescriptor ofPlaceholder(String placeholderKey) {
        return new AssetDescriptor(placeholderKey, null, null);
    }

    private static String requireNonBlank(String value, String field) {
        if (value == null || value.isBlank()) {
            throw new IllegalArgumentException(field + " must not be blank");
        }
        return value.trim();
    }

    private static String normalizeOptional(String value) {
        if (value == null || value.isBlank()) {
            return null;
        }
        return value.trim();
    }

    public boolean hasCustomModel() {
        return Objects.nonNull(modelKey);
    }

    public boolean hasArmorLayer() {
        return Objects.nonNull(armorLayerKey);
    }
}

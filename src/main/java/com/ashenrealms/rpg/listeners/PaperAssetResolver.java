package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.items.AssetDescriptor;
import org.bukkit.Material;
import org.bukkit.NamespacedKey;

import java.util.Locale;
import java.util.Objects;
import java.util.Optional;

/**
 * Paper adapter resolving Pure-Java {@link AssetDescriptor} keys into Bukkit {@link Material}
 * and {@link NamespacedKey} instances (M3-Q08 Option A).
 */
public final class PaperAssetResolver {

    private PaperAssetResolver() {
    }

    public static Material resolveMaterial(AssetDescriptor asset, Material fallback) {
        Objects.requireNonNull(fallback, "fallback must not be null");
        if (asset == null) {
            return fallback;
        }
        return resolveMaterial(asset.placeholderKey(), fallback);
    }

    public static Material resolveMaterial(String placeholderKey, Material fallback) {
        Objects.requireNonNull(fallback, "fallback must not be null");
        if (placeholderKey == null || placeholderKey.isBlank()) {
            return fallback;
        }
        String normalized = placeholderKey.trim().toUpperCase(Locale.ROOT);
        Material matched = Material.matchMaterial(normalized);
        if (matched == null || matched == Material.AIR || matched == Material.CAVE_AIR || matched == Material.VOID_AIR) {
            return fallback;
        }
        return matched;
    }

    public static Optional<NamespacedKey> resolveModelKey(AssetDescriptor asset) {
        if (asset == null || !asset.hasCustomModel()) {
            return Optional.empty();
        }
        return resolveModelKey(asset.modelKey());
    }

    public static Optional<NamespacedKey> resolveModelKey(String modelKey) {
        if (modelKey == null || modelKey.isBlank()) {
            return Optional.empty();
        }
        return Optional.ofNullable(NamespacedKey.fromString(modelKey.trim()));
    }
}

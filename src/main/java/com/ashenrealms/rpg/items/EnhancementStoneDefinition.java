package com.ashenrealms.rpg.items;

import java.util.Objects;

/**
 * Enhancement stone definition for tiers T1..T7 (supporting T1..T7 upgrade and 5:1 Stone Fusion).
 */
public record EnhancementStoneDefinition(
        String id,
        Tier tier,
        String displayName,
        AssetDescriptor asset
) {
    public EnhancementStoneDefinition {
        if (id == null || id.isBlank()) {
            throw new IllegalArgumentException("stone id must not be blank");
        }
        Objects.requireNonNull(tier, "tier must not be null");
        if (displayName == null || displayName.isBlank()) {
            throw new IllegalArgumentException("stone displayName must not be blank");
        }
        Objects.requireNonNull(asset, "asset must not be null");
    }
}

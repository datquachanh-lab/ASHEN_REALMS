package com.ashenrealms.rpg.crafting;

import com.ashenrealms.rpg.items.Rarity;
import com.ashenrealms.rpg.items.Tier;

import java.util.Objects;

/**
 * Immutable T1-only dual-material crafting recipe (M3-Q04 Option B).
 */
public record CraftingRecipe(
        String id,
        String templateId,
        Tier tier,
        Rarity rarity,
        String materialAId,
        long materialAAmount,
        String materialBId,
        long materialBAmount,
        long goldCost
) {
    public CraftingRecipe {
        if (id == null || id.isBlank()) {
            throw new IllegalArgumentException("recipe id must not be blank");
        }
        id = id.trim();
        if (templateId == null || templateId.isBlank()) {
            throw new IllegalArgumentException("templateId must not be blank");
        }
        templateId = templateId.trim();
        Objects.requireNonNull(tier, "tier must not be null");
        if (tier != Tier.T1) {
            throw new IllegalArgumentException("Direct crafting is restricted to Tier.T1 only (M3-Q04=B), got: " + tier);
        }
        Objects.requireNonNull(rarity, "rarity must not be null");
        if (materialAId == null || materialAId.isBlank()) {
            throw new IllegalArgumentException("materialAId must not be blank");
        }
        materialAId = materialAId.trim();
        if (materialBId == null || materialBId.isBlank()) {
            throw new IllegalArgumentException("materialBId must not be blank");
        }
        materialBId = materialBId.trim();
        if (materialAId.equals(materialBId)) {
            throw new IllegalArgumentException("Dual-material recipe requires two distinct materials, got: " + materialAId);
        }
        if (materialAAmount <= 0L || materialBAmount <= 0L) {
            throw new IllegalArgumentException("material amounts must be > 0");
        }
        if (goldCost < 0L) {
            throw new IllegalArgumentException("goldCost must be >= 0, got: " + goldCost);
        }
    }
}

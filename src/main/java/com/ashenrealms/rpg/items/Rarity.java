package com.ashenrealms.rpg.items;

import java.util.Arrays;
import java.util.Locale;
import java.util.Optional;

/**
 * Item rarities with exact Master Blueprint multipliers (M3-Q06 / BLOCKER-01).
 */
public enum Rarity {

    COMMON("Common", 1.00),
    UNCOMMON("Uncommon", 1.08),
    RARE("Rare", 1.18),
    EPIC("Epic", 1.32),
    LEGENDARY("Legendary", 1.50),
    MYTHIC("Mythic", 1.75);

    private final String displayName;
    private final double multiplier;

    Rarity(String displayName, double multiplier) {
        this.displayName = displayName;
        this.multiplier = multiplier;
    }

    public String getDisplayName() {
        return displayName;
    }

    public double getMultiplier() {
        return multiplier;
    }

    public static Optional<Rarity> fromKey(String raw) {
        if (raw == null || raw.isBlank()) {
            return Optional.empty();
        }
        String normalized = raw.trim().toUpperCase(Locale.ROOT);
        return Arrays.stream(values())
                .filter(rarity -> rarity.name().equals(normalized))
                .findFirst();
    }
}

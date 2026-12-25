package com.ashenrealms.rpg.items;

import java.util.Arrays;
import java.util.Locale;
import java.util.Optional;

/**
 * The 6 rune types supported for socket infusion (M3-Q07 Option B).
 */
public enum RuneType {

    RUBY("ruby", "Ruby"),
    SAPPHIRE("sapphire", "Sapphire"),
    EMERALD("emerald", "Emerald"),
    TOPAZ("topaz", "Topaz"),
    AMETHYST("amethyst", "Amethyst"),
    DIAMOND("diamond", "Diamond");

    private final String id;
    private final String displayName;

    RuneType(String id, String displayName) {
        this.id = id;
        this.displayName = displayName;
    }

    public String getId() {
        return id;
    }

    public String getDisplayName() {
        return displayName;
    }

    public static Optional<RuneType> fromKey(String raw) {
        if (raw == null || raw.isBlank()) {
            return Optional.empty();
        }
        String normalized = raw.trim().toLowerCase(Locale.ROOT);
        return Arrays.stream(values())
                .filter(type -> type.id.equals(normalized) || type.name().equalsIgnoreCase(normalized))
                .findFirst();
    }
}

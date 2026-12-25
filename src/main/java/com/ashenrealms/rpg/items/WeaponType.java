package com.ashenrealms.rpg.items;

import java.util.Arrays;
import java.util.List;
import java.util.Locale;
import java.util.Optional;

/**
 * The 12 weapon lines (3 per playable class) locked by M3-Q06 Option B.
 */
public enum WeaponType {

    // Vanguard (3 lines)
    GREATSWORD("greatsword", "Greatsword", "vanguard"),
    LONGSWORD("longsword", "Longsword", "vanguard"),
    WARHAMMER("warhammer", "Warhammer", "vanguard"),

    // Arcanist (3 lines)
    STAFF("staff", "Staff", "arcanist"),
    GRIMOIRE("grimoire", "Grimoire", "arcanist"),
    WAND("wand", "Wand", "arcanist"),

    // Ranger (3 lines)
    LONGBOW("longbow", "Longbow", "ranger"),
    CROSSBOW("crossbow", "Crossbow", "ranger"),
    TWIN_DAGGERS("twin_daggers", "Twin Daggers", "ranger"),

    // Warden (3 lines)
    TOWER_MACE("tower_mace", "Tower Mace", "warden"),
    HALBERD("halberd", "Halberd", "warden"),
    RUNIC_BLADE("runic_blade", "Runic Blade", "warden");

    private final String id;
    private final String displayName;
    private final String ownerClassId;

    WeaponType(String id, String displayName, String ownerClassId) {
        this.id = id;
        this.displayName = displayName;
        this.ownerClassId = ownerClassId;
    }

    public String getId() {
        return id;
    }

    public String getDisplayName() {
        return displayName;
    }

    public String getOwnerClassId() {
        return ownerClassId;
    }

    public static List<WeaponType> forClassId(String classId) {
        if (classId == null || classId.isBlank()) {
            return List.of();
        }
        String normalized = classId.trim().toLowerCase(Locale.ROOT);
        return Arrays.stream(values())
                .filter(type -> type.ownerClassId.equals(normalized))
                .toList();
    }

    public static Optional<WeaponType> fromKey(String raw) {
        if (raw == null || raw.isBlank()) {
            return Optional.empty();
        }
        String normalized = raw.trim().toLowerCase(Locale.ROOT);
        return Arrays.stream(values())
                .filter(type -> type.id.equals(normalized) || type.name().equalsIgnoreCase(normalized))
                .findFirst();
    }
}

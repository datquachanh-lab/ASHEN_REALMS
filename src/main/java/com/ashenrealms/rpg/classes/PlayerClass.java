package com.ashenrealms.rpg.classes;

import org.bukkit.Material;

import java.util.Arrays;
import java.util.List;
import java.util.Locale;
import java.util.Optional;

/**
 * The 4 playable combat classes, strictly matching MASTER_BLUEPRINT.md (Phần II.5).
 */
public enum PlayerClass {

    VANGUARD(
            "vanguard",
            "Vanguard",
            "Tank / Đấu sĩ",
            List.of("STR", "VIT", "DEF"),
            List.of(
                    "Shield Bash",
                    "Heavy Strike",
                    "Iron Wall",
                    "Counter Stance",
                    "Ultimate: Unbreakable"
            ),
            List.of(
                    "Chống chịu sát thương",
                    "Bảo vệ đồng đội",
                    "Gây sát thương vật lý cận chiến"
            ),
            Material.SHIELD
    ),
    ARCANIST(
            "arcanist",
            "Arcanist",
            "DPS phép / Khống chế",
            List.of("INT", "WIS"),
            List.of(
                    "Arcane Bolt",
                    "Flame Burst",
                    "Frost Nova",
                    "Arcane Shield",
                    "Ultimate: Meteor Fall"
            ),
            List.of(
                    "Gây sát thương phép",
                    "Khống chế kẻ địch",
                    "Gây sát thương diện rộng"
            ),
            Material.BLAZE_ROD
    ),
    RANGER(
            "ranger",
            "Ranger",
            "DPS tầm xa / Cơ động",
            List.of("DEX", "AGI", "CRIT"),
            List.of(
                    "Precise Shot",
                    "Rapid Volley",
                    "Hunter Trap",
                    "Shadow Step",
                    "Ultimate: Rain of Arrows"
            ),
            List.of(
                    "Gây sát thương tầm xa",
                    "Cơ động",
                    "Tấn công mục tiêu đơn lẻ"
            ),
            Material.BOW
    ),
    WARDEN(
            "warden",
            "Warden",
            "Hỗ trợ / Hồi phục",
            List.of("WIS", "VIT", "RES"),
            List.of(
                    "Healing Light",
                    "Sacred Shield",
                    "Purifying Wave",
                    "Guardian Bond",
                    "Ultimate: Divine Sanctuary"
            ),
            List.of(
                    "Hồi phục",
                    "Tạo khiên",
                    "Hỗ trợ đồng đội"
            ),
            Material.TOTEM_OF_UNDYING
    );

    private final String id;
    private final String displayName;
    private final String archetype;
    private final List<String> primaryStats;
    private final List<String> skills;
    private final List<String> roles;
    private final Material iconMaterial;

    PlayerClass(
            String id,
            String displayName,
            String archetype,
            List<String> primaryStats,
            List<String> skills,
            List<String> roles,
            Material iconMaterial
    ) {
        this.id = id;
        this.displayName = displayName;
        this.archetype = archetype;
        this.primaryStats = primaryStats;
        this.skills = skills;
        this.roles = roles;
        this.iconMaterial = iconMaterial;
    }

    public String getId() {
        return id;
    }

    public String getDisplayName() {
        return displayName;
    }

    public String getArchetype() {
        return archetype;
    }

    public List<String> getPrimaryStats() {
        return primaryStats;
    }

    public List<String> getSkills() {
        return skills;
    }

    public List<String> getRoles() {
        return roles;
    }

    public Material getIconMaterial() {
        return iconMaterial;
    }

    /**
     * Resolves a {@link PlayerClass} from its database id, enum name, or display name.
     *
     * @param raw raw identifier
     * @return matching class, or {@link Optional#empty()} if invalid
     */
    public static Optional<PlayerClass> fromId(String raw) {
        if (raw == null || raw.isBlank()) {
            return Optional.empty();
        }
        String normalized = raw.trim().toLowerCase(Locale.ROOT).replace(' ', '_').replace('-', '_');
        return Arrays.stream(values())
                .filter(playerClass -> playerClass.id.equals(normalized)
                        || playerClass.name().toLowerCase(Locale.ROOT).equals(normalized)
                        || playerClass.displayName.equalsIgnoreCase(raw.trim()))
                .findFirst();
    }
}

package com.ashenrealms.rpg.race;

import org.bukkit.Material;

import java.util.Arrays;
import java.util.Locale;
import java.util.Optional;

/**
 * Stable race IDs and selection order. Home floors follow the M4 Heritage routes.
 */
public enum Race {

    HUMAN(
            "human",
            "Human",
            1,
            "+3% chỉ số phụ",
            "Human Resolve",
            "Tăng 8% DMG trong 5 giây",
            Material.IRON_SWORD
    ),
    HIGH_ELF(
            "high_elf",
            "High Elf",
            2,
            "+5% Max MP, -2% Max HP",
            "Elven Focus",
            "Giảm 15% hồi chiêu kỹ năng kế tiếp",
            Material.AMETHYST_SHARD
    ),
    DWARF(
            "dwarf",
            "Dwarf",
            3,
            "+5% DEF, giảm nhẹ tốc chạy",
            "Mountain Stance",
            "Giảm 20% sát thương nhận vào trong 4 giây",
            Material.ANVIL
    ),
    DRAKARI(
            "drakari",
            "Drakari",
            6,
            "+4% DMG Lửa, -3% Kháng băng",
            "Dragon Roar",
            "Gây sát thương diện rộng và làm chậm",
            Material.BLAZE_POWDER
    ),
    BEASTFOLK(
            "beastfolk",
            "Beastfolk",
            4,
            "+4% Tốc chạy, -2% DEF",
            "Predator Instinct",
            "Tăng 12% CRIT trong 6 giây",
            Material.RABBIT_FOOT
    ),
    UMBRAKIN(
            "umbrakin",
            "Umbrakin",
            5,
            "+4% Né tránh, -3% Hồi máu nhận vào",
            "Veil of Shadow",
            "Tàng hình trong thời gian ngắn",
            Material.ENDER_PEARL
    ),
    SERAPHIM(
            "seraphim",
            "Seraphim",
            7,
            "+4% Kháng phép, -3% CRIT DMG",
            "Celestial Blessing",
            "Tạo khiên cho nhóm",
            Material.FEATHER
    );

    private final String id;
    private final String displayName;
    private final int homeFloor;
    private final String passiveDescription;
    private final String skillName;
    private final String skillDescription;
    private final Material iconMaterial;

    Race(
            String id,
            String displayName,
            int homeFloor,
            String passiveDescription,
            String skillName,
            String skillDescription,
            Material iconMaterial
    ) {
        this.id = id;
        this.displayName = displayName;
        this.homeFloor = homeFloor;
        this.passiveDescription = passiveDescription;
        this.skillName = skillName;
        this.skillDescription = skillDescription;
        this.iconMaterial = iconMaterial;
    }

    public String getId() {
        return id;
    }

    public String getDisplayName() {
        return displayName;
    }

    public int getHomeFloor() {
        return homeFloor;
    }

    public String homelandLabel() {
        return "Tầng " + homeFloor + " · " + getHomeRegion();
    }

    public String getHomeRegion() {
        return com.ashenrealms.rpg.world.TowerPortal.floorName(homeFloor);
    }

    public String getPassiveDescription() {
        return passiveDescription;
    }

    public String getSkillName() {
        return skillName;
    }

    public String getSkillDescription() {
        return skillDescription;
    }

    public Material getIconMaterial() {
        return iconMaterial;
    }

    /**
     * Resolves a {@link Race} from its database id, enum name, or display name.
     *
     * @param raw raw identifier
     * @return matching race, or {@link Optional#empty()} if invalid
     */
    public static Optional<Race> fromId(String raw) {
        if (raw == null || raw.isBlank()) {
            return Optional.empty();
        }
        String normalized = raw.trim().toLowerCase(Locale.ROOT).replace(' ', '_').replace('-', '_');
        return Arrays.stream(values())
                .filter(race -> race.id.equals(normalized)
                        || race.name().toLowerCase(Locale.ROOT).equals(normalized)
                        || race.displayName.equalsIgnoreCase(raw.trim()))
                .findFirst();
    }
}

package com.ashenrealms.rpg.gui;

import org.bukkit.NamespacedKey;

/** A common visual vocabulary for the journal, cast cue and hotbar. */
public record SkillArt(String title, Shape shape, int color) {
    public enum Shape { ARC, RING, RAY, STAR, GUARD, VOLLEY, SPIRE, WAVE }

    public static NamespacedKey model(String id) {
        return NamespacedKey.minecraft(switch (id) {
            case "shield_bash" -> "sentry_armor_trim_smithing_template";
            case "heavy_strike" -> "iron_axe";
            case "iron_wall" -> "iron_ingot";
            case "counter_stance" -> "golden_sword";
            case "unbreakable" -> "totem_of_undying";
            case "arcane_bolt" -> "echo_shard";
            case "flame_burst" -> "blaze_powder";
            case "frost_nova" -> "snowball";
            case "arcane_shield" -> "ender_pearl";
            case "meteor_fall" -> "fire_charge";
            case "precise_shot" -> "spectral_arrow";
            case "rapid_volley" -> "wind_charge";
            case "hunter_trap" -> "tripwire_hook";
            case "shadow_step" -> "rabbit_hide";
            case "rain_of_arrows" -> "firework_rocket";
            case "healing_light" -> "glowstone_dust";
            case "sacred_shield" -> "gold_ingot";
            case "purifying_wave" -> "prismarine_shard";
            case "guardian_bond" -> "chain";
            case "divine_sanctuary" -> "nether_star";
            case "human_resolve" -> "golden_apple";
            case "elven_focus" -> "emerald";
            case "mountain_stance" -> "brick";
            case "dragon_roar" -> "dragon_breath";
            case "predator_instinct" -> "rabbit_foot";
            case "veil_of_shadow" -> "phantom_membrane";
            case "celestial_blessing" -> "feather";
            case "basic_ranger" -> "bow";
            case "basic_warden", "basic_arcanist" -> "blaze_rod";
            case "basic_vanguard" -> "iron_sword";
            default -> "amethyst_shard";
        });
    }

    public static SkillArt of(String id) {
        return switch (id) {
            case "basic_vanguard" -> new SkillArt("Nhát kiếm", Shape.ARC, 0xFFD680);
            case "basic_arcanist" -> new SkillArt("Tia phép", Shape.RAY, 0xC699FF);
            case "basic_ranger" -> new SkillArt("Phát bắn", Shape.RAY, 0x86DB99);
            case "basic_warden" -> new SkillArt("Ánh sáng", Shape.RAY, 0xFFF4AB);
            case "shield_bash" -> new SkillArt("Đập khiên", Shape.GUARD, 0xFFD165);
            case "heavy_strike" -> new SkillArt("Trọng kích", Shape.ARC, 0xFF9A47);
            case "iron_wall" -> new SkillArt("Tường thép", Shape.WAVE, 0xB5DCFF);
            case "counter_stance" -> new SkillArt("Thế phản đòn", Shape.GUARD, 0xFFB453);
            case "unbreakable" -> new SkillArt("Bất khuất", Shape.SPIRE, 0xFFD448);
            case "arcane_bolt" -> new SkillArt("Đạn bí thuật", Shape.RAY, 0xAD80FF);
            case "flame_burst" -> new SkillArt("Lửa bùng", Shape.WAVE, 0xFF661F);
            case "frost_nova" -> new SkillArt("Băng lan", Shape.RING, 0x7DEFFF);
            case "arcane_shield" -> new SkillArt("Khiên bí thuật", Shape.GUARD, 0xCA90FF);
            case "meteor_fall" -> new SkillArt("Thiên thạch", Shape.SPIRE, 0xFF572D);
            case "precise_shot" -> new SkillArt("Bắn chuẩn", Shape.RAY, 0xF6E796);
            case "rapid_volley" -> new SkillArt("Loạt tên", Shape.VOLLEY, 0x7DFFA4);
            case "hunter_trap" -> new SkillArt("Bẫy săn", Shape.RING, 0xD49E66);
            case "shadow_step" -> new SkillArt("Bước bóng tối", Shape.ARC, 0xA982D6);
            case "rain_of_arrows" -> new SkillArt("Mưa tên", Shape.SPIRE, 0x65FFBA);
            case "healing_light" -> new SkillArt("Ánh sáng chữa lành", Shape.STAR, 0x9BFFC6);
            case "sacred_shield" -> new SkillArt("Khiên thiêng", Shape.GUARD, 0xFFF397);
            case "purifying_wave" -> new SkillArt("Sóng thanh tẩy", Shape.WAVE, 0x53ECCB);
            case "guardian_bond" -> new SkillArt("Liên kết hộ vệ", Shape.RING, 0xF4CE69);
            case "divine_sanctuary" -> new SkillArt("Thánh vực", Shape.SPIRE, 0xFFF6AC);
            case "human_resolve" -> new SkillArt("Ý chí Nhân loại", Shape.STAR, 0xFFCB52);
            case "elven_focus" -> new SkillArt("Tập trung", Shape.RAY, 0x63E6A0);
            case "mountain_stance" -> new SkillArt("Thế núi", Shape.GUARD, 0xDEA570);
            case "dragon_roar" -> new SkillArt("Long hống", Shape.WAVE, 0xFA7336);
            case "predator_instinct" -> new SkillArt("Bản năng săn mồi", Shape.ARC, 0xFFBC7A);
            case "veil_of_shadow" -> new SkillArt("Màn bóng tối", Shape.RING, 0x9364DC);
            case "celestial_blessing" -> new SkillArt("Phước lành thiên giới", Shape.STAR, 0xFFF4CD);
            default -> null;
        };
    }
}

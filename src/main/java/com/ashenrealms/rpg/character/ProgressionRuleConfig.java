package com.ashenrealms.rpg.character;

import org.bukkit.configuration.file.FileConfiguration;

/**
 * Immutable progression and base stat configuration loaded from {@code config.yml}.
 */
public record ProgressionRuleConfig(
        boolean requireTutorialForClass,
        int minLevelForClass,
        int startingFloor,
        int baseStr,
        int baseInt,
        int baseVit,
        int baseAgi,
        int baseDex,
        int baseWis,
        int baseDef,
        int baseCrit,
        int baseRes,
        int baseHp,
        int baseMp,
        int baseSta,
        int basePoise
) {

    public static ProgressionRuleConfig defaults() {
        return new ProgressionRuleConfig(
                true,
                1,
                1,
                10,
                10,
                10,
                10,
                10,
                10,
                10,
                5,
                10,
                100,
                50,
                100,
                50
        );
    }

    public static ProgressionRuleConfig fromConfig(FileConfiguration config) {
        if (config == null) {
            return defaults();
        }
        return new ProgressionRuleConfig(
                config.getBoolean("progression.require-tutorial-for-class", true),
                Math.max(1, config.getInt("progression.min-level-for-class", 1)),
                Math.max(1, config.getInt("progression.starting-floor", 1)),
                Math.max(1, config.getInt("base-stats.str", 10)),
                Math.max(1, config.getInt("base-stats.int", 10)),
                Math.max(1, config.getInt("base-stats.vit", 10)),
                Math.max(1, config.getInt("base-stats.agi", 10)),
                Math.max(1, config.getInt("base-stats.dex", 10)),
                Math.max(1, config.getInt("base-stats.wis", 10)),
                Math.max(1, config.getInt("base-stats.def", 10)),
                Math.max(0, config.getInt("base-stats.crit", 5)),
                Math.max(0, config.getInt("base-stats.res", 10)),
                Math.max(1, config.getInt("base-stats.hp", 100)),
                Math.max(0, config.getInt("base-stats.mp", 50)),
                Math.max(0, config.getInt("base-stats.sta", 100)),
                Math.max(0, config.getInt("base-stats.poise", 50))
        );
    }
}

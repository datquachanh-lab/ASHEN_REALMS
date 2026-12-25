package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.combat.CombatClock;
import java.math.BigDecimal;
import java.math.RoundingMode;

public final class BasicAttackRules {
    private BasicAttackRules() {}

    public static int weaponPower(int level) {
        if (level < 1) throw new IllegalArgumentException("level must be positive");
        if (level < 5) return 10;
        if (level < 17) return 13;
        if (level < 31) return 18;
        if (level < 46) return 24;
        return 30;
    }

    public static double cadence(SkillDefinition basic, double agility) {
        requireBasic(basic);
        if (!Double.isFinite(agility) || agility < 0) throw new IllegalArgumentException("invalid agility");
        return Math.max(0.60, basic.cooldownSec() / (1 + 0.45 * agility / (agility + 150)));
    }

    public static CombatClock.Deadline nextAttack(SkillDefinition basic, double agility, long now) {
        return new CombatClock.Deadline(now, Math.round(cadence(basic, agility) * 1e9));
    }

    public static double poise(SkillDefinition basic, int level) {
        requireBasic(basic);
        return basic.poisePerHit(level);
    }

    /** Round only at the display boundary, after the same binary calculation used by the balance model. */
    public static double displayPoise(SkillDefinition basic, int level) {
        return BigDecimal.valueOf(poise(basic, level)).setScale(1, RoundingMode.HALF_EVEN).doubleValue();
    }

    private static void requireBasic(SkillDefinition skill) {
        if (skill.slot() != 1) throw new IllegalArgumentException("Expected a slot 1 weapon profile");
    }
}

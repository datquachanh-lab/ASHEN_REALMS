package com.ashenrealms.rpg.skills;

import java.util.List;
import java.util.Map;

public record SkillDefinition(String id, OwnerType ownerType, String ownerId, int slot, SkillBehaviorId behavior,
                              Resource resource, double baseCost, double cooldownSec, double castTimeSec,
                              double durationSec, double basePower, double multiplier, int hits,
                              String scalingStat, String element, double basePoise, int aoeTargets,
                              double range, double radius, double angleDeg, boolean ultimate, boolean heal,
                              boolean shield, boolean partyScale, boolean microGcd, List<SkillPhase> phases,
                              Map<String, Double> parameters) {
    /** Primary component only. Secondary pulses and DoTs have their own coefficients. */
    public double primaryPowerAtLevel(int level) {
        if (level < 1) throw new IllegalArgumentException("level must be positive");
        if (slot == 1) return BasicAttackRules.weaponPower(level);
        double growth = switch (behavior) {
            case HEALING_LIGHT, SACRED_SHIELD, ARCANE_SHIELD -> 0.030;
            default -> 0.050;
        };
        return basePower * (1 + growth * (level - 1));
    }

    public double poisePerHit(int level) {
        if (level < 1) throw new IllegalArgumentException("level must be positive");
        return basePoise * (1 + 0.030 * (level - 1));
    }

    public enum OwnerType { CLASS, RACE }
    public enum Resource { NONE, MP, STA }

    public SkillDefinition {
        phases = List.copyOf(phases);
        parameters = Map.copyOf(parameters);
    }
}

package com.ashenrealms.rpg.skills;

public record SkillPhase(Kind kind, boolean canDodge, boolean canCrit, boolean appliesPoise, boolean canParry) {
    public enum Kind { MELEE, PROJECTILE, DIRECT_AOE, GROUND_HIT, DOT, UTILITY }
}

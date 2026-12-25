package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.combat.TargetKind;
import com.ashenrealms.rpg.combat.StaggerResult;
import java.util.UUID;

public record HitReport(ImpactId impactId, String skillId, boolean isBasic, UUID sourceId, TargetKind targetKind,
                        String element, boolean blockedOrFiltered, boolean evaded, boolean parried,
                        boolean crit, double appliedHp, double appliedPoise, StaggerResult staggerResult,
                        boolean castInterrupted) {
    public record ImpactId(UUID castId, SkillPhase.Kind phase, int ordinal, UUID targetId) {}
    public UUID castId() { return impactId.castId(); }
    public UUID targetId() { return impactId.targetId(); }
    public SkillPhase.Kind phaseKind() { return impactId.phase(); }
    public boolean landed() { return !blockedOrFiltered && !evaded; }
}

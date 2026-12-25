package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.combat.TargetKind;

public final class MovementSpeedResolver {
    private MovementSpeedResolver() {}
    public static double ratio(String race, boolean shadowStep, boolean aiming, TargetKind kind, double strongestSlow) {
        double racial = switch (race) { case "dwarf" -> .97; case "beastfolk" -> 1.04; default -> 1; };
        double slow = Math.clamp(strongestSlow, 0, kind == TargetKind.BOSS ? .30 : .50);
        return Math.max(.40, racial * (shadowStep ? 1.15 : 1) * (aiming ? .75 : 1) * (1 - slow));
    }
}

package com.ashenrealms.rpg.hud;

public record VanillaHealthView(double targetHealth, double targetAbsorption, boolean shouldApply) {
    static final VanillaHealthView SKIP = new VanillaHealthView(0, 0, false);
}

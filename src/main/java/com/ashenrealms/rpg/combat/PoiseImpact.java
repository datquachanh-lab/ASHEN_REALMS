package com.ashenrealms.rpg.combat;

public record PoiseImpact(double damage) {
    public PoiseImpact {
        if (!Double.isFinite(damage) || damage < 0) throw new IllegalArgumentException("Invalid Poise damage");
    }
}

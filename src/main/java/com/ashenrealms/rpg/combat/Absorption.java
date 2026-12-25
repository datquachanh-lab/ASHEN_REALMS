package com.ashenrealms.rpg.combat;

public record Absorption(double absorbed, double remaining, boolean brokeAnyLayer) {
    public Absorption {
        if (!Double.isFinite(absorbed) || !Double.isFinite(remaining) || absorbed < 0 || remaining < 0) {
            throw new IllegalArgumentException("Invalid absorption amounts");
        }
    }

    public boolean absorbedAll() {
        return absorbed > 0 && remaining == 0;
    }
}

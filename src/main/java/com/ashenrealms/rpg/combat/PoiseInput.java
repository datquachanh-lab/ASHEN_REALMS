package com.ashenrealms.rpg.combat;

import java.util.Objects;

public record PoiseInput(double basePoise, int level, boolean shieldAbsorbedAll,
                         boolean hyperArmor, TargetKind target, boolean casting) {
    public PoiseInput {
        Objects.requireNonNull(target);
        if (!Double.isFinite(basePoise) || basePoise < 0 || level < 1) {
            throw new IllegalArgumentException("Invalid Poise input");
        }
    }
}

package com.ashenrealms.rpg.combat;

import java.util.Objects;

public record CcInput(Kind kind, long baseNanos, boolean isBoss, double slowRatio, double bossPoiseDamage) {
    public enum Kind { HARD_CC, ROOT, KNOCKBACK, SLOW }

    public CcInput {
        Objects.requireNonNull(kind);
        if (baseNanos <= 0 || !Double.isFinite(slowRatio) || slowRatio < 0
                || !Double.isFinite(bossPoiseDamage) || bossPoiseDamage < 0
                || (isBoss && kind != Kind.SLOW && bossPoiseDamage == 0)) {
            throw new IllegalArgumentException("Invalid CC duration, slow or boss conversion");
        }
    }
}

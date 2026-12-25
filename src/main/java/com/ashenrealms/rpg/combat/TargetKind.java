package com.ashenrealms.rpg.combat;

public enum TargetKind {
    PLAYER(1_000_000_000L), MOB(1_500_000_000L), BOSS(2_000_000_000L);

    final long staggerNanos;

    TargetKind(long staggerNanos) {
        this.staggerNanos = staggerNanos;
    }
}

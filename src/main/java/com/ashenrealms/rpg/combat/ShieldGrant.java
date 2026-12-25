package com.ashenrealms.rpg.combat;

import java.util.Objects;

public record ShieldGrant(String sourceId, double amount, long durationNanos) {
    public ShieldGrant {
        if (Objects.requireNonNull(sourceId).isBlank() || !Double.isFinite(amount)
                || amount <= 0 || durationNanos <= 0) {
            throw new IllegalArgumentException("Shield requires a source, positive amount and duration");
        }
    }
}

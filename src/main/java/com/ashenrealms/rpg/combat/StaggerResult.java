package com.ashenrealms.rpg.combat;

public record StaggerResult(boolean started, long durationNanos, double vulnerabilityBonus,
                            boolean castInterrupted, double fizzleCostFraction, long fizzleCooldownNanos) {
    static final StaggerResult NONE = new StaggerResult(false, 0, 0, false, 0, 0);
}

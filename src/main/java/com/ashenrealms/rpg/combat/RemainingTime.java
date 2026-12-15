package com.ashenrealms.rpg.combat;

/** A read-only projection of a deadline at the caller's monotonic sample time. */
public final class RemainingTime {
    private RemainingTime() {}

    public static long nanos(CombatClock.Deadline deadline, long now) {
        return deadline != null && deadline.isActiveAt(now)
                ? deadline.durationNanos() - (now - deadline.startedAt()) : 0;
    }
}

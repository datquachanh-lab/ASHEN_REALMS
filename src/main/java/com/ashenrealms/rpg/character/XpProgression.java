package com.ashenrealms.rpg.character;

/** BASE-07 A and the integer death penalty. All inputs describe one persisted character. */
public final class XpProgression {
    public static final int LEVEL_CAP = 50;

    private XpProgression() {}

    public static long requiredXp(int level) {
        if (level < 1 || level >= LEVEL_CAP) throw new IllegalArgumentException("No next level: " + level);
        return Math.round(100.0 * Math.pow(level, 1.65));
    }

    record Change(XpResult.Status status, int level, long xp, long delta) {}

    static Change gain(int level, long xp, long amount) {
        if (amount < 0) return new Change(XpResult.Status.INVALID_AMOUNT, level, xp, 0);
        if (amount == 0) return new Change(XpResult.Status.NO_CHANGE, level, xp, 0);
        if (xp > Long.MAX_VALUE - amount) return new Change(XpResult.Status.OVERFLOW, level, xp, 0);
        if (level >= LEVEL_CAP) {
            return new Change(xp == 0 ? XpResult.Status.NO_CHANGE : XpResult.Status.COMMITTED, level, 0, -xp);
        }
        long remaining = xp + amount;
        while (level < LEVEL_CAP) {
            long threshold = requiredXp(level);
            if (remaining < threshold) break;
            remaining -= threshold;
            level++;
        }
        long discarded = level == LEVEL_CAP ? remaining : 0;
        return new Change(XpResult.Status.COMMITTED, level, remaining - discarded, amount - discarded);
    }

    static Change penalty(int level, long xp) {
        long loss = xp / 10L;
        return new Change(loss == 0 ? XpResult.Status.NO_CHANGE : XpResult.Status.COMMITTED,
                level, xp - loss, -loss);
    }
}

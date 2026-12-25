package com.ashenrealms.rpg.combat;

import org.junit.jupiter.api.Test;

import java.util.UUID;

import static org.junit.jupiter.api.Assertions.*;

class Wp04CcDrTest {
    private static final long SECOND = 1_000_000_000L;
    private static final CcInput HARD = new CcInput(CcInput.Kind.HARD_CC, 8 * SECOND, false, 0, 0);
    private static final CcInput ROOT = new CcInput(CcInput.Kind.ROOT, 8 * SECOND, false, 0, 0);
    private final CcDrTracker tracker = new CcDrTracker();
    private final SessionKey key = new SessionKey(UUID.randomUUID(), 1);

    @Test
    void hardAndRootShareFourTiersAndRejectedHitsDoNotExtendImmunity() {
        assertEquals(8 * SECOND, tracker.apply(key, HARD, 0).effectiveDuration());
        assertEquals(4 * SECOND, tracker.apply(key, ROOT, SECOND).effectiveDuration());
        assertEquals(2 * SECOND, tracker.apply(key, HARD, 2 * SECOND).effectiveDuration());
        var immune = new CcResult(0, true, 0);
        assertEquals(immune, tracker.apply(key, ROOT, 11 * SECOND));
        assertEquals(immune, tracker.apply(key, HARD, 14 * SECOND - 1));
        assertEquals(new CcResult(8 * SECOND, false, 0), tracker.apply(key, ROOT, 14 * SECOND));
    }

    @Test
    void fixedWindowResetsAtTwelveSecondsAcrossClockWrap() {
        long start = Long.MAX_VALUE - SECOND;
        assertEquals(8 * SECOND, tracker.apply(key, ROOT, start).effectiveDuration());
        assertEquals(4 * SECOND, tracker.apply(key, HARD, start + 12 * SECOND - 1).effectiveDuration());
        assertEquals(8 * SECOND, tracker.apply(key, ROOT, start + 12 * SECOND).effectiveDuration());
    }

    @Test
    void strongestSlowFallsBackAtExpiryAndLeavesHardTiersIntact() {
        var boss = new SessionKey(UUID.randomUUID(), 1);
        tracker.apply(key, HARD, 0);
        tracker.apply(key, new CcInput(CcInput.Kind.SLOW, 12 * SECOND, false, 0.2, 0), 0);
        tracker.apply(key, new CcInput(CcInput.Kind.SLOW, SECOND, false, 0.9, 0), SECOND);
        tracker.apply(boss, new CcInput(CcInput.Kind.SLOW, SECOND, true, 0.9, 0), SECOND);
        assertEquals(0.50, tracker.activeSlowRatio(key, 2 * SECOND - 1));
        assertEquals(0.30, tracker.activeSlowRatio(boss, 2 * SECOND - 1));
        assertEquals(0.20, tracker.activeSlowRatio(key, 2 * SECOND));
        assertEquals(4 * SECOND, tracker.apply(key, ROOT, 2 * SECOND).effectiveDuration());
        assertEquals(0, tracker.activeSlowRatio(key, 12 * SECOND));
    }

    @Test
    void bossConversionAndKnockbackDoNotConsumeHardTiers() {
        tracker.apply(key, HARD, 0);
        for (var kind : new CcInput.Kind[]{CcInput.Kind.HARD_CC, CcInput.Kind.ROOT, CcInput.Kind.KNOCKBACK}) {
            var result = tracker.apply(key, new CcInput(kind, SECOND, true, 0, 17), 1);
            assertEquals(0, result.effectiveDuration());
            assertEquals(17, result.convertedPoiseDamage());
        }
        assertEquals(SECOND, tracker.apply(key,
                new CcInput(CcInput.Kind.KNOCKBACK, SECOND, false, 0, 0), 2).effectiveDuration());
        assertEquals(4 * SECOND, tracker.apply(key, ROOT, 3).effectiveDuration());
        assertThrows(IllegalArgumentException.class, () -> new CcInput(CcInput.Kind.ROOT, SECOND, true, 0, 0));
    }

    @Test
    void staleSessionCannotConsumeTiersOrClearNewSlow() {
        var next = new SessionKey(key.uuid(), 2);
        tracker.apply(key, ROOT, 0);
        assertEquals(8 * SECOND, tracker.apply(next, HARD, 1).effectiveDuration());
        tracker.apply(next, new CcInput(CcInput.Kind.SLOW, SECOND, false, 0.4, 0), 1);
        tracker.clearSession(key);
        assertEquals(0, tracker.activeSlowRatio(key, 2));
        assertEquals(0, tracker.apply(key, ROOT, 2).effectiveDuration());
        assertEquals(0.4, tracker.activeSlowRatio(next, 2));
        assertEquals(4 * SECOND, tracker.apply(next, ROOT, 2).effectiveDuration());
        tracker.clearSession(next);
        assertEquals(0, tracker.activeSlowRatio(next, 3));
    }
}

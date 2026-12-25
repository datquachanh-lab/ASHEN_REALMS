package com.ashenrealms.rpg.combat;

import java.util.concurrent.atomic.AtomicLong;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class Wp04CombatClockTest {
    @Test
    void iframeExpiresAt400MillisecondsAtEitherTickRate() {
        for (int tps : new int[]{10, 20}) {
            var nanos = new AtomicLong(0);
            var clock = new CombatClock(nanos::get);
            var iframe = clock.deadlineAfter(400_000_000);
            long tick = 1_000_000_000L / tps;
            while (nanos.get() + tick < 400_000_000) {
                nanos.addAndGet(tick);
                assertTrue(iframe.isActiveAt(clock.monotonicNanos()));
            }
            nanos.set(399_000_000);
            assertTrue(iframe.isActiveAt(clock.monotonicNanos()));
            nanos.set(400_000_000);
            assertFalse(iframe.isActiveAt(clock.monotonicNanos()));
            nanos.set(401_000_000);
            assertFalse(iframe.isActiveAt(clock.monotonicNanos()));
        }
    }

    @Test
    void deadlinesSurviveWrapAndDelayedObservation() {
        var nanos = new AtomicLong(Long.MAX_VALUE - 2);
        var clock = new CombatClock(nanos::get);
        assertFalse(clock.deadlineAfter(0).isActiveAt(nanos.get()));
        assertThrows(IllegalArgumentException.class, () -> clock.deadlineAfter(-1));
        var deadline = clock.deadlineAfter(5);
        nanos.addAndGet(4);
        assertTrue(deadline.isActiveAt(nanos.get()));
        nanos.incrementAndGet();
        assertFalse(deadline.isActiveAt(nanos.get()));
        nanos.addAndGet(10_000);
        assertFalse(deadline.isActiveAt(nanos.get()));
    }
}

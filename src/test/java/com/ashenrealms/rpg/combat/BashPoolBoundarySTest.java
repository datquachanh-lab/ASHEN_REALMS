package com.ashenrealms.rpg.combat;

import com.ashenrealms.rpg.combat.CombatTarget.NonPlayerTarget;
import org.junit.jupiter.api.Test;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicLong;
import static org.junit.jupiter.api.Assertions.*;

class BashPoolBoundarySTest {
    private final AtomicLong now = new AtomicLong();
    private final CombatClock clock = new CombatClock(now::get);
    private final NonPlayerCombatRegistry registry = new NonPlayerCombatRegistry(clock);
    private final MobCombatSink sink = new MobCombatSink(registry, clock);
    private final UUID id = new UUID(17, 506);
    private final CcInput stun = new CcInput(CcInput.Kind.HARD_CC, 1_200_000_000L, false, 0, 35);
    private NonPlayerTarget spawn(long gen, TargetKind kind, int poise) {
        var m = new NonPlayerTarget(id, "arena", gen, kind);
        registry.spawn(m, 250, poise, 30, 0);
        return m;
    }
    private void check(NonPlayerTarget m, long start, long expected) {
        now.set(start);
        assertEquals(expected, sink.control(m, stun).effectiveDuration());
        if (expected > 0) {
            now.set(start + expected - 1);
            assertTrue(registry.snapshot(m).orElseThrow().stunned());
        }
        now.set(start + expected);
        assertFalse(registry.snapshot(m).orElseThrow().stunned());
    }
    @Test void fourBashTiersAndNoExtensionOfThreeSecondImmunity() {
        var m = spawn(1, TargetKind.MOB, 250);
        check(m, 0, 1_200_000_000L);
        check(m, 2_000_000_000L, 600_000_000L);
        check(m, 4_000_000_000L, 300_000_000L);
        check(m, 6_000_000_000L, 0);
        check(m, 8_999_999_999L, 0);
        check(m, 9_000_000_000L, 1_200_000_000L);
    }
    @Test void twelveSecondResetDoesNotShortenOverlappingStun() {
        var m = spawn(1, TargetKind.MOB, 250);
        assertEquals(1_200_000_000L, sink.control(m, stun).effectiveDuration());
        now.set(100_000_000L);
        assertEquals(600_000_000L, sink.control(m, stun).effectiveDuration());
        now.set(1_199_999_999L);
        assertTrue(registry.snapshot(m).orElseThrow().stunned());
        now.incrementAndGet();
        assertFalse(registry.snapshot(m).orElseThrow().stunned());
        now.set(11_999_999_999L);
        assertEquals(300_000_000L, sink.control(m, stun).effectiveDuration());
        check(m, 12_000_000_000L, 1_200_000_000L);
    }
    @Test void staleSameUuidControlAndDamageCannotTouchReplacement() {
        var old = spawn(1, TargetKind.MOB, 250);
        sink.control(old, stun);
        now.set(50_000_000L);
        registry.despawn(old);
        var current = spawn(2, TargetKind.MOB, 250);
        var fresh = registry.snapshot(current).orElseThrow();
        assertFalse(fresh.stunned());
        assertEquals(0, sink.control(old, stun).effectiveDuration());
        assertEquals(0, sink.apply(old, 100, 35, true).hp());
        registry.despawn(old);
        assertEquals(fresh, registry.snapshot(current).orElseThrow());
        check(current, 100_000_000L, 1_200_000_000L);
    }
    @Test void convertedBreakEndsExactlyAtTwoSeconds() {
        var boss = spawn(1, TargetKind.BOSS, 70);
        assertEquals(35, sink.apply(boss, 10, 35, false).poise());
        assertEquals(35, registry.snapshot(boss).orElseThrow().poise());
        assertEquals(35, sink.control(boss, stun).convertedPoiseDamage());
        var broken = registry.snapshot(boss).orElseThrow();
        assertTrue(broken.staggered());
        assertFalse(broken.stunned());
        now.set(1_999_999_999L);
        assertEquals(11.5, sink.apply(boss, 10, 0, false).hp(), 1e-9);
        now.incrementAndGet();
        assertEquals(10, sink.apply(boss, 10, 0, false).hp());
        assertEquals(70, registry.snapshot(boss).orElseThrow().poise());
    }
}

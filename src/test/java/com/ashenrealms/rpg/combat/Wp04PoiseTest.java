package com.ashenrealms.rpg.combat;

import org.junit.jupiter.api.Test;

import java.util.UUID;

import static org.junit.jupiter.api.Assertions.*;

class Wp04PoiseTest {
    private final SessionKey key = new SessionKey(UUID.randomUUID(), 1);
    private final PoiseManager poise = new PoiseManager();

    static final class Pool {
        final double max;
        double current;

        Pool(double max, double initial) {
            this.max = max;
            this.current = initial;
        }

        AppliedLoss spend(double request) {
            double before = current;
            double spent = Math.min(before, request);
            current -= spent;
            return new AppliedLoss(AppliedLoss.Status.APPLIED, before, spent, current, before > 0 && current == 0);
        }
    }

    @Test
    void coverageAndHyperArmorApplyOnlyOneReduction() {
        var shields = new ShieldManager();
        for (boolean hyper : new boolean[]{false, true}) {
            shields.grant(key, new ShieldGrant("ward", 10, 100), 100, 0);
            var full = shields.absorb(key, 10, 0);
            assertTrue(full.absorbedAll());
            assertTrue(full.brokeAnyLayer());
            var covered = new PoiseInput(40, 1, full.absorbedAll(), hyper, TargetKind.PLAYER, false);
            assertEquals(20, poise.evaluate(key, covered, 0).damage());
            shields.grant(key, new ShieldGrant("ward", 5, 100), 100, 0);
            var partial = shields.absorb(key, 10, 0);
            assertTrue(partial.brokeAnyLayer());
            assertEquals(5, partial.remaining());
            var punctured = new PoiseInput(40, 1, partial.absorbedAll(), hyper, TargetKind.PLAYER, false);
            assertEquals(hyper ? 20 : 40, poise.evaluate(key, punctured, 0).damage());
        }
        assertEquals(64, poise.evaluate(key, new PoiseInput(40, 21, false, false, TargetKind.MOB, false), 0).damage());
    }

    @Test
    void breakDurationVulnerabilityInterruptRefillAndImmunityEdges() {
        for (TargetKind target : TargetKind.values()) {
            long end = switch (target) {
                case PLAYER -> 1_000_000_000L;
                case MOB -> 1_500_000_000L;
                case BOSS -> 2_000_000_000L;
            };
            var input = new PoiseInput(40, 1, true, true, target, true);
            var pool = new Pool(100, 7);
            var loss = pool.spend(poise.evaluate(key, input, 0).damage());
            assertEquals(7, loss.applied());
            assertTrue(loss.crossedZero());
            assertEquals(100, pool.max);
            assertEquals(0, pool.current);
            var result = poise.onPoiseApplied(key, loss, 0);
            assertTrue(result.started());
            assertEquals(end, result.durationNanos());
            assertEquals(target == TargetKind.BOSS ? 0.15 : 0, result.vulnerabilityBonus());
            assertTrue(result.castInterrupted());
            assertEquals(0.5, result.fizzleCostFraction());
            assertEquals(2_000_000_000L, result.fizzleCooldownNanos());
            assertFalse(poise.onPoiseApplied(key, loss, 0).started());
            assertTrue(poise.isStaggered(key, end - 1));
            assertEquals(target == TargetKind.BOSS, poise.isBossBreakVulnerable(key, end - 1));
            assertFalse(poise.pollStaggerEndedRefill(key, end - 1));
            assertFalse(poise.isStaggered(key, end));
            assertFalse(poise.isBossBreakVulnerable(key, end));
            assertTrue(poise.pollStaggerEndedRefill(key, end));
            pool.current = pool.max;
            assertFalse(poise.pollStaggerEndedRefill(key, end));
            long lastImmune = end + 2_500_000_000L - 1;
            assertTrue(poise.isStaggerImmune(key, lastImmune));
            poise.evaluate(key, input, lastImmune);
            assertFalse(poise.onPoiseApplied(key, pool.spend(100), lastImmune).started());
            assertFalse(poise.isStaggerImmune(key, lastImmune + 1));
            pool.current = 8;
            poise.evaluate(key, input, lastImmune + 1);
            assertTrue(poise.onPoiseApplied(key, pool.spend(100), lastImmune + 1).started());
            poise.clearSession(key);
        }
    }

    @Test
    void missingOrNonCrossingLossAndStaleCallbacksCannotStagger() {
        var input = new PoiseInput(10, 1, false, false, TargetKind.PLAYER, false);
        for (var loss : new AppliedLoss[]{new AppliedLoss(AppliedLoss.Status.UNAVAILABLE, 0, 0, 0, false),
                new AppliedLoss(AppliedLoss.Status.APPLIED, 20, 10, 10, false),
                new AppliedLoss(AppliedLoss.Status.APPLIED, 0, 0, 0, false)}) {
            poise.evaluate(key, input, 0);
            assertFalse(poise.onPoiseApplied(key, loss, 0).started());
        }
        var next = new SessionKey(key.uuid(), 2);
        poise.evaluate(key, input, 0);
        poise.evaluate(next, input, 1);
        poise.clearSession(key);
        var crossing = new Pool(20, 5).spend(10);
        assertEquals(0, poise.evaluate(key, input, 2).damage());
        assertFalse(poise.onPoiseApplied(key, crossing, 2).started());
        var result = poise.onPoiseApplied(next, crossing, 2);
        assertTrue(result.started());
        assertFalse(result.castInterrupted());
        assertEquals(0, result.fizzleCostFraction());
        assertEquals(0, result.fizzleCooldownNanos());
        assertFalse(poise.pollStaggerEndedRefill(key, 2_000_000_000L));
        assertTrue(poise.pollStaggerEndedRefill(next, 2_000_000_000L));
    }

    @Test
    void rejectsInvalidLossAndImpact() {
        for (double bad : new double[]{Double.NaN, Double.POSITIVE_INFINITY, -1}) {
            assertThrows(IllegalArgumentException.class, () -> new AppliedLoss(AppliedLoss.Status.APPLIED, bad, 0, bad, false));
            assertThrows(IllegalArgumentException.class, () -> new PoiseInput(bad, 1, false, false, TargetKind.PLAYER, false));
        }
        assertThrows(IllegalArgumentException.class, () -> new AppliedLoss(AppliedLoss.Status.APPLIED, 1, 1, 0, false));
    }
}

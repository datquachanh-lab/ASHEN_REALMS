package com.ashenrealms.rpg.combat;

import com.ashenrealms.rpg.character.SessionRegistry;
import com.ashenrealms.rpg.resources.*;
import com.ashenrealms.rpg.stats.*;
import org.junit.jupiter.api.Test;

import java.util.UUID;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;
import static com.ashenrealms.rpg.combat.CombatHits.Cause.*;
import static com.ashenrealms.rpg.combat.CombatHits.Outcome.*;
import static com.ashenrealms.rpg.resources.ResourceType.*;
import static org.junit.jupiter.api.Assertions.*;

class Wp04CombatBridgeTest {
    final AtomicLong nanos = new AtomicLong();
    final SessionRegistry sessions = new SessionRegistry();
    final ResourceManager resources = new ResourceManager(ResourceMaxChangePolicy.CLAMP_CURRENT);
    final CombatLife life = new CombatLife(sessions, resources, new CombatClock(nanos::get));
    final SessionKey key = open();
    final CombatHits.Policy allowed = new CombatHits.Policy(true, false, false, false, false);
    final AtomicInteger deaths = new AtomicInteger();
    int parries, bonds;
    SessionKey guardian;
    boolean parry;

    SessionKey open() {
        var key = sessions.beginSession(UUID.randomUUID());
        var stats = new StatManager(null, null, null).recalculateUnassigned(key.uuid());
        resources.initializeOrSync(key.uuid(), stats);
        life.enter(key);
        return key;
    }

    final CombatHits hits = new CombatHits(life, resources, new CombatHits.Hooks() {
        public DamageInput.Armor armor(SessionKey k) {
            return new DamageInput.Armor(k.equals(guardian) ? 150 : 0, 0, 0, 0);
        }
        public boolean consumeParry(SessionKey k) { parries++; return parry; }
        public SessionKey bondRecipient(SessionKey k) { bonds++; return guardian; }
        public void lethal(SessionKey k, boolean exempt) { if (life.claim(k) != 0) deaths.incrementAndGet(); }
    });

    CombatHits.Attack hit(double damage, double poise, CcInput cc) {
        return new CombatHits.Attack(DamageType.PHYSICAL, new DamageInput.Power(damage, 0, 1),
                DamageInput.Critical.disabled(), 0, poise, 1, false, false, cc);
    }

    double value(ResourceType t) { return resources.getCurrent(key.uuid(), t); }
    void leave(ResourceType type, double amount) {
        assertTrue(resources.consume(key.uuid(), type, value(type) - amount).isSuccess());
    }

    @Test void saturatedLossHasOneLethalEdgeAndPreservesSkillCosts() throws Exception {
        leave(HP, 3);
        var start = new CountDownLatch(1);
        var workers = Executors.newFixedThreadPool(2);
        try {
            Callable<AppliedLoss> apply = () -> { start.await(); return resources.applyLossUpToCurrent(key.uuid(), HP, 9); };
            var first = workers.submit(apply);
            var second = workers.submit(apply);
            start.countDown();
            var a = first.get(3, TimeUnit.SECONDS);
            var b = second.get(3, TimeUnit.SECONDS);
            assertNotEquals(a.crossedZero(), b.crossedZero());
            assertEquals(new AppliedLoss(AppliedLoss.Status.APPLIED, 3, 3, 0, true), a.crossedZero() ? a : b);
        } finally { workers.shutdownNow(); }
        long version = resources.captureDirtySnapshotVersionForTest(key.uuid());
        assertEquals(0, resources.applyLossUpToCurrent(key.uuid(), HP, 9).applied());
        assertFalse(resources.applyLossUpToCurrent(key.uuid(), POISE, 0).crossedZero());
        assertEquals(version, resources.captureDirtySnapshotVersionForTest(key.uuid()));
        var missing = resources.applyLossUpToCurrent(UUID.randomUUID(), HP, 9);
        assertEquals(AppliedLoss.Status.UNAVAILABLE, missing.status());
        assertFalse(missing.crossedZero());
        double sta = value(STA);
        assertEquals(ResourceOperationResult.INSUFFICIENT_RESOURCE, resources.consume(key.uuid(), STA, sta + 1));
        assertEquals(sta, value(STA));
        assertThrows(IllegalArgumentException.class, () -> resources.applyLossUpToCurrent(key.uuid(), MP, 1));
        for (double n : new double[]{-1, Double.NaN, Double.POSITIVE_INFINITY})
            assertThrows(IllegalArgumentException.class, () -> resources.applyLossUpToCurrent(key.uuid(), HP, n));
    }

    @Test void swapAndDoubleShiftShareCostAndClockBoundaries() {
        for (int i = 0; i < 9; i++) assertEquals(i < 7, CombatLife.swapSlot(i));
        assertFalse(life.pressShift(key));
        nanos.set(300_000_001L);
        assertFalse(life.pressShift(key));
        nanos.addAndGet(300_000_000);
        assertTrue(life.pressShift(key));
        double sta = value(STA);
        assertTrue(life.dodge(key, false, 0));
        assertFalse(life.dodge(key, false, 0));
        assertEquals(sta - 25, value(STA));
        long start = nanos.get();
        nanos.set(start + 399_999_999); assertTrue(life.immuneFrame(key));
        nanos.incrementAndGet(); assertFalse(life.immuneFrame(key)); assertFalse(life.castLocked(key));
        nanos.set(start + 1_199_999_999L); assertFalse(life.dodge(key, false, 0));
        nanos.incrementAndGet(); assertTrue(life.dodge(key, false, 156));
        nanos.addAndGet(1_099_999_999L); assertFalse(life.dodge(key, false, 156));
        nanos.incrementAndGet(); assertTrue(life.dodge(key, false, 156));
    }

    @Test void staminaThresholdAndYawOnlyMotionPreserveFallDistance() {
        class Body implements DodgeMovement.Body {
            CombatLife.Motion motion;
            float fall = 18;
            public double yaw() { return 90; } // yaw remains defined at both vertical pitch limits
            public double vertical() { return -0.3; }
            public boolean grounded() { return false; }
            public float fallDistance() { return fall; }
            public void setVelocity(CombatLife.Motion m) { motion = m; fall = 0; }
            public void setFallDistance(float distance) { fall = distance; }
        }
        for (boolean umbrakin : new boolean[]{true, false}) {
            var body = new Body();
            var k = open();
            double cost = umbrakin ? 22.5 : 25;
            resources.consume(k.uuid(), STA, resources.getCurrent(k.uuid(), STA) - cost + 0.5);
            assertFalse(DodgeMovement.apply(life, k, umbrakin, 0, body));
            assertNull(body.motion);
            assertFalse(life.immuneFrame(k));
            resources.restore(k.uuid(), STA, 0.5);
            life.grounded(k);
            nanos.addAndGet(100_000_000);
            assertTrue(DodgeMovement.apply(life, k, umbrakin, 0, body));
            assertEquals(0, resources.getCurrent(k.uuid(), STA));
            assertEquals(1.1, Math.hypot(body.motion.x(), body.motion.z()), 1e-12);
            assertEquals(-0.15, body.motion.y(), 1e-12);
            assertEquals(18, body.fall);
            nanos.incrementAndGet();
            assertEquals(-0.3, life.motion(k, 90, -0.3, false).y());
            assertEquals(0.15, life.motion(k, -90, 0, true).y());
        }
    }

    @Test void iframeFiltersOnlyEligibleHitsAndPreservesVanillaBoundary() {
        var slow = new CcInput(CcInput.Kind.SLOW, 1_000_000_000L, false, 0.3, 0);
        var attack = hit(2, 2, slow);
        life.dodge(key, false, 0);
        double hp = value(HP), poise = value(POISE);
        for (var cause : new CombatHits.Cause[]{DIRECT, PROJECTILE})
            assertEquals(BLOCKED, hits.hit(key, null, cause, allowed, false, attack, 0));
        assertEquals(UNTOUCHED, hits.hit(key, null, DIRECT, allowed, true, attack, 0));
        assertEquals(UNTOUCHED, hits.hit(key, null, DIRECT, new CombatHits.Policy(false,false,false,false,false), false, attack, 0));
        for (var denied : new CombatHits.Policy[]{new CombatHits.Policy(true,true,false,false,false),
                new CombatHits.Policy(true,false,true,false,false)}) {
            assertEquals(BLOCKED, hits.hit(key, null, VOID, denied, false, attack, 0));
        }
        assertEquals(0, life.cc.activeSlowRatio(key, 0));
        assertEquals(hp, value(HP)); assertEquals(poise, value(POISE)); assertEquals(0, deaths.get());
        for (var cause : new CombatHits.Cause[]{FALL, DROWNING, SUFFOCATION, WIPE, BOND, DOT, VOID}) {
            double before = value(HP);
            assertEquals(APPLIED, hits.hit(key, null, cause, allowed, false, attack, 4));
            assertTrue(value(HP) < before, cause.name());
        }
        assertEquals(1, deaths.get());
    }

    @Test void environmentalDamageUsesMaxHpAndSkipsMissedPeriods() {
        double max = value(HP);
        var attack = hit(99, 0, null);
        hits.hit(key, null, FALL, allowed, false, attack, 5);
        assertEquals(max * 0.94, value(HP), 1e-8);
        hits.hit(key, null, LAVA, allowed, false, attack, 0);
        assertEquals(max * 0.86, value(HP), 1e-8);
        nanos.set(5_500_000_000L);
        hits.hit(key, null, LAVA, allowed, false, attack, 0);
        assertEquals(BLOCKED, hits.hit(key, null, LAVA, allowed, false, attack, 0));
        hits.hit(key, null, DROWNING, allowed, false, attack, 0);
        assertEquals(max * 0.73, value(HP), 1e-8);
    }

    @Test void shieldPoiseAndControlUseRealPoolsAndRefillAtExpiry() {
        var cc = new CcInput(CcInput.Kind.SLOW, 8_000_000_000L, false, 0.8, 0);
        var attack = hit(10, 40, cc);
        double max = value(POISE), hp = value(HP);
        life.shields.grant(key, new ShieldGrant("ward", 15, 8_000_000_000L), hp, 0);
        hits.hit(key, null, DIRECT, allowed, false, attack, 0);
        assertEquals(hp, value(HP)); assertEquals(max - 20, value(POISE));
        assertEquals(0.5, life.cc.activeSlowRatio(key, 0));
        leave(POISE, 5);
        hits.hit(key, null, DIRECT, allowed, false, attack, 0);
        assertEquals(hp - 5, value(HP)); assertEquals(0, value(POISE));
        assertTrue(life.poise.isStaggered(key, 0));
        assertFalse(life.dodge(key, false, 0));
        resources.syncMaxResources(key.uuid(), new StatManager(null, null, null).recalculateUnassigned(key.uuid()));
        assertEquals(0, value(POISE));
        nanos.set(999_999_999L); life.tick(); assertEquals(0, value(POISE));
        nanos.incrementAndGet(); life.tick(); assertEquals(max, value(POISE));
        resources.consume(key.uuid(), POISE, 2); life.tick(); assertEquals(max - 2, value(POISE));
    }

    @Test void bondSplitsBeforeRecipientArmorAndCannotReenter() {
        guardian = open(); parry = true;
        life.dodge(guardian, false, 0);
        double hp = value(HP), other = resources.getCurrent(guardian.uuid(), HP);
        double poise = resources.getCurrent(guardian.uuid(), POISE);
        hits.hit(key, null, DIRECT, allowed, false, hit(160, 10, null), 0);
        assertEquals(hp - 30, value(HP));
        assertEquals(other - 5, resources.getCurrent(guardian.uuid(), HP));
        assertEquals(poise, resources.getCurrent(guardian.uuid(), POISE));
        assertEquals(1, parries); assertEquals(1, bonds);
    }

    @Test void delayedTickAndQuitCallbacksCannotCrossSessions() {
        life.tag(key); life.dodge(key, false, 0);
        life.keepCooldown(key, "long", 17_000_000_000L);
        life.recover(key, () -> {});
        life.tag(key);
        nanos.set(3_000_000_000L); assertFalse(life.grace(key));
        nanos.set(6_000_000_000L); assertFalse(life.tagged(key));
        life.quit(key);
        var next = sessions.beginSession(key.uuid()); life.enter(next);
        life.shields.grant(next, new ShieldGrant("new", 10, 5_000_000_000L), 100, nanos.get());
        life.recover(next, () -> {}); life.tag(next);
        life.shields.grant(next, new ShieldGrant("new", 10, 5_000_000_000L), 100, nanos.get());
        life.quit(key); life.advance(key); life.attack(key); life.settle(key, 1, true);
        assertTrue(life.grace(next)); assertTrue(life.tagged(next)); assertTrue(life.coolingDown(next, "long"));
        assertEquals(10, life.shields.totalShield(next, nanos.get()));
        life.attack(next); assertFalse(life.grace(next));
        nanos.set(17_000_000_000L); life.tick(); assertFalse(life.coolingDown(next, "long"));
        life.close(); assertFalse(life.enter(next)); assertEquals(0, life.shields.activeSessionCount());
    }

    @Test void reconnectResumesOriginalTagWithoutExtendingOrOverwritingAnotherHit() {
        life.tag(key);
        var deadline = life.combatDeadline(key);
        life.quit(key);
        var next = sessions.beginSession(key.uuid());
        assertTrue(life.enter(next));
        nanos.set(1_300_000_000L);
        life.resumeCombatTag(next, deadline);
        assertTrue(life.tagged(next));
        nanos.set(6_000_000_000L);
        assertFalse(life.tagged(next));
        life.resumeCombatTag(next, deadline);
        assertFalse(life.tagged(next));
        life.tag(next);
        var recent = life.combatDeadline(next);
        life.resumeCombatTag(next, deadline);
        assertEquals(recent, life.combatDeadline(next));
    }
}

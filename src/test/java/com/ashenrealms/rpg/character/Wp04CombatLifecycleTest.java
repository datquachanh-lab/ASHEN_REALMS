package com.ashenrealms.rpg.character;

import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.database.DatabaseManager;
import com.ashenrealms.rpg.resources.*;
import com.ashenrealms.rpg.stats.*;
import org.junit.jupiter.api.Test;

import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;
import static org.junit.jupiter.api.Assertions.*;

class Wp04CombatLifecycleTest extends Wp04XpFixture {
    final ResourceManager pools = new ResourceManager(ResourceMaxChangePolicy.CLAMP_CURRENT);
    final AtomicLong now = new AtomicLong();
    final CombatMailbox main = new CombatMailbox();
    final List<String> warnings = new ArrayList<>();
    CombatLife life;
    SessionKey key;
    DeathClaims claims;

    void setup(long xp) {
        seed(3, xp);
        key = new SessionKey(id, epoch);
        pools.initializeOrSync(id, stats.recalculate(cached(), epoch));
        life = new CombatLife(chars.sessions(), pools, new CombatClock(now::get));
        life.enter(key);
        claims = new DeathClaims(chars, life, main::post, warnings::add);
    }

    CombatHits hits(boolean exempt) {
        return new CombatHits(life, pools, new CombatHits.Hooks() {
            public DamageInput.Armor armor(SessionKey target) { return new DamageInput.Armor(0,0,0,0); }
            public void lethal(SessionKey target, boolean fromPolicy) { claims.claim(target, exempt || fromPolicy); }
        });
    }

    CombatHits.Outcome apply(CombatHits hits, CombatHits.Cause cause, CombatHits.Policy policy) {
        var attack = new CombatHits.Attack(DamageType.TRUE, new DamageInput.Power(10_000,0,1),
                DamageInput.Critical.disabled(), 0, 3, 1, false, false, null);
        return hits.hit(key, null, cause, policy, false, attack, 100);
    }

    void barrier() { db.runAsync(conn -> {}).join(); }

    @Test void duplicateLethalPaperDeathAndAliveRejoinChargeExactlyOnce() throws Exception {
        setup(15);
        var hold = new CountDownLatch(1);
        var started = new CountDownLatch(1);
        db.runAsync(conn -> {
            started.countDown();
            try {
                if (!hold.await(5, TimeUnit.SECONDS)) throw new AssertionError("worker timed out");
            } catch (InterruptedException ex) { throw new AssertionError(ex); }
        });
        try {
            assertTrue(started.await(3, TimeUnit.SECONDS));
            var pipeline = hits(false);
            var policy = new CombatHits.Policy(true,false,false,false,false);
            assertEquals(CombatHits.Outcome.APPLIED, apply(pipeline, CombatHits.Cause.DIRECT, policy));
            assertEquals(CombatHits.Outcome.BLOCKED, apply(pipeline, CombatHits.Cause.DIRECT, policy));
            assertFalse(claims.claim(key, false)); // companion Paper death
            life.quit(key);
            var unload = chars.unloadPlayer(id, epoch);
            var join = chars.loadPlayer(id, "Hero");
            hold.countDown(); unload.join(); join.join();
            var fresh = new SessionKey(id, chars.sessions().currentEpoch(id));
            life.enter(fresh);
            assertEquals(0, pools.getCurrent(id, ResourceType.HP));
            assertTrue(life.recover(fresh, () -> {})); // alive-join has no XP submission
            barrier(); main.drain();
            assertTrue(life.alive(fresh)); assertTrue(life.grace(fresh));
            assertFields(reopened(), 3, 14);
            assertTrue(warnings.isEmpty());
        } finally { hold.countDown(); }
    }

    @Test void causeMatrixChargesPveEnvironmentAndWipeButExemptsDuelArenaAndSafe() throws Exception {
        setup(1000);
        long xp = 1000;
        var normal = new CombatHits.Policy(true,false,false,false,false);
        for (var cause : List.of(CombatHits.Cause.DIRECT, CombatHits.Cause.FALL, CombatHits.Cause.LAVA,
                CombatHits.Cause.DROWNING, CombatHits.Cause.SUFFOCATION, CombatHits.Cause.VOID, CombatHits.Cause.WIPE)) {
            pools.applyLossUpToCurrent(id, ResourceType.HP, pools.getCurrent(id, ResourceType.HP) - 1);
            apply(hits(false), cause, normal);
            barrier(); main.drain(); xp -= xp / 10L;
            assertFields(reopened(), 3, xp);
            assertTrue(life.recover(key, () -> {})); life.attack(key);
        }
        for (int i = 0; i < 2; i++) { // duel and arena both resolve to exempt PvP
            apply(hits(false), CombatHits.Cause.DIRECT, new CombatHits.Policy(true,false,true,false,true));
            assertFalse(life.alive(key));
            assertTrue(life.recover(key, () -> {})); life.attack(key);
        }
        var blocked = new CombatHits.Policy(true,true,false,false,true);
        assertEquals(CombatHits.Outcome.BLOCKED, apply(hits(false), CombatHits.Cause.DIRECT, blocked));
        barrier(); main.drain(); assertFields(reopened(), 3, xp);
    }

    @Test void zeroXpAndSqliteFailureDoNotReportASecondSuccessfulPenalty() throws Exception {
        setup(0);
        assertTrue(claims.claim(key, false));
        barrier(); main.drain();
        assertTrue(warnings.isEmpty()); assertFields(reopened(), 3, 0);
        life.recover(key, () -> {});
        sql("UPDATE players SET xp=15");
        sql("CREATE TRIGGER fail_penalty BEFORE UPDATE ON players BEGIN SELECT RAISE(ABORT,'failed penalty'); END");
        assertTrue(claims.claim(key, false));
        barrier(); main.drain();
        assertFalse(claims.claim(key, false));
        assertEquals(1, warnings.size());
        assertTrue(warnings.getFirst().contains("PERSISTENCE_FAILED"));
        assertFields(reopened(), 3, 15);
    }

    @Test void ambiguousWriteDuringDisableLogsAndDoesNotRetryOrPublish() throws Exception {
        setup(15);
        sql("CREATE TRIGGER uncertain BEFORE UPDATE ON players BEGIN SELECT missing_wp04_function(); END");
        var held = new CountDownLatch(1);
        db.runAsync(conn -> {
            try {
                if (!held.await(5, TimeUnit.SECONDS)) throw new AssertionError("worker timed out");
            } catch (InterruptedException ex) { throw new AssertionError(ex); }
        });
        try {
            assertTrue(claims.claim(key, false));
            life.close(); main.close();
        } finally { held.countDown(); }
        barrier(); main.drain();
        assertEquals(1, warnings.size());
        assertTrue(warnings.getFirst().contains("RECONCILIATION_REQUIRED"));
        assertFalse(claims.claim(key, false));
        assertFields(reopened(), 3, 15);
    }

    @Test void restorePurgesEffectsRefillsAllFourPoolsAndResolvesFloorFallbacks() {
        setup(15);
        var floors = new HashMap<Integer,String>(); floors.put(13, "floor 13");
        var nexus = new AtomicReference<>("nexus");
        var resolver = new SanctuaryResolver<>(floors::get, nexus::get, () -> "server spawn", warnings::add);
        assertEquals("floor 13", resolver.resolve(cached().getCurrentFloor()));
        floors.clear(); assertEquals("nexus", resolver.resolve(13)); assertTrue(warnings.isEmpty());
        nexus.set(null); assertEquals("server spawn", resolver.resolve(13)); assertEquals(1, warnings.size());

        life.grantShield(key, new ShieldGrant("ward", 20, 9_000_000_000L));
        life.applyControl(key, new CcInput(CcInput.Kind.SLOW, 9_000_000_000L, false, .4, 0));
        var heavy = new CombatHits.Attack(DamageType.TRUE, new DamageInput.Power(1,0,1),
                DamageInput.Critical.disabled(), 0, 1000, 1, false, false, null);
        hits(false).hit(key, null, CombatHits.Cause.DIRECT, new CombatHits.Policy(true,false,false,false,false), false, heavy, 0);
        assertTrue(life.staggered(key));
        life.tag(key);
        for (var type : ResourceType.values()) pools.consume(id, type, pools.getCurrent(id, type));
        life.keepCooldown(key, "skill", 20_000_000_000L);
        AtomicInteger durability = new AtomicInteger();
        assertTrue(life.recover(key, durability::incrementAndGet));
        assertFalse(life.recover(key, durability::incrementAndGet));
        for (var type : ResourceType.values()) assertEquals(pools.getMax(id, type), pools.getCurrent(id, type));
        assertEquals(1, durability.get()); assertFalse(life.tagged(key));
        assertEquals(0, life.shieldTotal(key)); assertEquals(0, life.slowRatio(key));
        assertFalse(life.staggered(key)); assertTrue(life.coolingDown(key, "skill"));
        assertTrue(life.grace(key)); life.attack(key); assertFalse(life.grace(key));
    }

    @Test void realStatObserverQueuesWorkerAndValidatesEnabledEpochAndOnlineOnMain() {
        setup(15);
        var owner = Thread.currentThread();
        var enabled = new AtomicBoolean(true);
        var online = new AtomicBoolean(true);
        var checked = new AtomicInteger();
        var worker = new AtomicReference<String>();
        var observer = new CombatStatListener(chars.sessions(), stats, pools, main, () -> {
            assertSame(owner, Thread.currentThread()); return enabled.get();
        }, uuid -> {
            assertSame(owner, Thread.currentThread()); checked.incrementAndGet(); return online.get();
        });
        stats.registerListener((uuid, before, after) -> worker.set(Thread.currentThread().getName()));
        stats.registerListener(observer);
        double max = pools.getMax(id, ResourceType.HP);
        chars.addXpAsync(id, XpProgression.requiredXp(3), epoch).join();
        assertEquals(DatabaseManager.WORKER_THREAD_NAME, worker.get());
        assertEquals(0, checked.get()); online.set(false); main.drain();
        assertEquals(1, checked.get()); assertEquals(max, pools.getMax(id, ResourceType.HP));
        online.set(true);
        chars.addXpAsync(id, XpProgression.requiredXp(4), epoch).join();
        enabled.set(false); main.drain(); assertEquals(1, checked.get());
        enabled.set(true); chars.addXpAsync(id, XpProgression.requiredXp(5), epoch).join();
        chars.unloadPlayer(id, epoch).join(); chars.loadPlayer(id, "Hero").join();
        main.drain(); assertEquals(1, checked.get()); assertEquals(max, pools.getMax(id, ResourceType.HP));
        var newEpoch = chars.sessions().currentEpoch(id);
        var fresh = stats.recalculate(cached(), newEpoch);
        main.drain(); assertEquals(fresh.getMaxResource(ResourceType.HP), pools.getMax(id, ResourceType.HP));
        stats.recalculate(cached(), newEpoch); life.close(); main.close(); main.drain();
        assertEquals(2, checked.get());
    }
}

package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.combat.CombatTarget.PlayerTarget;
import com.ashenrealms.rpg.combat.StaggerResult;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.stats.StatManager;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

import static com.ashenrealms.rpg.resources.ResourceType.STA;
import static org.junit.jupiter.api.Assertions.*;

class ReplacedResourceLifeTest extends BridgeFixture {
    private void replacePool(Life old) {
        var previous = resources.getResources(old.id()).orElseThrow();
        resources.unloadAndSaveAsync(old.id()).join();
        assertTrue(resources.getResources(old.id()).isEmpty());
        var created = resources.initializeOrSync(old.id(),
                new StatManager(null, null, null).recalculateUnassigned(old.id()));
        assertNotSame(previous, created);
        assertTrue(resources.consume(old.id(), STA, 37).isSuccess());
    }

    private Life reconnect(Life old, boolean poolFirst) {
        if (poolFirst) replacePool(old);
        double beforeQuit = pool(old, STA);
        life.quit(old.session());
        if (poolFirst) assertEquals(beforeQuit, pool(old, STA), 1e-9);
        assertTrue(sessions.endSession(old.id(), old.session().sessionEpoch()));
        if (!poolFirst) replacePool(old);
        var next = new Life(sessions.beginSession(old.id()), 2, realm);
        assertNotEquals(old.session(), next.session());
        assertTrue(life.enter(next.session()));
        lives.put(next.id(), next);
        identities.put(next.id(), new PlayerTarget(next.session(), realm.toString()));
        return next;
    }

    @ParameterizedTest
    @ValueSource(booleans = {false, true})
    void expiredCallbacksCannotMutateReplacementDuringANewWindup(boolean poolFirst) {
        aim(target(victim.id()));
        var stale = start(owner, "heavy_strike");
        step(.549);
        assertEquals(CastArbiter.State.WINDUP, stale.state());
        var next = reconnect(owner, poolFirst);
        assertEquals(CastArbiter.State.INVALIDATED, stale.state());
        double before = pool(next, STA);
        var fresh = start(next, "shield_bash");
        assertEquals(before - 18, pool(next, STA), 1e-9);
        step(.002);
        var arbiter = bridge.casts();
        arbiter.commit(stale);
        arbiter.stagger(stale, new StaggerResult(true, 500_000_000L, 0, true, .5, 2_000_000_000L));
        arbiter.dodge(stale, true);
        bridge.clearSession(owner);
        life.quit(owner.session());
        assertSame(fresh, arbiter.windup(next.session()));
        assertTrue(reports.isEmpty());
        assertTrue(grants.isEmpty());
        assertTrue(applied.isEmpty());
        assertEquals(before - 18, pool(next, STA), 1e-9);
        step(.16);
        arbiter.commit(stale);
        assertEquals(CastArbiter.State.COMMITTED, fresh.state());
        assertEquals(1, reports.size());
        assertTrue(bridge.stunned(victim.id()));
        assertEquals(0, arbiter.remaining(next.id(), "heavy_strike"));
        assertEquals(before - 18, pool(next, STA), 1e-9);
    }

    // advance() has copied both tokens. Retire the second caster synchronously inside
    // the first hit, before the loop reaches the old token. Never invoke commit ourselves.
    @ParameterizedTest
    @ValueSource(booleans = {false, true})
    void secondCastInSameTickCannotCrossReconnectDuringFirstHit(boolean poolFirst) {
        Life peer = player();
        aim(target(victim.id()));
        var a = start(owner, "heavy_strike");
        var b = start(peer, "heavy_strike");
        long windup = Math.round(a.cast().skill().castTimeSec() * 1e9);
        assertTrue(windup > 1);
        now = windup - 1;
        bridge.advance();
        assertTrue(reports.isEmpty());

        class SwitchOnFirstHit {
            CastArbiter.Token first, retired, fresh;
            Life next;
            double balance;
            void hit(HitReport report) {
                if (fresh != null) return;
                assertTrue(report.landed());
                first = report.castId().equals(a.cast().id()) ? a : b;
                retired = first == a ? b : a;
                assertEquals(first.cast().id(), report.castId());
                assertEquals(CastArbiter.State.WINDUP, retired.state());
                next = reconnect(retired.cast().life(), poolFirst);
                assertEquals(CastArbiter.State.INVALIDATED, retired.state());
                balance = pool(next, STA);
                fresh = start(next, "heavy_strike");
            }
        }
        var swap = new SwitchOnFirstHit();
        Runnable detach = hits.observe(swap::hit);
        try {
            now++;
            bridge.advance();
        } finally {
            detach.run();
        }
        assertNotNull(swap.fresh);
        assertEquals(CastArbiter.State.COMMITTED, swap.first.state());
        assertEquals(1, reports.size());
        assertTrue(bridge.casts().remaining(swap.first.cast().life().id(), "heavy_strike") > 0);
        assertEquals(0, bridge.casts().remaining(swap.next.id(), "heavy_strike"));
        assertNull(bridge.casts().windup(swap.retired.cast().life().session()));
        assertSame(swap.fresh, bridge.casts().windup(swap.next.session()));
        assertEquals(swap.balance - swap.fresh.quote(), pool(swap.next, STA), 1e-9);
        now += windup - 1;
        bridge.advance();
        assertEquals(1, reports.size());
        assertEquals(CastArbiter.State.WINDUP, swap.fresh.state());
        now++;
        bridge.advance();
        bridge.advance();
        assertEquals(CastArbiter.State.COMMITTED, swap.fresh.state());
        assertEquals(CastArbiter.State.INVALIDATED, swap.retired.state());
        assertEquals(2, reports.size());
        assertEquals(swap.fresh.cast().id(), reports.get(1).castId());
        assertTrue(reports.get(1).landed());
        assertTrue(bridge.casts().remaining(swap.next.id(), "heavy_strike") > 0);
        assertEquals(swap.balance - swap.fresh.quote(), pool(swap.next, STA), 1e-9);
    }

    @ParameterizedTest
    @ValueSource(longs = {1, 600_000_000L, 1_199_999_999L})
    void casterReturnsBeforeRecipientDeadline(long elapsed) {
        aim(target(victim.id()));
        cast(owner, "shield_bash");
        long deadline = now + 1_200_000_000L;
        life.quit(owner.session());
        now += elapsed;
        var next = reconnect(owner, false);
        bridge.clearSession(owner);
        bridge.advance();
        assertTrue(bridge.current(next));
        assertFalse(bridge.stunned(next.id()));
        assertTrue(bridge.stunned(victim.id()));
        assertEquals(deadline - now, life.peekStatus(victim.session(), now).stunRemainingNanos());
        now = deadline;
        bridge.advance();
        assertFalse(bridge.stunned(victim.id()));
        assertEquals(0, life.peekStatus(victim.session(), now).stunRemainingNanos());
        assertEquals(1, reports.size());
    }
}

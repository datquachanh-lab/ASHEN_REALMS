package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.combat.CombatTarget.PlayerTarget;
import com.ashenrealms.rpg.combat.StaggerResult;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

import static com.ashenrealms.rpg.resources.ResourceType.STA;
import static org.junit.jupiter.api.Assertions.*;

class WindupEpochReplayTest extends BridgeFixture {
    private void replay(CastArbiter.Token stale) {
        var casts = bridge.casts();
        casts.stagger(stale, new StaggerResult(true, 1_000_000_000L, 0, true, .5, 2_000_000_000L));
        casts.dodge(stale, true);
        casts.commit(stale);
        assertEquals(CastArbiter.State.INVALIDATED, stale.state());
    }

    @ParameterizedTest
    @ValueSource(longs = {1, 275_000_000, 549_999_999})
    void identicalSkillInNewSessionSurvivesOldDeadline(long offset) {
        aim(target(victim.id()));
        var baseline = pool(owner, STA);
        var stale = start(owner, "heavy_strike");
        now += offset;
        life.quit(owner.session());
        assertTrue(sessions.endSession(owner.id(), owner.session().sessionEpoch()));
        var next = new Life(sessions.beginSession(owner.id()), 2, realm);
        assertNotEquals(owner.session(), next.session());
        assertTrue(life.enter(next.session()));
        lives.put(next.id(), next);
        identities.put(next.id(), new PlayerTarget(next.session(), realm.toString()));
        assertEquals(baseline, pool(next, STA), 1e-8);
        var fresh = start(next, "heavy_strike");
        assertNotEquals(stale.cast().id(), fresh.cast().id());
        assertEquals(26, fresh.quote());
        now += 550_000_000L - offset;
        replay(stale);
        bridge.advance();
        assertSame(fresh, bridge.casts().windup(next.session()));
        assertEquals(baseline - 26, pool(next, STA), 1e-8);
        assertTrue(reports.isEmpty());
        assertEquals(0, bridge.casts().remaining(next.id(), "heavy_strike"));
        now += offset;
        bridge.advance();
        assertEquals(CastArbiter.State.COMMITTED, fresh.state());
        long cooldown = bridge.casts().remaining(next.id(), "heavy_strike");
        assertTrue(cooldown > 0);
        replay(stale);
        bridge.advance();
        assertEquals(cooldown, bridge.casts().remaining(next.id(), "heavy_strike"));
        assertEquals(1, reports.size());
        assertEquals(baseline - 26, pool(next, STA), 1e-8);
    }
}

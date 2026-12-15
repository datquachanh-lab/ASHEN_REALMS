package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.skills.SkillPorts.Life;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import static org.junit.jupiter.api.Assertions.*;
import static com.ashenrealms.rpg.resources.ResourceType.STA;

class OldCastReconnectTest extends BridgeFixture {
    @ParameterizedTest @ValueSource(doubles={0,.275,.549})
    void lateCommitCannotSettleNewLife(double quitAt) {
        aim(target(victim.id()));
        double before=pool(owner,STA);
        var old=start(owner,"heavy_strike");
        step(quitAt);
        life.quit(owner.session());
        assertTrue(sessions.endSession(owner.id(),owner.session().sessionEpoch()));
        assertEquals(CastArbiter.State.INVALIDATED,old.state());
        var next=new Life(sessions.beginSession(owner.id()),2,realm);
        assertNotEquals(owner.session(),next.session());
        assertTrue(life.enter(next.session()));
        lives.put(next.id(),next);
        assertEquals(before,pool(next,STA),1e-8);
        var fresh=start(next,"shield_bash");
        bridge.casts().commit(old);
        assertSame(fresh,bridge.casts().windup(next.session()));
        step(.15);
        step(.55);
        bridge.casts().commit(old);
        assertEquals(CastArbiter.State.COMMITTED,fresh.state());
        assertEquals(1,reports.size());
        assertEquals(before-18,pool(next,STA),1e-8);
        assertEquals(0,bridge.casts().remaining(next.id(),"heavy_strike"));
    }
}

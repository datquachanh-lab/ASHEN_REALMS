package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.resources.PassiveRecovery.Event;
import com.ashenrealms.rpg.resources.ResourceType;
import java.util.ArrayList;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class RecoveryBridgeTest {
    @Test void reserveRefundAndActualChargeAreDistinct() {
        var f=new BridgeFixture();
        var events=new ArrayList<Event>();
        f.bridge.observeRecovery((life,event)->events.add(event));
        for (var pool:new SkillDefinition.Resource[]{SkillDefinition.Resource.MP, SkillDefinition.Resource.STA}) {
            var key=UUID.randomUUID();
            var type=ResourceType.valueOf(pool.name());
            assertTrue(f.bridge.reserve(f.owner,key,pool,5));
            assertTrue(f.bridge.reserved(f.owner,type));
            assertFalse(f.bridge.reserved(f.victim,type));
            f.bridge.settle(key,0);
            assertFalse(f.bridge.reserved(f.owner,type));
            assertTrue(events.isEmpty());
            assertTrue(f.bridge.reserve(f.owner,key,pool,5));
            f.bridge.settle(key,2);
            assertEquals(1,events.size());
            assertEquals(type==ResourceType.MP?Event.SPENT_MP:Event.SPENT_STA,events.remove(0));
        }
    }

    @Test void staleSettlementCannotDelayAnotherSession() {
        var f=new BridgeFixture();
        var key=UUID.randomUUID();
        f.bridge.observeRecovery((life,event)->fail("stale charge"));
        assertTrue(f.bridge.reserve(f.owner,key,SkillDefinition.Resource.MP,5));
        f.lives.remove(f.owner.id());
        f.bridge.settle(key,5);
    }

    @Test void committedCastIsRecordedOnce() {
        var f=new BridgeFixture();
        var events=new ArrayList<Event>();
        f.bridge.observeRecovery((life,event)->events.add(event));
        var cast=f.cast(f.owner,"iron_wall");
        f.bridge.committed(cast);
        assertEquals(1,events.stream().filter(e->e==Event.COMBAT_CAST).count());
        assertEquals(1,events.stream().filter(e->e==Event.SPENT_MP).count());
    }

    @Test void confirmedCastTagsOnlyCasterAndDuplicateCannotExtend() {
        var f=new BridgeFixture();
        f.bridge.observeRecovery((life,event)->{});
        var cast=f.cast(f.owner,"iron_wall");
        assertTrue(f.life.tagged(f.owner.session()));
        assertFalse(f.life.tagged(f.victim.session()));
        f.step(5.999);
        assertTrue(f.life.tagged(f.owner.session()));
        f.bridge.committed(cast);
        f.step(.001);
        assertFalse(f.life.tagged(f.owner.session()));
    }

    @Test void windupStartsTagOnlyAtCommit() {
        var f=new BridgeFixture();
        f.bridge.observeRecovery((life,event)->{});
        var token=f.start(f.owner,"heavy_strike");
        assertFalse(f.life.tagged(f.owner.session()));
        f.step(token.cast().skill().castTimeSec());
        assertEquals(CastArbiter.State.COMMITTED,token.state());
        assertTrue(f.life.tagged(f.owner.session()));
    }

    @Test void retiringDuringWindupDoesNotTag() {
        var f=new BridgeFixture();
        f.bridge.observeRecovery((life,event)->{});
        var token=f.start(f.owner,"heavy_strike");
        f.bridge.clearSession(f.owner);
        f.step(1);
        assertNotEquals(CastArbiter.State.COMMITTED,token.state());
        assertFalse(f.life.tagged(f.owner.session()));
    }

    @Test void missedBasicDoesNotStartCastTag() {
        var f=new BridgeFixture();
        f.bridge.observeRecovery((life,event)->{});
        f.cast(f.owner,"basic_vanguard");
        assertFalse(f.life.tagged(f.owner.session()));
    }

    @Test void disabledRecoveryPreservesOriginalCastBehavior() {
        var f=new BridgeFixture();
        f.cast(f.owner,"iron_wall");
        assertFalse(f.life.tagged(f.owner.session()));
    }
}

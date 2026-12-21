package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import org.junit.jupiter.api.Test;
import java.util.UUID;
import static org.junit.jupiter.api.Assertions.*;

class TrainingGateTest {
    @Test void departureInvalidatesBothStagesForEveryRoute(){
        for(var route:TowerPortal.Route.values()){
            var a=route.origin;
            var proof=gate.begin(life,1,0,a);
            assertFalse(gate.finishLoad(proof,0));
            gate.moved(life,a.world(),a.x()+2,a.y(),a.z());
            assertFalse(gate.beginLoad(proof,1,true));
            var load=gate.begin(life,1,1,a);
            gate.moved(life,a.world(),a.x()-1,a.y(),a.z()+1);
            assertTrue(gate.beginLoad(load,2,true));
            assertFalse(gate.beginLoad(load,3,true));
            gate.moved(life,a.world(),a.x(),a.y()+1,a.z());
            var retry=gate.begin(life,1,1,a);
            assertTrue(gate.beginLoad(retry,3,true));
            assertFalse(gate.finishLoad(load,4));
            assertTrue(gate.finishLoad(retry,4));
            assertFalse(gate.finishLoad(retry,5));
        }
    }
    @Test void deniedAndLateProofCannotLoad(){
        var a=TowerPortal.entrance(7);
        var denied=gate.begin(life,1,0,a);
        assertFalse(gate.beginLoad(denied,1,false));
        assertFalse(gate.beginLoad(denied,2,true));
        assertFalse(gate.finishLoad(denied,3));
        var stale=gate.begin(life,1,3,a);
        assertFalse(gate.beginLoad(stale,5_000_000_003L,true));
        var fresh=gate.begin(life,1,5_000_000_004L,a);
        assertTrue(gate.beginLoad(fresh,5_000_000_005L,true));
        assertFalse(gate.finishLoad(fresh,10_000_000_004L));
    }
    @Test void changingWorldOrLifeRevokesLoadedDestination(){
        var a=TowerPortal.entrance(2);
        var request=gate.begin(life,1,0,a);
        assertTrue(gate.beginLoad(request,1,true));
        gate.moved(life,TowerPortal.FINALE,a.x(),a.y(),a.z());
        assertFalse(gate.finishLoad(request,2));
        request=gate.begin(life,1,3,a);
        assertTrue(gate.beginLoad(request,4,true));
        gate.retire(life);
        assertFalse(gate.finishLoad(request,5));
    }
    private final TrainingGate gate = new TrainingGate();
    private final Life life = new Life(new SessionKey(UUID.randomUUID(), 1), 1, UUID.randomUUID());

    @Test void singleRequestNoDuplicateOrStaleCompletion() {
        assertNull(gate.begin(life, 0, 0));
        var a = gate.begin(life, 1, 0);
        assertNull(gate.begin(life, 1, 1));
        var b = gate.begin(life, 1, 5_000_000_000L);
        assertNotNull(b);
        assertFalse(gate.finish(a, 5_000_000_001L));
        assertTrue(gate.finish(b, 5_000_000_002L));
        assertFalse(gate.finish(b, 5_000_000_003L));
    }

    @Test void timeoutAndRetirementRevokeTicketsEvenWithSameTimestamp() {
        assertFalse(gate.finish(gate.begin(life, 1, 0), 5_000_000_000L));
        var old = gate.begin(life, 1, 6_000_000_000L);
        gate.retire(life);
        var next = gate.begin(life, 1, 6_000_000_000L);
        assertFalse(gate.finish(old, 6_000_000_001L));
        assertTrue(gate.finish(next, 6_000_000_001L));
    }

    @Test void oldLifeCannotRetireNewSession() {
        var next = new Life(new SessionKey(life.id(), 2), 2, life.world());
        var a = gate.begin(life, 1, 10);
        var b = gate.begin(next, 2, 10);
        gate.retire(life);
        assertFalse(gate.finish(a, 11));
        assertTrue(gate.finish(b, 11));
    }
}

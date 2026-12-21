package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.world.TowerPortal;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class PracticePadTest {
    private final UUID world=UUID.randomUUID();
    private final Life life=new Life(new SessionKey(UUID.randomUUID(),1),1,world);
    private final TrainingGate gate=new TrainingGate();

    @Test void precisePracticeDestinationAndNegativeChunk(){
        var pad=new PracticePad(world,-17,66,-1);
        assertTrue(pad.matches(new PracticePad(world,-17,66,-1),world,-2,-1));
        assertFalse(pad.matches(pad,world,-1,-1));
        assertFalse(pad.matches(pad,world,-2,0));
        assertFalse(pad.matches(pad,UUID.randomUUID(),-2,-1));
        assertFalse(pad.matches(new PracticePad(world,-17,67,-1),world,-2,-1));
        assertFalse(pad.matches(null,world,-2,-1));
        assertNull(pad.landing(pad,null));
    }

    @Test void commandAndArchWaitForChunkOnce(){
        for(boolean arch:new boolean[]{false,true}){
            var r=gate.begin(life,1,0,arch?TowerPortal.entrance(1):null);
            if(!arch)assertFalse(gate.beginLoad(r,1,true));
            assertFalse(gate.finishLoad(r,2));
            assertTrue(gate.beginPracticeLoad(r,3,true));
            assertFalse(gate.beginPracticeLoad(r,4,true));
            assertTrue(gate.finishLoad(r,5));
            assertFalse(gate.finishLoad(r,6));
        }
    }

    @Test void practiceCannotConsumeOtherFloorOrUnapprovedQuery(){
        var other=gate.begin(life,1,0,TowerPortal.entrance(2));
        assertFalse(gate.beginPracticeLoad(other,1,true));
        assertTrue(gate.beginLoad(other,2,true));
        assertTrue(gate.finishLoad(other,3));
        var rejected=gate.begin(life,1,4);
        assertFalse(gate.beginPracticeLoad(rejected,5,false));
        assertFalse(gate.owns(rejected));
    }

    @Test void leavingDuringLoadAndLateCompletionCannotStealAnotherTicket(){
        var first=gate.begin(life,1,0,TowerPortal.entrance(1));
        assertTrue(gate.beginPracticeLoad(first,1,true));
        gate.moved(life,TowerPortal.HUB,-34,100,50);
        var retry=gate.begin(life,1,2,TowerPortal.entrance(1));
        assertTrue(gate.beginPracticeLoad(retry,3,true));
        assertFalse(gate.finishLoad(first,4));
        assertSame(retry,gate.expire(life,5_000_000_002L));
        assertFalse(gate.finishLoad(retry,5_000_000_003L));
    }
}

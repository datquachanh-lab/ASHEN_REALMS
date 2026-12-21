package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.listeners.PartyManager.*;
import java.util.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class PartyReadinessTest {
    private final PartyReadiness ready=new PartyReadiness();
    private final Seat seat=ValtheraPartyTest.seat();
    private final Life life=new Life(seat.session(),1,UUID.randomUUID());
    private final Roster group=new Roster(1,List.of(seat));
    @Test void endlessStageNeedsSameVisitAndCannotBecomeANormalKey(){
        var r=ready.begin(seat,life,group,10,true);
        assertFalse(ready.finish(r,seat,life,group,11,true));
        assertFalse(ready.finishStage(r,seat,life,new Roster(2,List.of(seat)),11,1L));
        assertFalse(ready.finishStage(r,seat,new Life(seat.session(),2,life.world()),group,11,1L));
        assertFalse(ready.finishStage(r,new Seat(seat.session(),2),life,group,11,1L));
        assertTrue(ready.finishStage(r,seat,life,group,11,8L));
        assertFalse(ready.finishStage(r,seat,life,group,12,1L));
        assertFalse(ready.reported(seat,life,group,12));
        assertEquals(8L,ready.stage(seat,life,group,1210));
        assertNull(ready.stage(seat,life,group,1211));
    }
    @Test void switchChannelsDoesNotReuseResultOrBypassCooldown(){
        var r=ready.begin(seat,life,group,10,true);
        assertTrue(ready.finishStage(r,seat,life,group,11,1L));
        assertNull(ready.begin(seat,life,group,109));
        var normal=ready.begin(seat,life,group,110);
        assertNull(ready.stage(seat,life,group,110));
        assertFalse(ready.finishStage(normal,seat,life,group,111,1L));
        assertTrue(ready.finish(normal,seat,life,group,111,true));
        var next=ready.begin(seat,life,group,210,true);
        assertFalse(ready.reported(seat,life,group,211));
        assertTrue(ready.finishStage(next,seat,life,group,211,null));
        assertNull(ready.stage(seat,life,group,212));
        var late=ready.begin(seat,life,group,310,true);
        assertFalse(ready.finishStage(late,seat,life,group,410,1L));
    }
    @Test void signingRemovesStageAndInvalidatesOutstandingCallback(){
        var r=ready.begin(seat,life,group,10,true);
        assertTrue(ready.finishStage(r,seat,life,group,11,8L));
        ready.quit(seat.session());
        assertNull(ready.stage(seat,life,group,12));
        var next=ready.begin(seat,life,group,20,true);
        ready.quit(seat.session());
        assertFalse(ready.finishStage(next,seat,life,group,21,8L));
    }
    @Test void sameFloorDifferentLapAndIncompleteReportsNeverCountAsAligned(){
        assertTrue(PartyReadiness.comparison(2,List.of(1L,8L)).contains("Khác chặng"));
        assertTrue(PartyReadiness.comparison(3,List.of(8L,8L)).contains("Chưa đủ"));
        assertTrue(PartyReadiness.comparison(2,List.of(8L,8L)).contains("cùng chặng"));
        assertEquals("",PartyReadiness.comparison(2,List.of()));
    }
    @Test void successfulAnnouncementIsBoundToTeamVisitAndGeneration(){
        var request=ready.begin(seat,life,group,12);
        assertTrue(ready.finish(request,seat,life,group,13,true));
        assertFalse(ready.finish(request,seat,life,group,14,false));
        assertTrue(ready.reported(seat,life,group,1212));
        assertFalse(ready.reported(seat,life,group,1213));
        assertFalse(ready.reported(seat,new Life(seat.session(),2,life.world()),group,20));
        assertFalse(ready.reported(seat,life,new Roster(1,List.of(seat)),20));
        assertFalse(ready.reported(new Seat(seat.session(),seat.generation()+1),life,group,20));
        ready.prune(1213);
        assertFalse(ready.reported(seat,life,group,13));
    }
    @Test void delayedCallbackCannotConfirmOrRemoveNewRequestAcrossTickWrap(){
        int start=Integer.MAX_VALUE-17;
        var first=ready.begin(seat,life,group,start);
        assertNull(ready.begin(seat,life,group,start+99));
        var second=ready.begin(seat,life,group,start+100);
        assertNotNull(second);
        assertFalse(ready.finish(first,seat,life,group,start+101,true));
        assertTrue(ready.finish(second,seat,life,group,start+102,false));
        assertFalse(ready.finish(second,seat,life,group,start+103,true));
        assertFalse(ready.reported(seat,life,group,start+104));
    }
    @Test void staleStateDoesNotPublish(){
        var r=ready.begin(seat,life,group,100);
        assertFalse(ready.finish(r,seat,life,null,101,true));
        assertFalse(ready.finish(r,seat,new Life(seat.session(),2,UUID.randomUUID()),group,102,true));
        assertFalse(ready.finish(r,new Seat(seat.session(),seat.generation()+1),life,group,103,true));
        assertFalse(ready.finish(r,seat,life,group,200,true));
        assertFalse(ready.reported(seat,life,group,201));
        ready.quit(seat.session());
        assertFalse(ready.finish(r,seat,life,group,105,true));
    }
    @Test void recheckAndQuitInvalidateOnlyTheMatchingSession(){
        var r=ready.begin(seat,life,group,0);
        assertTrue(ready.finish(r,seat,life,group,1,true));
        var next=ready.begin(seat,life,group,100);
        assertFalse(ready.reported(seat,life,group,100));
        assertTrue(ready.finish(next,seat,life,group,101,true));
        ready.quit(new SessionKey(seat.id(),seat.session().sessionEpoch()+1));
        assertTrue(ready.reported(seat,life,group,103));
        ready.quit(seat.session());
        assertFalse(ready.reported(seat,life,group,104));
    }
}

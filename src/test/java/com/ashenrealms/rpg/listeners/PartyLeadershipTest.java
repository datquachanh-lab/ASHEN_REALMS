package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.listeners.PartyManager.Seat;
import java.util.*;
import org.junit.jupiter.api.Test;
import static com.ashenrealms.rpg.listeners.PartyManager.Leadership.*;
import static com.ashenrealms.rpg.listeners.PartyManager.Result.*;
import static com.ashenrealms.rpg.listeners.ValtheraPartyTest.seat;
import static org.junit.jupiter.api.Assertions.*;

class PartyLeadershipTest {
    final PartyManager team=new PartyManager();
    final Seat a=seat(),b=seat(),c=seat(),d=seat();
    PartyLeadershipTest(){
        assertEquals(OK,team.create(a));
        for(var member:List.of(b,c)){
            assertEquals(OK,team.invite(a,member,0));
            assertEquals(OK,team.answer(member,a,1,true));
        }
        assertEquals(OK,team.invite(a,d,2));
    }
    @Test void promotionRotatesAuthorityWithoutLeaving(){
        var old=team.roster(a);
        var invite=team.tokenFor(d);
        assertEquals(OK,team.manage(old,a,c,PROMOTE,s->true));
        var current=team.roster(c);
        assertEquals(List.of(c,a,b),current.members());
        assertFalse(team.complete(old,current.members()));
        assertTrue(team.complete(current,old.members()));
        assertNull(team.tokenFor(d));
        assertEquals(NOT_LEADER,team.invite(a,d,4));
        assertEquals(OK,team.invite(c,d,5));
        assertEquals(EXPIRED,team.answer(d,a,6,true,invite.toString()));
        assertEquals(OK,team.answer(d,c,7,true));
    }
    @Test void removalCannotBeUndoneByReconnect(){
        var old=team.roster(a);
        assertEquals(OK,team.manage(old,a,b,KICK,s->true));
        assertNull(team.roster(b));
        assertNull(team.tokenFor(d));
        assertEquals(List.of(a,c),team.roster(c).members());
        team.disconnect(b.session(),5);
        var back=new Seat(new SessionKey(b.id(),2),1);
        team.admit(back);
        assertNull(team.returnTarget(back,7));
        assertEquals(OK,team.invite(a,back,8));
        assertEquals(OK,team.answer(back,a,9,true));
        assertEquals(INVALID,team.manage(team.roster(a),a,b,KICK,s->true));
        assertNotNull(team.roster(back));
    }
    @Test void rejectsSelfOutsidersWrongGenerationAndImpersonation(){
        var old=team.roster(a);
        for(var op:PartyManager.Leadership.values()){
            for(var invalid:List.of(a,d,new Seat(b.session(),2),new Seat(new SessionKey(b.id(),2),1)))
                assertEquals(INVALID,team.manage(old,a,invalid,op,s->true));
            assertEquals(NOT_LEADER,team.manage(old,c,b,op,s->true));
            assertEquals(NOT_LEADER,team.manage(old,new Seat(a.session(),2),b,op,s->true));
        }
        assertSame(old,team.roster(a));
        assertNotNull(team.tokenFor(d));
    }
    @Test void oneUnavailableMemberBlocksEitherAction(){
        var old=team.roster(a);
        var invite=team.tokenFor(d);
        for(var op:PartyManager.Leadership.values())for(var blocked:old.members()){
            assertEquals(BUSY,team.manage(old,a,b,op,s->!s.equals(blocked)));
            assertSame(old,team.roster(b));
            assertEquals(invite,team.tokenFor(d));
        }
    }
    @Test void staleRosterCannotApplyAfterMemberLeavesDuringCheck(){
        var old=team.roster(a);
        assertEquals(EXPIRED,team.manage(old,a,b,KICK,s->{
            if(s.equals(c))assertEquals(OK,team.leave(c));
            return true;
        }));
        assertEquals(List.of(a,b),team.roster(b).members());
        assertEquals(NOT_LEADER,team.manage(old,a,b,PROMOTE,s->true));
    }
    @Test void noReadinessOrSupportSurvivesPromotion(){
        var old=team.roster(a);
        var world=UUID.randomUUID();
        var x=new Life(a.session(),1,world);
        var y=new Life(b.session(),1,world);
        var link=team.supportLink(a,x,b,y);
        assertNotNull(link);
        var ready=new PartyReadiness();
        var request=ready.begin(b,y,old,1);
        assertEquals(OK,team.manage(old,a,c,PROMOTE,s->true));
        assertFalse(ready.finish(request,b,y,team.roster(b),2,true));
        assertNotEquals(link,team.supportLink(a,x,b,y));
        assertEquals(OK,team.manage(team.roster(c),c,b,KICK,s->true));
        assertNull(team.supportLink(a,x,b,y));
    }
}

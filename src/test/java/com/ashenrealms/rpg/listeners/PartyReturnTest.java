package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.listeners.PartyManager.Seat;
import org.junit.jupiter.api.Test;
import java.util.List;
import static org.junit.jupiter.api.Assertions.*;
import static com.ashenrealms.rpg.listeners.PartyManager.Result.OK;

class PartyReturnTest {
    final PartyManager teams=new PartyManager();
    final Seat a=ValtheraPartyTest.seat(),b=ValtheraPartyTest.seat(),c=ValtheraPartyTest.seat();
    final Seat back=new Seat(new SessionKey(b.id(),2),1);
    PartyReturnTest(){
        assertEquals(OK,teams.create(a)); join(b);
    }
    void join(Seat s){
        assertEquals(OK,teams.invite(a,s,1));
        assertEquals(OK,teams.answer(s,a,2,true));
    }
    @Test void explicitOnce(){
        var original=teams.roster(a);
        teams.disconnect(b.session(),5);
        var after=teams.roster(a);
        assertNull(teams.returnTarget(back,6));
        teams.admit(back);
        assertNull(teams.roster(back));
        assertFalse(teams.rejoin(back,original,7));
        assertTrue(teams.rejoin(back,after,8));
        assertFalse(teams.rejoin(back,after,8));
        teams.disconnect(b.session(),9);
        assertEquals(List.of(a,back),teams.roster(a).members());
        assertFalse(teams.compatible(original,a));
        assertNull(teams.roster(b));
    }
    @Test void newCharacterCannotReturn(){
        teams.disconnect(b.session(),5);
        var fresh=new Seat(back.session(),2);
        teams.admit(fresh);
        assertNull(teams.returnTarget(fresh,10));
        teams.admit(back);
        assertNull(teams.returnTarget(back,10));
    }
    @Test void newRosterInvalidatesEvenIfMembersLeaveAgain(){
        teams.disconnect(b.session(),5);teams.admit(back);
        join(c);teams.leave(c);
        assertNull(teams.returnTarget(back,10));
    }
    @Test void expiresAtBoundary(){
        int t=Integer.MAX_VALUE-2;
        teams.disconnect(b.session(),t);teams.admit(back);
        assertSame(teams.roster(a),teams.returnTarget(back,t+2399));
        assertNull(teams.returnTarget(back,t+2400));
    }
    @Test void voluntaryExitAndClose(){
        teams.leave(b);teams.disconnect(b.session(),5);teams.admit(back);
        assertNull(teams.returnTarget(back,6));
        join(back);teams.disconnect(back.session(),7);teams.clear();
        assertTrue(teams.teams().isEmpty());
    }
    @Test void leaderReturnsAsMember(){
        teams.disconnect(a.session(),5);
        var leader=new Seat(new SessionKey(a.id(),2),1);
        teams.admit(leader);
        assertTrue(teams.rejoin(leader,teams.roster(b),7));
        assertEquals(b,teams.roster(leader).leader());
    }
    @Test void noCarryOverAfterSecondDisconnect(){
        teams.disconnect(b.session(),5);teams.admit(back);
        teams.disconnect(back.session(),7);
        var later=new Seat(new SessionKey(b.id(),3),1);
        teams.admit(later); assertNull(teams.returnTarget(later,8));
    }
}
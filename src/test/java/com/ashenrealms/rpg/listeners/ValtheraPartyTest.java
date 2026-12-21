package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.listeners.PartyManager.*;
import java.util.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import static com.ashenrealms.rpg.listeners.PartyManager.Result.*;

class ValtheraPartyTest {
    final PartyManager parties=new PartyManager();
    final Seat a=seat(),b=seat(),c=seat();
    static Seat seat(){return new Seat(new SessionKey(UUID.randomUUID(),1),1);}
    void add(Seat s){
        assertEquals(OK,parties.invite(a,s,0));
        assertEquals(OK,parties.answer(s,a,1,true));
    }
    @Test void consentAndCap(){
        assertEquals(NOT_LEADER,parties.invite(a,b,0));
        assertEquals(OK,parties.create(a));
        assertEquals(OK,parties.invite(a,b,0));
        assertEquals(EXPIRED,parties.answer(b,c,1,true));
        assertEquals(OK,parties.answer(b,a,1,false));
        assertNull(parties.roster(b));
        assertEquals(OK,parties.invite(a,c,0));
        add(b);add(seat());add(seat());add(seat());
        assertEquals(FULL,parties.answer(c,a,10,true));
        assertEquals(FULL,parties.invite(a,c,11));
        assertEquals(NOT_LEADER,parties.invite(b,c,12));
        assertEquals(5,parties.roster(a).members().size());
        assertEquals(1,parties.teams().size());
    }
    @Test void privateAndPublicNeverMix(){
        assertTrue(parties.complete(null,List.of(a,b)));
        parties.create(a);
        var solo=parties.roster(a);
        assertTrue(parties.complete(solo,List.of(a)));
        assertFalse(parties.complete(null,List.of(a,b)));
        assertFalse(parties.compatible(solo,c));
        add(b);
        var team=parties.roster(a);
        assertFalse(parties.complete(solo,List.of(a)));
        assertFalse(parties.complete(team,List.of(a)));
        assertFalse(parties.complete(team,List.of(a,a)));
        assertTrue(parties.complete(team,List.of(b,a)));
        parties.leave(b);add(b);
        assertFalse(parties.complete(team,List.of(a,b)));
        assertTrue(parties.complete(parties.roster(a),List.of(a,b)));
    }
    @Test void epochGenerationAndLeadership(){
        parties.create(a);add(b);
        parties.invite(a,c,5);
        parties.quit(a.session());
        assertEquals(b,parties.roster(b).leader());
        assertEquals(EXPIRED,parties.answer(c,a,6,true));
        var newer=new Seat(new SessionKey(a.id(),2),1);
        parties.create(newer);
        parties.quit(a.session());
        assertNotNull(parties.roster(newer));
        parties.admit(new Seat(newer.session(),2));
        assertNull(parties.roster(newer));
        parties.clear();
        assertTrue(parties.teams().isEmpty());
    }
    @Test void expiryAcrossWrapAndReconnect(){
        parties.create(a);
        int t=Integer.MAX_VALUE-20;
        parties.invite(a,b,t);
        assertEquals(EXPIRED,parties.answer(b,a,t+600,true));
        parties.invite(a,b,100);
        var fresh=new Seat(b.session(),2);
        assertEquals(EXPIRED,parties.answer(fresh,a,101,true));
        parties.admit(fresh);
        assertEquals(EXPIRED,parties.answer(b,a,102,true));
        assertEquals(OK,parties.invite(a,fresh,103));
        assertEquals(OK,parties.answer(fresh,a,702,true));
    }
    @Test void hpDisplay(){
        assertEquals(100,PaperParty.percent(381,380));
        assertEquals(1,PaperParty.percent(.1,380));
        assertEquals(0,PaperParty.percent(0,380));
        assertEquals(50,PaperParty.percent(190,380));
        assertEquals(-1,PaperParty.percent(Double.NaN,380));
        assertEquals(-1,PaperParty.percent(190,0));
    }
}

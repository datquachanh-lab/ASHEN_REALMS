package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.listeners.PartyManager.Seat;
import java.util.UUID;
import org.junit.jupiter.api.*;
import static com.ashenrealms.rpg.listeners.PartyManager.Result.OK;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraPartySupportTest {
    final PartyManager party=new PartyManager();
    final UUID floor=new UUID(0,1);
    final Seat a=new Seat(new SessionKey(new UUID(1,1),11),3), b=new Seat(new SessionKey(new UUID(1,2),12),4);
    final Life caster=new Life(a.session(),8,floor), target=new Life(b.session(),9,floor);
    UUID link(){return party.supportLink(a,caster,b,target);}
    void join(){
        assertEquals(OK,party.invite(a,b,10));
        assertNull(link());
        assertEquals(OK,party.answer(b,a,11,true));
    }
    @BeforeEach void setup(){assertEquals(OK,party.create(a));join();}
    @Test void onlyCurrentDistinctSeats(){
        assertNotNull(link());
        assertEquals(link(),link());
        assertNull(party.supportLink(a,caster,a,caster));
        assertNull(party.supportLink(a,caster,new Seat(b.session(),5),target));
        assertNull(party.supportLink(new Seat(a.session(),4),caster,b,target));
    }
    @Test void noCrossFloorOrStaleSession(){
        assertNull(party.supportLink(a,caster,b,new Life(b.session(),9,new UUID(0,2))));
        assertNull(party.supportLink(a,caster,b,new Life(new SessionKey(b.id(),13),9,floor)));
        assertNull(party.supportLink(a,caster,b,null));
    }
    @Test void bondDoesNotReviveAfterReunion(){
        var first=link();
        assertEquals(OK,party.leave(b));
        assertNull(link());
        join();
        assertNotNull(link());
        assertNotEquals(first,link());
    }
    @Test void respawnAndReconnectInvalidateLink(){
        assertNotEquals(link(),party.supportLink(a,caster,b,new Life(b.session(),10,floor)));
        party.admit(new Seat(new SessionKey(a.id(),99),3));
        assertNull(link());
    }
}

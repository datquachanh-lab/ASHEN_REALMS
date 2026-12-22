package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.listeners.PartyManager.Seat;
import com.ashenrealms.rpg.listeners.SpellAudience.Ticket;
import java.util.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class SpellAudienceTest {
    private final UUID world=UUID.randomUUID();
    private Life life(){return new Life(new SessionKey(UUID.randomUUID(),1),2,world);}
    private final Life a=life(),b=life();
    private final UUID link=UUID.randomUUID();
    private final Ticket ticket=new Ticket(a,b,link);
    private final SpellAudience audience=new SpellAudience();

    @Test void requiresLiveLinkVisibilityAndRange() {
        assertFalse(audience.add(new Ticket(a,a,link),0,true));
        assertFalse(audience.add(new Ticket(a,b,null),0,true));
        assertFalse(audience.add(ticket,0,false));
        assertFalse(audience.add(ticket,256.01,true));
        assertFalse(audience.add(ticket,Double.NaN,true));
        assertTrue(audience.add(ticket,256,true));
        assertFalse(audience.add(ticket,0,true));
    }

    @Test void neverCarriesAcrossSessionsWorldsOrRevives() {
        assertFalse(ticket.valid(a,new Life(new SessionKey(b.id(),2),2,world),link,2,true));
        assertFalse(ticket.valid(a,new Life(b.session(),3,world),link,2,true));
        assertFalse(ticket.valid(new Life(a.session(),3,world),b,link,2,true));
        assertFalse(ticket.valid(a,new Life(b.session(),2,UUID.randomUUID()),link,2,true));
        assertFalse(ticket.valid(a,null,link,2,true));
        assertFalse(ticket.valid(a,b,link,2,false));
        assertFalse(ticket.valid(a,b,null,2,true));
    }

    @Test void reformedIdenticalPartyCannotResumePriorTrail() {
        var parties=new PartyManager();
        Seat s=new Seat(a.session(),1),t=new Seat(b.session(),1);
        parties.create(s);parties.invite(s,t,1);parties.answer(t,s,2,true);
        var capture=new Ticket(a,b,parties.supportLink(s,a,t,b));
        assertTrue(audience.add(capture,16,true));
        parties.leave(t);parties.invite(s,t,3);parties.answer(t,s,4,true);
        var replacement=parties.supportLink(s,a,t,b);
        assertNotNull(replacement);
        var revoked=new ArrayList<Ticket>();
        audience.prune(a.id(),k->k.valid(a,b,replacement,16,true),revoked::add);
        audience.prune(a.id(),k->false,revoked::add);
        assertEquals(List.of(capture),revoked);
    }

    @Test void twoOtherCastsPerViewerAndCapacityReturns() {
        var third=new Ticket(life(),b,link);
        assertTrue(audience.add(ticket,1,true));
        assertTrue(audience.add(new Ticket(life(),b,link),1,true));
        assertFalse(audience.add(third,1,true));
        assertTrue(audience.add(new Ticket(a,life(),link),1,true));
        audience.end(a.id());
        assertTrue(audience.add(third,1,true));
        audience.clear();
        assertTrue(audience.add(ticket,1,true));
    }
}

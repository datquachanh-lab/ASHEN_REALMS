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

    @Test void skydiveSequenceOnlyNewCastsCanReturnAfterDistanceOrRosterChange() {
        var parties=new PartyManager();
        Seat s=new Seat(a.session(),1),t=new Seat(b.session(),1);
        var revoked=new ArrayList<Ticket>();
        java.util.function.Supplier<Ticket> next=()->new Ticket(a,b,parties.supportLink(s,a,t,b));
        java.util.function.DoubleConsumer advance=d->audience.prune(a.id(),
                k->k.valid(a,b,parties.supportLink(s,a,t,b),d*d,true),revoked::add);
        assertFalse(audience.add(next.get(),5.3*5.3,true));
        parties.create(s);parties.invite(s,t,1);parties.answer(t,s,2,true);
        var first=next.get();
        assertTrue(audience.add(first,5.7*5.7,true));
        advance.accept(16);
        assertTrue(revoked.isEmpty());
        advance.accept(Math.hypot(60.700-46.130,64.700-54.232));
        advance.accept(5.3);
        assertEquals(List.of(first),revoked);
        audience.end(a.id());
        assertFalse(audience.add(next.get(),17.94*17.94,true));
        assertTrue(audience.add(next.get(),5.3*5.3,true));
        parties.leave(t);
        advance.accept(5.3);
        assertEquals(2,revoked.size());
        assertFalse(audience.add(next.get(),5.3*5.3,true));
        parties.invite(s,t,3);parties.answer(t,s,4,true);
        assertNotEquals(first.encounter(),next.get().encounter());
        assertTrue(audience.add(next.get(),5.3*5.3,true));
        assertTrue(audience.add(new Ticket(life(),b,link),1,true));
    }

    @Test void indexedLimitsAgreeWithIndependentTicketScanAcrossMixedLifecycles() {
        var random=new Random(5722);
        var actors=java.util.stream.Stream.generate(this::life).limit(24).toList();
        var expected=new HashSet<Ticket>();
        for(int i=0;i<12000;i++) {
            Life caster=actors.get(random.nextInt(actors.size()));
            Life viewer=actors.get(random.nextInt(actors.size()));
            int op=random.nextInt(100);
            if(op==0) {
                audience.clear();
                expected.clear();
            } else if(op<15) {
                audience.end(caster.id());
                expected.removeIf(k->k.caster().equals(caster));
            } else if(op<35) {
                var actual=new ArrayList<Ticket>();
                audience.prune(caster.id(),k->!k.viewer().equals(viewer),actual::add);
                var removed=new Ticket(caster,viewer,link);
                assertEquals(expected.remove(removed)?List.of(removed):List.of(),actual);
            } else {
                var next=new Ticket(caster,viewer,link);
                boolean allowed=!caster.equals(viewer)
                        && expected.stream().filter(k->k.viewer().equals(viewer)).count()<2
                        && expected.add(next);
                assertEquals(allowed,audience.add(next,1,true));
            }
        }
    }

    @Test void failedHideThenEndReleasesBothViewersExactlyOnce() {
        var c=life();
        assertTrue(audience.add(ticket,1,true));
        assertTrue(audience.add(new Ticket(a,c,link),1,true));
        assertThrows(IllegalStateException.class,()->audience.prune(a.id(),k->false,k->{throw new IllegalStateException();}));
        audience.end(a.id());
        audience.end(a.id());
        for(var viewer:List.of(b,c)) {
            assertTrue(audience.add(new Ticket(life(),viewer,link),1,true));
            assertTrue(audience.add(new Ticket(life(),viewer,link),1,true));
            assertFalse(audience.add(new Ticket(life(),viewer,link),1,true));
        }
    }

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

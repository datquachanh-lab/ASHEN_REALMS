package com.ashenrealms.rpg.appearance;

import com.ashenrealms.rpg.character.AppearanceSink.View;
import com.ashenrealms.rpg.character.CharacterGender;
import com.ashenrealms.rpg.race.Race;
import org.junit.jupiter.api.Test;
import java.util.*;
import static org.junit.jupiter.api.Assertions.*;

class R4VisitsTest {
    record Connection(UUID id) {}
    private final UUID id=new UUID(0,1);
    private final Connection first=new Connection(id), next=new Connection(id);
    private final R4Visits<Connection> visits=new R4Visits<>();
    private final View male=new View(id,1,1,1,Race.HUMAN,CharacterGender.MALE);
    private final View female=new View(id,2,2,2,Race.HUMAN,CharacterGender.FEMALE);
    private R4Roster roster(){return R4Roster.resolve(visits.roster(p->true));}
    private void enter(Connection player, View view){
        visits.join(player.id(),player);
        assertTrue(visits.admit(player.id(),player));
        assertTrue(visits.accept(player,view,view));
    }

    @Test void waitingForAuthReservesSlotButCannotReceiveOffersOrProvideSkin(){
        enter(first,male);
        var original=roster();
        var guest=new Connection(new UUID(0,19));
        assertEquals(R4Roster.slot(id),R4Roster.slot(guest.id()));
        visits.join(guest.id(),guest);
        assertNull(visits.viewer(guest.id(),guest));
        var stale=new View(guest.id(),1,1,3,Race.HUMAN,CharacterGender.MALE);
        assertFalse(visits.accept(guest,stale,stale));
        assertFalse(roster().canReuse(original.slots(),visits.roster(p->true).keySet()));
        assertTrue(roster().slots().isEmpty());
        assertEquals(Set.of(R4Roster.slot(id)),roster().conflicts());
        assertTrue(visits.quit(guest.id(),guest));
        assertEquals(original,roster());
    }

    @Test void replacementHasFreshPackStateAndSurvivesOldQuitAndWithdrawal(){
        assertEquals(first,next);
        enter(first,male);
        var old=visits.viewer(id,first);
        old.warned=old.declined=true;
        old.sent=UUID.randomUUID();
        enter(next,female);
        var live=visits.viewer(id,next);
        assertFalse(live.declined || live.warned);
        assertNull(live.sent);
        assertNull(visits.viewer(id,first));
        assertFalse(visits.admit(id,first));
        assertFalse(visits.accept(first,male,male));
        assertFalse(visits.withdraw(male));
        assertFalse(visits.quit(id,first));
        assertSame(live,visits.viewer(id,next));
        assertEquals(R4Roster.Gender.FEMALE,roster().slots().get(R4Roster.slot(id)).gender());
    }

    @Test void oldProofCannotPublishIntoAnEmptyNewSessionEvenWithHigherRevision(){
        visits.join(id,next);
        assertTrue(visits.admit(id,next));
        assertFalse(visits.accept(next,male,null));
        for(var wrong:List.of(new View(id,1,2,20,Race.HUMAN,CharacterGender.FEMALE),
                new View(id,2,1,20,Race.HUMAN,CharacterGender.FEMALE))){
            var confirmed=new View(id,2,2,20,Race.HUMAN,CharacterGender.FEMALE);
            assertFalse(visits.accept(next,wrong,confirmed));
        }
        assertTrue(roster().slots().isEmpty());
        assertTrue(visits.accept(next,female,female));
        assertFalse(visits.accept(next,male,male));
    }

    @Test void duplicateJoinDoesNotReofferDeclinedPackAndLossOfProofHidesLook(){
        enter(first,male);
        visits.viewer(id,first).declined=true;
        visits.join(id,first);
        assertFalse(visits.admit(id,first));
        assertTrue(visits.viewer(id,first).declined);
        assertFalse(visits.accept(first,male,male));
        assertEquals(Optional.empty(),visits.roster(p->false).get(id));
        assertTrue(visits.withdraw(male));
        assertTrue(roster().slots().isEmpty());
        assertTrue(visits.quit(id,first));
        assertTrue(visits.roster(p->true).isEmpty());
    }
}

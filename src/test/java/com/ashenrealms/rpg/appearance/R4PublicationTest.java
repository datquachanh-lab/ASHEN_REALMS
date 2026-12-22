package com.ashenrealms.rpg.appearance;

import com.ashenrealms.rpg.appearance.R4Roster.*;
import com.ashenrealms.rpg.race.Race;
import java.util.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class R4PublicationTest {
    private final UUID a=new UUID(0,1), b=new UUID(0,2), collision=new UUID(0,20);
    private final Look first=new Look(Race.HUMAN,Gender.MALE);
    private final Look second=new Look(Race.DWARF,Gender.FEMALE);
    private final Map<Integer,Look> published=Map.of(1,first,2,second);

    @Test void leavingAndReturningWithIdenticalAppearanceNeedNoNewArchive() {
        var alone=Map.of(a,Optional.of(first));
        assertTrue(R4Roster.resolve(alone).canReuse(published,alone.keySet()));
        var both=Map.of(a,Optional.of(first),b,Optional.of(second));
        assertTrue(R4Roster.resolve(both).canReuse(published,both.keySet()));
        assertFalse(R4Roster.resolve(Map.of()).canReuse(published,Set.of()));
    }

    @Test void loadingOrConflictingPlayersNeverInheritUnusedSlot() {
        var users=new HashMap<UUID,Optional<Look>>();
        users.put(a,Optional.of(first));
        users.put(collision,Optional.empty());
        assertFalse(R4Roster.resolve(users).canReuse(published,users.keySet()));
        users.put(collision,Optional.of(first));
        users.put(b,Optional.of(second));
        var conflict=R4Roster.resolve(users);
        assertEquals(Set.of(2),conflict.conflicts());
        assertFalse(conflict.canReuse(published,users.keySet()));
        assertTrue(conflict.canReuse(Map.of(1,first),users.keySet()));
        users.remove(collision);
        assertFalse(R4Roster.resolve(users).canReuse(conflict.slots(),users.keySet()));
    }

    @Test void changedLookOrNewOccupiedSlotRequiresPublication() {
        var users=Map.of(a,Optional.of(first),b,Optional.of(first));
        var roster=R4Roster.resolve(users);
        assertFalse(roster.canReuse(published,users.keySet()));
        assertFalse(roster.canReuse(Map.of(1,first),users.keySet()));
        var changed=new Look(Race.HUMAN,Gender.MALE,com.ashenrealms.rpg.classes.PlayerClass.VANGUARD);
        assertFalse(R4Roster.resolve(Map.of(a,Optional.of(changed))).canReuse(published,Set.of(a)));
    }
}

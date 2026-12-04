package com.ashenrealms.rpg;

import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.race.Race;
import org.junit.jupiter.api.Test;

import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * Verifies that Race and PlayerClass definitions match MASTER_BLUEPRINT.md exactly.
 */
class RaceAndClassTest {

    @Test
    void exactSevenRacesMatchBlueprint() {
        Race[] races = Race.values();
        assertEquals(7, races.length, "Must have exactly 7 races");

        List<String> names = List.of(
                "Human", "High Elf", "Dwarf", "Drakari", "Beastfolk", "Umbrakin", "Seraphim"
        );
        for (int i = 0; i < names.size(); i++) {
            assertEquals(names.get(i), races[i].getDisplayName());
            assertEquals(i + 1, races[i].getHomeFloor());
            assertTrue(Race.fromId(races[i].getId()).isPresent());
            assertTrue(Race.fromId(races[i].getDisplayName()).isPresent());
        }
    }

    @Test
    void invalidRaceIdsAreRejected() {
        assertTrue(Race.fromId(null).isEmpty());
        assertTrue(Race.fromId("").isEmpty());
        assertTrue(Race.fromId("   ").isEmpty());
        assertTrue(Race.fromId("orc").isEmpty());
        assertTrue(Race.fromId("dark_elf").isEmpty());
    }

    @Test
    void exactFourClassesMatchBlueprint() {
        PlayerClass[] classes = PlayerClass.values();
        assertEquals(4, classes.length, "Must have exactly 4 classes");

        assertEquals("Vanguard", classes[0].getDisplayName());
        assertEquals("Arcanist", classes[1].getDisplayName());
        assertEquals("Ranger", classes[2].getDisplayName());
        assertEquals("Warden", classes[3].getDisplayName());

        for (PlayerClass pc : classes) {
            assertEquals(5, pc.getSkills().size(), pc.getDisplayName() + " must define 5 skills including Ultimate");
            assertTrue(PlayerClass.fromId(pc.getId()).isPresent());
            assertTrue(PlayerClass.fromId(pc.getDisplayName()).isPresent());
        }
    }

    @Test
    void invalidClassIdsAreRejected() {
        assertTrue(PlayerClass.fromId(null).isEmpty());
        assertTrue(PlayerClass.fromId("").isEmpty());
        assertTrue(PlayerClass.fromId("assassin").isEmpty());
    }
}

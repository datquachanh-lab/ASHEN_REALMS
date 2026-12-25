package com.ashenrealms.rpg;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.resources.ResourceType;
import com.ashenrealms.rpg.stats.CharacterStats;
import com.ashenrealms.rpg.stats.ClassModifierRegistry;
import com.ashenrealms.rpg.stats.RaceModifierRegistry;
import com.ashenrealms.rpg.stats.StatConfig;
import com.ashenrealms.rpg.stats.StatManager;
import com.ashenrealms.rpg.stats.StatModifier;
import com.ashenrealms.rpg.stats.StatModifierSource;
import com.ashenrealms.rpg.stats.StatType;
import org.junit.jupiter.api.Test;

import java.util.UUID;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * Covers Scope G Race & Class modifier tests: all 7 Races, all 4 Classes,
 * exact Blueprint modifiers, no duplicate stacking, and safe null handling.
 */
class RaceAndClassModifierTest {

    private final StatManager statManager = new StatManager(
            StatConfig.defaults(),
            RaceModifierRegistry.blueprintDefaults(),
            ClassModifierRegistry.blueprintDefaults()
    );

    @Test
    void verifiesAllSevenRacesAndExactBlueprintModifiers() {
        assertEquals(7, Race.values().length);

        // Human: +3% secondary stats (DEF, CRIT, RES)
        CharacterStats human = statsFor(Race.HUMAN, null);
        assertEquals(10.3, human.getFinal(StatType.DEF), 1e-6);
        assertEquals(5.15, human.getFinal(StatType.CRIT), 1e-6);
        assertEquals(10.3, human.getFinal(StatType.RES), 1e-6);

        // High Elf: +5% Max MP (50 -> 52.5), -2% Max HP (100 -> 98.0)
        CharacterStats elf = statsFor(Race.HIGH_ELF, null);
        assertEquals(52.5, elf.getMaxResource(ResourceType.MP), 1e-6);
        assertEquals(98.0, elf.getMaxResource(ResourceType.HP), 1e-6);

        // Dwarf: +5% DEF (10 -> 10.5)
        CharacterStats dwarf = statsFor(Race.DWARF, null);
        assertEquals(10.5, dwarf.getFinal(StatType.DEF), 1e-6);

        // Beastfolk: -2% DEF (10 -> 9.8)
        CharacterStats beastfolk = statsFor(Race.BEASTFOLK, null);
        assertEquals(9.8, beastfolk.getFinal(StatType.DEF), 1e-6);

        // Seraphim: +4% RES (10 -> 10.4)
        CharacterStats seraphim = statsFor(Race.SERAPHIM, null);
        assertEquals(10.4, seraphim.getFinal(StatType.RES), 1e-6);

        // Drakari & Umbrakin passives are combat/dodge/elemental (M2.2+), base 9 stats untouched
        CharacterStats drakari = statsFor(Race.DRAKARI, null);
        CharacterStats umbrakin = statsFor(Race.UMBRAKIN, null);
        assertEquals(10.0, drakari.getFinal(StatType.STR));
        assertEquals(10.0, umbrakin.getFinal(StatType.AGI));
    }

    @Test
    void verifiesAllFourClassesAndSafeNullHandling() {
        assertEquals(4, PlayerClass.values().length);

        // Player without Race and without Class
        CharacterData unassigned = new CharacterData(UUID.randomUUID(), "Newbie", null, null, 1, 0L, 1, 0L, null, false, 1L, 1L);
        CharacterStats unassignedStats = statManager.recalculate(unassigned);
        assertEquals(10.0, unassignedStats.getFinal(StatType.STR));
        assertTrue(unassignedStats.getModifiersBySource(StatModifierSource.RACE).isEmpty());
        assertTrue(unassignedStats.getModifiersBySource(StatModifierSource.CLASS).isEmpty());

        // Player with Race but no Class yet
        CharacterStats elfNoClass = statsFor(Race.HIGH_ELF, null);
        assertEquals(52.5, elfNoClass.getMaxResource(ResourceType.MP), 1e-6);
        assertTrue(elfNoClass.getModifiersBySource(StatModifierSource.CLASS).isEmpty());

        // All 4 Classes keep neutral 0.0 numeric modifiers until explicitly configured
        for (PlayerClass pc : PlayerClass.values()) {
            CharacterStats withClass = statsFor(Race.DWARF, pc);
            assertEquals(10.5, withClass.getFinal(StatType.DEF), 1e-6);
        }
    }

    @Test
    void raceAndClassModifiersNeverDoubleStackAcrossRecalculations() {
        CharacterData data = CharacterData.createNew(UUID.randomUUID(), "DwarfTank", Race.DWARF, 1, 1L);
        data.setPlayerClass(PlayerClass.VANGUARD);

        CharacterStats first = statManager.recalculate(data);
        CharacterStats second = statManager.recalculate(data);
        CharacterStats third = statManager.recalculate(data);

        assertEquals(10.5, first.getFinal(StatType.DEF), 1e-6);
        assertEquals(10.5, second.getFinal(StatType.DEF), 1e-6);
        assertEquals(10.5, third.getFinal(StatType.DEF), 1e-6);
        assertEquals(1, third.getModifiersBySource(StatModifierSource.RACE).size());

        // Even if someone manually attempts to re-add the same Race modifier ID, it will not double-stack
        StatModifier duplicateRaceMod = statManager.getRaceModifiers().getStatModifiers(Race.DWARF).get(0);
        statManager.addCustomModifier(data.getUuid(), duplicateRaceMod);
        CharacterStats fourth = statManager.recalculate(data);
        assertEquals(10.5, fourth.getFinal(StatType.DEF), 1e-6);
    }

    private CharacterStats statsFor(Race race, PlayerClass playerClass) {
        CharacterData data = CharacterData.createNew(UUID.randomUUID(), "Tester", race, 1, 1L);
        data.setPlayerClass(playerClass);
        return statManager.recalculate(data);
    }
}

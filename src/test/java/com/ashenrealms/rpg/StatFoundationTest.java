package com.ashenrealms.rpg;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.stats.BaseStats;
import com.ashenrealms.rpg.stats.CharacterStats;
import com.ashenrealms.rpg.stats.ClassModifierRegistry;
import com.ashenrealms.rpg.stats.ModifierOperation;
import com.ashenrealms.rpg.stats.RaceModifierRegistry;
import com.ashenrealms.rpg.stats.StatChangeListener;
import com.ashenrealms.rpg.stats.StatConfig;
import com.ashenrealms.rpg.stats.StatManager;
import com.ashenrealms.rpg.stats.StatModifier;
import com.ashenrealms.rpg.stats.StatModifierSource;
import com.ashenrealms.rpg.stats.StatType;
import org.bukkit.configuration.file.YamlConfiguration;
import org.junit.jupiter.api.Test;

import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.logging.Logger;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * Covers Scope G Stat tests: creation, reading all 9 stats, base updates,
 * flat/percent modifier order, deduplication, missing race/class, invalid inputs, and YAML validation.
 */
class StatFoundationTest {

    @Test
    void createsValidCharacterStatsAndReadsAllNineStats() {
        UUID uuid = UUID.randomUUID();
        CharacterStats stats = CharacterStats.calculate(uuid, BaseStats.defaults(), List.of(), List.of(), StatConfig.defaults());

        assertEquals(uuid, stats.getOwnerUuid());
        assertEquals(10.0, stats.getFinal(StatType.STR));
        assertEquals(10.0, stats.getFinal(StatType.INT));
        assertEquals(10.0, stats.getFinal(StatType.VIT));
        assertEquals(10.0, stats.getFinal(StatType.AGI));
        assertEquals(10.0, stats.getFinal(StatType.DEX));
        assertEquals(10.0, stats.getFinal(StatType.WIS));
        assertEquals(10.0, stats.getFinal(StatType.DEF));
        assertEquals(5.0, stats.getFinal(StatType.CRIT));
        assertEquals(10.0, stats.getFinal(StatType.RES));
        assertEquals(9, StatType.values().length);
    }

    @Test
    void baseStatsCanBeUpdatedSafelyAndDistinguishedFromFinalStats() {
        BaseStats base = BaseStats.defaults().with(StatType.STR, 25.0);
        assertEquals(25.0, base.get(StatType.STR));

        CharacterStats stats = CharacterStats.calculate(
                UUID.randomUUID(),
                base,
                List.of(new StatModifier("buff:might", StatModifierSource.BUFF, StatType.STR, ModifierOperation.FLAT, 5.0)),
                List.of(),
                StatConfig.defaults()
        );
        assertEquals(25.0, stats.getBase(StatType.STR));
        assertEquals(30.0, stats.getFinal(StatType.STR));
    }

    @Test
    void appliesFlatThenPercentInExactOrderWithoutDoubleStacking() {
        UUID uuid = UUID.randomUUID();
        BaseStats base = BaseStats.defaults().with(StatType.INT, 20.0);

        // Order check: (20 + 10) * (1 + 0.50) = 45.0 (NOT 20*1.5 + 10 = 40.0)
        List<StatModifier> mods = List.of(
                new StatModifier("equip:staff", StatModifierSource.EQUIPMENT, StatType.INT, ModifierOperation.FLAT, 10.0),
                new StatModifier("buff:arcane", StatModifierSource.BUFF, StatType.INT, ModifierOperation.PERCENT, 0.50),
                // Duplicate ID must be ignored
                new StatModifier("equip:staff", StatModifierSource.EQUIPMENT, StatType.INT, ModifierOperation.FLAT, 999.0)
        );

        CharacterStats stats = CharacterStats.calculate(uuid, base, mods, List.of(), StatConfig.defaults());
        assertEquals(45.0, stats.getFinal(StatType.INT), 1e-6);
        assertEquals(2, stats.getModifiers().size());
    }

    @Test
    void statManagerHandlesMissingRaceClassAndRepeatedRecalculation() {
        StatManager manager = new StatManager(
                StatConfig.defaults(),
                RaceModifierRegistry.blueprintDefaults(),
                ClassModifierRegistry.blueprintDefaults()
        );

        AtomicInteger listenerCalls = new AtomicInteger(0);
        StatChangeListener listener = (id, prev, curr) -> listenerCalls.incrementAndGet();
        manager.registerListener(listener);

        UUID newUuid = UUID.randomUUID();
        CharacterStats unassigned = manager.recalculateUnassigned(newUuid);
        assertEquals(10.0, unassigned.getFinal(StatType.STR));
        assertEquals(1, listenerCalls.get());

        // Character with null Race and null Class
        CharacterData data = new CharacterData(newUuid, "NoRaceYet", null, null, 1, 0L, 1, 0L, null, false, 1L, 1L);
        CharacterStats noRaceStats = manager.recalculate(data);
        assertEquals(10.0, noRaceStats.getFinal(StatType.DEF));

        // Add custom modifier and recalculate multiple times -> must never double-stack
        manager.addCustomModifier(newUuid, new StatModifier(
                "admin:bonus_str", StatModifierSource.ADMIN, StatType.STR, ModifierOperation.FLAT, 15.0));
        data.setRace(Race.DWARF);
        manager.recalculate(data);
        CharacterStats secondRun = manager.recalculate(data);
        assertEquals(25.0, secondRun.getFinal(StatType.STR));
        assertEquals(10.5, secondRun.getFinal(StatType.DEF), 1e-6);
    }

    @Test
    void rejectsInvalidValuesAndHandlesOverflowClamping() {
        assertThrows(IllegalArgumentException.class, () -> BaseStats.defaults().with(StatType.STR, Double.NaN));
        assertThrows(IllegalArgumentException.class, () -> BaseStats.defaults().with(StatType.STR, -5.0));
        assertThrows(IllegalArgumentException.class, () -> new StatModifier(
                "", StatModifierSource.BUFF, StatType.STR, ModifierOperation.FLAT, 5.0));
        assertThrows(IllegalArgumentException.class, () -> new StatModifier(
                "bad", StatModifierSource.BUFF, StatType.STR, ModifierOperation.FLAT, Double.POSITIVE_INFINITY));

        // CRIT clamps cleanly to [0, 100]
        CharacterStats clampedCrit = CharacterStats.calculate(
                UUID.randomUUID(),
                BaseStats.defaults(),
                List.of(new StatModifier("overflow_crit", StatModifierSource.ADMIN, StatType.CRIT, ModifierOperation.FLAT, 500.0)),
                List.of(),
                StatConfig.defaults()
        );
        assertEquals(100.0, clampedCrit.getFinal(StatType.CRIT));
    }

    @Test
    void yamlConfigsLoadCleanlyAndFallbackSafelyOnInvalidValues() {
        try (var statsStream = getClass().getClassLoader().getResourceAsStream("config/stats.yml");
             var racesStream = getClass().getClassLoader().getResourceAsStream("config/races.yml");
             var classesStream = getClass().getClassLoader().getResourceAsStream("config/classes.yml")) {
            assertNotNull(statsStream);
            assertNotNull(racesStream);
            assertNotNull(classesStream);

            StatConfig statCfg = StatConfig.fromConfig(
                    YamlConfiguration.loadConfiguration(new InputStreamReader(statsStream, StandardCharsets.UTF_8)),
                    Logger.getLogger("TestYaml")
            );
            RaceModifierRegistry raceReg = RaceModifierRegistry.fromConfig(
                    YamlConfiguration.loadConfiguration(new InputStreamReader(racesStream, StandardCharsets.UTF_8)),
                    Logger.getLogger("TestYaml")
            );
            ClassModifierRegistry classReg = ClassModifierRegistry.fromConfig(
                    YamlConfiguration.loadConfiguration(new InputStreamReader(classesStream, StandardCharsets.UTF_8)),
                    Logger.getLogger("TestYaml")
            );

            assertEquals(10.0, statCfg.getBaseStats().get(StatType.STR));
            assertEquals(2, raceReg.getResourceModifiers(Race.HIGH_ELF).size());
            assertEquals(java.util.Map.of("STR:FLAT", 3.0, "VIT:FLAT", 3.0, "DEF:FLAT", 4.0,
                            "STR:PERCENT", 0.12, "VIT:PERCENT", 0.15, "DEF:PERCENT", 0.20),
                    classReg.getStatModifiers(com.ashenrealms.rpg.classes.PlayerClass.VANGUARD).stream()
                            .collect(java.util.stream.Collectors.toMap(
                                    mod -> mod.statType().name() + ":" + mod.operation().name(), StatModifier::value)));
        } catch (Exception ex) {
            throw new RuntimeException(ex);
        }

        // Invalid YAML values must fall back safely without throwing
        YamlConfiguration broken = new YamlConfiguration();
        broken.set("base-stats.str", -50.0);
        broken.set("base-stats.int", "not-a-number");
        broken.set("resource-policy.max-change", "UNKNOWN_POLICY");
        StatConfig safe = StatConfig.fromConfig(broken, Logger.getLogger("BrokenYaml"));
        assertEquals(10.0, safe.getBaseStats().get(StatType.STR));
        assertEquals(10.0, safe.getBaseStats().get(StatType.INT));
    }
}

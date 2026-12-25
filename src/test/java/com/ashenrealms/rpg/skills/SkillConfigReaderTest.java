package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.config.SkillConfigLoader;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.resources.ResourceType;
import com.ashenrealms.rpg.stats.*;
import org.bukkit.configuration.file.YamlConfiguration;
import org.junit.jupiter.api.Test;

import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.logging.Logger;
import static org.junit.jupiter.api.Assertions.*;

class SkillConfigReaderTest {
    private static final Logger LOG = Logger.getLogger("WP05-S1");

    private static YamlConfiguration packaged(String name) throws Exception {
        try (var stream = SkillConfigReaderTest.class.getResourceAsStream("/config/" + name + ".yml")) {
            assertNotNull(stream);
            var yaml = new YamlConfiguration();
            yaml.load(new InputStreamReader(stream, StandardCharsets.UTF_8));
            return yaml;
        }
    }

    @Test
    void catalogMatchesRosterBindingsAndCombatCoefficients() throws Exception {
        SkillCatalog catalog = SkillConfigLoader.load(packaged("skills"));
        assertEquals(31, catalog.definitions().size());
        // ID owner slot B M basePoise hits, before level scaling.
        String rows = """
                basic_vanguard vanguard 1 0 0.72 8 1
                basic_arcanist arcanist 1 0 0.58 4 1
                basic_ranger ranger 1 0 0.8 5 1
                basic_warden warden 1 0 0.75 5 1
                shield_bash vanguard 2 10 1.05 35 1
                heavy_strike vanguard 3 14 1.7 30 1
                iron_wall vanguard 4 0 0 0 1
                counter_stance vanguard 5 13 1.55 40 1
                unbreakable vanguard 7 20 1.6 35 1
                arcane_bolt arcanist 2 10 1.20 12 1
                flame_burst arcanist 3 14 1.55 18 1
                frost_nova arcanist 4 10 1.05 20 1
                arcane_shield arcanist 5 8 0.8 10 1
                meteor_fall arcanist 7 21 2.15 45 1
                precise_shot ranger 2 15 1.85 25 1
                rapid_volley ranger 3 6.5 0.72 5 5
                hunter_trap ranger 4 10 1.1 20 1
                shadow_step ranger 5 0 0 0 1
                rain_of_arrows ranger 7 9.5 0.8 6 7
                healing_light warden 2 18 1.4 0 1
                sacred_shield warden 3 22 1.3 0 1
                purifying_wave warden 4 16 1.45 25 1
                guardian_bond warden 5 0 0 0 1
                divine_sanctuary warden 7 12 0.85 0 6
                human_resolve human 6 0 0 0 1
                elven_focus high_elf 6 0 0 0 1
                mountain_stance dwarf 6 0 0 0 1
                dragon_roar drakari 6 14 1.15 18 1
                predator_instinct beastfolk 6 0 0 0 1
                veil_of_shadow umbrakin 6 0 0 0 1
                celestial_blessing seraphim 6 0 0 0 1
                """;
        Set<String> bindings = new HashSet<>();
        for (String row : rows.lines().toList()) {
            String[] c = row.split(" ");
            var skill = catalog.get(c[0]);
            assertEquals(c[1], skill.ownerId());
            assertEquals(Integer.parseInt(c[2]), skill.slot());
            assertEquals(Double.parseDouble(c[3]), skill.basePower());
            assertEquals(Double.parseDouble(c[4]), skill.multiplier());
            assertEquals(Double.parseDouble(c[5]), skill.basePoise());
            assertEquals(Integer.parseInt(c[6]), skill.hits());
            assertTrue(bindings.add(skill.ownerId() + ":" + skill.slot()));
            assertEquals(skill.slot() == 6, skill.ownerType() == SkillDefinition.OwnerType.RACE);
        }
        assertEquals("DEF", catalog.get("shield_bash").scalingStat());
        assertEquals(22, catalog.get("iron_wall").baseCost());
        assertEquals(0.35, catalog.get("iron_wall").parameters().get("dr"));
        assertEquals(10, catalog.get("elven_focus").baseCost());
        var grace = catalog.get("celestial_blessing").parameters();
        assertEquals(0.05, grace.get("hp-ratio"));
        assertEquals(0.70, grace.get("wis-factor"));
        assertEquals(2, grace.get("ally-count").intValue());
        assertEquals(15, grace.get("lockout-sec"));
        var sacred = catalog.get("sacred_shield");
        assertEquals("HOLY", sacred.element());
        assertEquals(8, sacred.parameters().get("solo-pulse-base"));
        assertEquals(.6, sacred.parameters().get("solo-pulse-multiplier"));
        assertEquals(6, sacred.parameters().get("solo-pulse-radius"));
        assertEquals(1.5, sacred.parameters().get("solo-pulse-icd-sec"));
        assertEquals(.03, catalog.get("arcane_shield").parameters().get("pulse-growth"));
        assertEquals(Set.of("counter_stance","arcane_shield","elven_focus","veil_of_shadow"),
                catalog.definitions().stream().filter(SkillDefinition::microGcd).map(SkillDefinition::id)
                        .collect(java.util.stream.Collectors.toSet()));
    }

    @Test
    void tierFixturesMatchAll93TrackAReferenceRows() throws Exception {
        var catalog = SkillConfigLoader.load(packaged("skills"));
        var config = StatConfig.fromConfig(packaged("stats"), LOG);
        var classes = ClassModifierRegistry.fromConfig(packaged("classes"), LOG);
        UUID uuid = UUID.randomUUID();
        // Track A CSV: cost, per-hit B, total Poise for each of Lv5, Lv25 and Lv50.
        String rows = """
                basic_vanguard 0.0 13.0 9.0 0.0 18.0 13.8 0.0 30.0 19.8
                basic_arcanist 0.0 13.0 4.5 0.0 18.0 6.9 0.0 30.0 9.9
                basic_ranger 0.0 13.0 5.6 0.0 18.0 8.6 0.0 30.0 12.3
                basic_warden 0.0 13.0 5.6 0.0 18.0 8.6 0.0 30.0 12.3
                shield_bash 19.0 12.0 39.2 24.0 22.0 60.2 31.0 34.5 86.4
                heavy_strike 28.0 16.8 33.6 35.0 30.8 51.6 45.0 48.3 74.1
                iron_wall 25.0 0.0 0.0 39.0 0.0 0.0 60.0 0.0 0.0
                counter_stance 19.0 15.6 44.8 24.0 28.6 68.8 31.0 44.85 98.8
                unbreakable 42.0 24.0 39.2 54.0 44.0 60.2 69.0 69.0 86.4
                arcane_bolt 11.0 12 13.4 21.0 22 20.6 34.0 34.5 29.6
                flame_burst 22.0 16.8 20.2 38.0 30.8 31.0 59.0 48.3 44.5
                frost_nova 20.0 12 22.4 35.0 22 34.4 54.0 34.5 49.4
                arcane_shield 25.0 8.96 11.2 42.0 13.76 17.2 64.0 19.76 24.7
                meteor_fall 50.0 25.2 50.4 81.0 46.2 77.4 121.0 72.45 111.1
                precise_shot 19.0 18.0 28.0 24.0 33.0 43.0 31.0 51.75 61.7
                rapid_volley 23.0 7.8 28.0 30.0 14.3 43.0 38.0 22.43 61.7
                hunter_trap 19.0 12.0 22.4 24.0 22.0 34.4 31.0 34.5 49.4
                shadow_step 21.0 0.0 0.0 27.0 0.0 0.0 35.0 0.0 0.0
                rain_of_arrows 42.0 11.4 47.0 54.0 20.9 72.2 69.0 32.77 103.7
                healing_light 20.0 20.16 0.0 35.0 30.96 0.0 54.0 44.46 0.0
                sacred_shield 25.0 24.64 0.0 42.0 37.84 0.0 63.0 54.34 0.0
                purifying_wave 25.0 19.2 28.0 42.0 35.2 43.0 63.0 55.2 61.7
                guardian_bond 27.0 0.0 0.0 45.0 0.0 0.0 68.0 0.0 0.0
                divine_sanctuary 56.0 14.4 0.0 90.0 26.4 0.0 133.0 41.4 0.0
                human_resolve 13.0 0.0 0.0 16.0 0.0 0.0 21.0 0.0 0.0
                elven_focus 11.0 0.0 0.0 21.0 0.0 0.0 34.0 0.0 0.0
                mountain_stance 16.0 0.0 0.0 20.0 0.0 0.0 26.0 0.0 0.0
                dragon_roar 16.0 16.8 20.2 20.0 30.8 31.0 26.0 48.3 44.5
                predator_instinct 15.0 0.0 0.0 19.0 0.0 0.0 24.0 0.0 0.0
                veil_of_shadow 17.0 0.0 0.0 30.0 0.0 0.0 47.0 0.0 0.0
                celestial_blessing 17.0 0.0 0.0 30.0 0.0 0.0 47.0 0.0 0.0
                """;
        for (String row : rows.lines().toList()) {
            String[] cells = row.split(" ");
            var skill = catalog.get(cells[0]);
            PlayerClass referenceClass = skill.ownerType() == SkillDefinition.OwnerType.CLASS
                    ? PlayerClass.fromId(skill.ownerId()).orElseThrow()
                    : skill.resource() == SkillDefinition.Resource.MP ? PlayerClass.ARCANIST : PlayerClass.VANGUARD;
            int col = 1;
            for (int level : new int[]{5, 25, 50}) {
                double preMp = SkillCostCalculator.baseClassMaxMp(uuid, referenceClass, level, config, classes);
                String label = skill.id() + " Lv" + level;
                assertEquals(Double.parseDouble(cells[col++]), SkillCostCalculator.quote(skill, level, preMp).amount(), 0, label);
                // CSV stores B to two decimals and Poise to one decimal.
                assertEquals(Double.parseDouble(cells[col++]), skill.primaryPowerAtLevel(level), .005000001, label);
                assertEquals(Double.parseDouble(cells[col++]), skill.poisePerHit(level) * skill.hits(), .050000001, label);
            }
        }
    }

    @Test
    void phaseOraclesSeparateImpactGroundAndNonCriticalBurn() throws Exception {
        var catalog = SkillConfigLoader.load(packaged("skills"));
        for (String id : List.of("meteor_fall", "flame_burst")) {
            var phases = catalog.get(id).phases();
            assertEquals(SkillPhase.Kind.DIRECT_AOE, phases.getFirst().kind());
            assertEquals(new SkillPhase(SkillPhase.Kind.DOT, false, false, false, false), phases.getLast());
        }
        for (String id : List.of("rain_of_arrows", "divine_sanctuary")) {
            var phase = catalog.get(id).phases().getFirst();
            assertEquals(SkillPhase.Kind.GROUND_HIT, phase.kind());
            assertFalse(phase.canParry());
            assertTrue(phase.canDodge());
        }
        var impact = catalog.get("meteor_fall");
        var input = new DamageInput(DamageType.MAGICAL, new DamageInput.Power(impact.basePower(), 0, impact.multiplier()),
                new DamageInput.Armor(0,0,0,0), new DamageInput.Element(0,0),
                new DamageInput.Critical(true, 50, 0), List.of(), List.of(), true, false, false);
        var calculator = new DamageCalculator();
        assertEquals(21*2.15, calculator.calculate(input, .75).finalDamage(), 1e-9);
        assertEquals(21*2.15*1.5, calculator.calculate(input, .25).finalDamage(), 1e-9);
    }

    private static void invalid(YamlConfiguration config, String path) {
        var ex = assertThrows(IllegalArgumentException.class, () -> SkillConfigLoader.load(config));
        assertTrue(ex.getMessage().contains(path), ex::getMessage);
    }

    @Test
    void rejectsBrokenRosterWithoutMutatingPublishedCatalog() throws Exception {
        var yaml = packaged("skills");
        var original = SkillConfigLoader.load(yaml);
        var rows = new ArrayList<>(yaml.getMapList("skills"));
        var first = rows.removeFirst();
        yaml.set("skills", rows);
        invalid(yaml, "skills.basic_vanguard.id");
        rows.add(first);
        rows.add(first);
        yaml.set("skills", rows);
        invalid(yaml, "skills.basic_vanguard.id");
        yaml.set("schema-version", 2);
        invalid(yaml, "schema-version");
        assertEquals(31, original.definitions().size());
        assertThrows(UnsupportedOperationException.class, () -> original.definitions().clear());
    }

    private static void corrupt(String id, String key, Object value, String expected) throws Exception {
        var yaml = packaged("skills");
        var rows = new ArrayList<>(yaml.getMapList("skills"));
        for (int i = 0; i < rows.size(); i++) {
            if (id.equals(rows.get(i).get("id"))) {
                var row = new HashMap<Object, Object>(rows.get(i));
                row.put(key, value);
                rows.set(i, row);
                break;
            }
        }
        yaml.set("skills", rows);
        invalid(yaml, "skills." + id + "." + expected);
    }

    @Test
    void rejectsInvalidBindingNumbersAndCapsWithFieldPaths() throws Exception {
        corrupt("shield_bash", "slot", 3, "slot");
        corrupt("shield_bash", "behavior-id", "invalid", "behavior-id");
        corrupt("shield_bash", "base-cost", -1, "base-cost");
        corrupt("shield_bash", "base-cost", Double.NaN, "base-cost");
        corrupt("shield_bash", "hits", 0, "hits");
        corrupt("elven_focus", "micro-gcd", false, "micro-gcd");
        corrupt("iron_wall", "parameters", Map.of("dr", .66), "parameters.dr");
        corrupt("unbreakable", "parameters", Map.of("dr", .76), "parameters.dr");
        corrupt("arcane_shield", "parameters", Map.of("shield-cap", .46), "parameters.shield-cap");
        corrupt("frost_nova", "parameters", Map.of("slow", .51), "parameters.slow");
        corrupt("frost_nova", "parameters", Map.of("boss-slow", .31), "parameters.boss-slow");
    }

    private static Map<String, Double> statValues(List<StatModifier> modifiers) {
        Map<String, Double> map = new HashMap<>();
        modifiers.forEach(m -> assertNull(map.put(m.statType() + ":" + m.operation(), m.value())));
        return map;
    }

    @Test
    void packagedModifiersMatchEveryDec03CellAndRaceBaseline() throws Exception {
        var classes = ClassModifierRegistry.fromConfig(packaged("classes"), LOG);
        var races = RaceModifierRegistry.fromConfig(packaged("races"), LOG);
        var stats = StatConfig.fromConfig(packaged("stats"), LOG);
        Map<PlayerClass, Map<String,Double>> expectedStats = Map.of(
                PlayerClass.VANGUARD, Map.of("STR:FLAT",3., "VIT:FLAT",3., "DEF:FLAT",4., "STR:PERCENT",.12, "VIT:PERCENT",.15, "DEF:PERCENT",.20),
                PlayerClass.ARCANIST, Map.of("INT:FLAT",4., "WIS:FLAT",3., "RES:FLAT",2., "INT:PERCENT",.20, "WIS:PERCENT",.15, "RES:PERCENT",.10),
                PlayerClass.RANGER, Map.of("DEX:FLAT",4., "AGI:FLAT",3., "CRIT:FLAT",6., "DEX:PERCENT",.18, "AGI:PERCENT",.15, "CRIT:PERCENT",0.),
                PlayerClass.WARDEN, Map.of("WIS:FLAT",4., "VIT:FLAT",3., "RES:FLAT",4., "WIS:PERCENT",.15, "VIT:PERCENT",.12, "RES:PERCENT",.20));
        Map<PlayerClass, Map<String,Double>> expectedResources = Map.of(
                PlayerClass.VANGUARD, Map.of("HP:FLAT",15., "STA:FLAT",10., "POISE:FLAT",15., "HP:PERCENT",.10, "POISE:PERCENT",.20),
                PlayerClass.ARCANIST, Map.of("MP:FLAT",20., "HP:PERCENT",-.05, "MP:PERCENT",.20, "POISE:PERCENT",-.10),
                PlayerClass.RANGER, Map.of("STA:FLAT",15., "HP:PERCENT",-.05, "STA:PERCENT",.10, "POISE:PERCENT",-.10),
                PlayerClass.WARDEN, Map.of("HP:FLAT",10., "MP:FLAT",20., "POISE:FLAT",10., "HP:PERCENT",.05, "MP:PERCENT",.15, "POISE:PERCENT",.10));
        for (PlayerClass pc : PlayerClass.values()) {
            assertEquals(expectedStats.get(pc), statValues(classes.getStatModifiers(pc)));
            Map<String,Double> actual = new HashMap<>();
            classes.getResourceModifiers(pc).forEach(m -> assertNull(actual.put(m.resourceType() + ":" + m.operation(), m.value())));
            assertEquals(expectedResources.get(pc), actual);
        }
        assertEquals(Map.of("DEF:PERCENT",.03,"CRIT:PERCENT",.03,"RES:PERCENT",.03), statValues(races.getStatModifiers(Race.HUMAN)));
        assertEquals(2, races.getResourceModifiers(Race.HIGH_ELF).size());
        assertEquals(150, stats.getBaseResource(ResourceType.HP));
        assertEquals(.10, stats.getPerLevelCritGrowth());
        var broken = new YamlConfiguration();
        broken.set("classes.vanguard.stat-modifiers.flat.str", "invalid");
        assertTrue(ClassModifierRegistry.fromConfig(broken, LOG).getStatModifiers(PlayerClass.VANGUARD).isEmpty());
    }

    @Test
    void costsUseClassOnlyProfileEvenWhenRaceChangesLiveMp() throws Exception {
        var stats = StatConfig.fromConfig(packaged("stats"), LOG);
        var classes = ClassModifierRegistry.fromConfig(packaged("classes"), LOG);
        var races = RaceModifierRegistry.fromConfig(packaged("races"), LOG);
        var catalog = SkillConfigLoader.load(packaged("skills"));
        UUID uuid = UUID.randomUUID();
        PlayerClass pc = PlayerClass.VANGUARD;
        int[] levels = {5, 25, 50}, expected = {25, 39, 60};
        for (int i = 0; i < levels.length; i++) {
            int level = levels[i];
            double pre = SkillCostCalculator.baseClassMaxMp(uuid, pc, level, stats, classes);
            for (Race race : List.of(Race.HUMAN, Race.HIGH_ELF)) {
                var mods = new ArrayList<>(classes.getResourceModifiers(pc));
                mods.addAll(races.getResourceModifiers(race));
                double live = CharacterStats.calculate(uuid, stats.baseStatsForLevel(level), classes.getStatModifiers(pc),
                        mods, stats).getMaxResource(ResourceType.MP);
                assertEquals(race == Race.HIGH_ELF ? pre * 1.05 : pre, live, 1e-9);
                assertEquals(expected[i], SkillCostCalculator.quote(catalog.get("iron_wall"), level, pre).amount());
            }
        }
        // Warden exercises WIS flat/percent and the MP flat/percent entries in the same profile.
        assertEquals((50 + (10 + 4) * 1.15 * 4 + 20) * 1.15,
                SkillCostCalculator.baseClassMaxMp(uuid, PlayerClass.WARDEN, 1, stats, classes), 1e-9);
    }

    @Test
    void packagedBasicProfilesMatchSignedRangesAndDisplayPoise() throws Exception {
        var catalog = SkillConfigLoader.load(packaged("skills"));
        String[] ids = {"basic_vanguard","basic_arcanist","basic_ranger","basic_warden"};
        double[] cadence = {1,.95,.90,.95}, expected = {19.8,9.9,12.3,12.3};
        for (int i = 0; i < ids.length; i++) {
            var skill = catalog.get(ids[i]);
            assertEquals(cadence[i], BasicAttackRules.cadence(skill, 0));
            assertEquals(expected[i], BasicAttackRules.displayPoise(skill, 50));
        }
        var cleave = catalog.get(ids[0]);
        assertEquals(3.2, cleave.range());
        assertEquals(70, cleave.angleDeg());
        assertEquals(2, cleave.aoeTargets() - 1);
        assertEquals(.4, cleave.parameters().get("secondary-multiplier"));
        assertEquals(22, catalog.get(ids[2]).range());
    }
}

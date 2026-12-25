package com.ashenrealms.rpg.stats;

import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.resources.ResourceModifier;
import com.ashenrealms.rpg.resources.ResourceType;
import org.bukkit.configuration.ConfigurationSection;
import org.bukkit.configuration.file.FileConfiguration;

import java.util.ArrayList;
import java.util.Collections;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;
import java.util.logging.Logger;

/**
 * Centralized registry of stat and resource modifiers for the 7 Blueprint {@link Race}s,
 * loaded and validated from {@code config/races.yml}.
 */
public final class RaceModifierRegistry {

    private final Map<Race, List<StatModifier>> statModifiers;
    private final Map<Race, List<ResourceModifier>> resourceModifiers;

    private RaceModifierRegistry(
            Map<Race, List<StatModifier>> statModifiers,
            Map<Race, List<ResourceModifier>> resourceModifiers
    ) {
        this.statModifiers = Collections.unmodifiableMap(new EnumMap<>(statModifiers));
        this.resourceModifiers = Collections.unmodifiableMap(new EnumMap<>(resourceModifiers));
    }

    public static RaceModifierRegistry blueprintDefaults() {
        EnumMap<Race, List<StatModifier>> statMap = new EnumMap<>(Race.class);
        EnumMap<Race, List<ResourceModifier>> resMap = new EnumMap<>(Race.class);
        for (Race race : Race.values()) {
            statMap.put(race, List.of());
            resMap.put(race, List.of());
        }

        // Human: +3% chỉ số phụ (DEF, CRIT, RES - marked TODO/CONFIRM in config/races.yml)
        statMap.put(Race.HUMAN, List.of(
                raceStatMod(Race.HUMAN, StatType.DEF, ModifierOperation.PERCENT, 0.03),
                raceStatMod(Race.HUMAN, StatType.CRIT, ModifierOperation.PERCENT, 0.03),
                raceStatMod(Race.HUMAN, StatType.RES, ModifierOperation.PERCENT, 0.03)
        ));

        // High Elf: +5% Max MP, -2% Max HP
        resMap.put(Race.HIGH_ELF, List.of(
                raceResMod(Race.HIGH_ELF, ResourceType.MP, ModifierOperation.PERCENT, 0.05),
                raceResMod(Race.HIGH_ELF, ResourceType.HP, ModifierOperation.PERCENT, -0.02)
        ));

        // Dwarf: +5% DEF
        statMap.put(Race.DWARF, List.of(
                raceStatMod(Race.DWARF, StatType.DEF, ModifierOperation.PERCENT, 0.05)
        ));

        // Beastfolk: -2% DEF
        statMap.put(Race.BEASTFOLK, List.of(
                raceStatMod(Race.BEASTFOLK, StatType.DEF, ModifierOperation.PERCENT, -0.02)
        ));

        // Seraphim: +4% RES
        statMap.put(Race.SERAPHIM, List.of(
                raceStatMod(Race.SERAPHIM, StatType.RES, ModifierOperation.PERCENT, 0.04)
        ));

        return new RaceModifierRegistry(statMap, resMap);
    }

    public static RaceModifierRegistry fromConfig(FileConfiguration config, Logger logger) {
        RaceModifierRegistry defaults = blueprintDefaults();
        if (config == null) {
            return defaults;
        }
        ConfigurationSection racesSection = config.getConfigurationSection("races");
        if (racesSection == null) {
            if (logger != null) {
                logger.warning("[races.yml] Missing 'races' section. Using blueprint defaults.");
            }
            return defaults;
        }

        EnumMap<Race, List<StatModifier>> statMap = new EnumMap<>(Race.class);
        EnumMap<Race, List<ResourceModifier>> resMap = new EnumMap<>(Race.class);

        for (Race race : Race.values()) {
            ConfigurationSection raceSec = racesSection.getConfigurationSection(race.getId());
            if (raceSec == null) {
                statMap.put(race, defaults.getStatModifiers(race));
                resMap.put(race, defaults.getResourceModifiers(race));
                continue;
            }

            List<StatModifier> loadedStats = parseStatModifiers(race, raceSec.getConfigurationSection("stat-modifiers"), logger);
            List<ResourceModifier> loadedRes = parseResourceModifiers(race, raceSec.getConfigurationSection("resource-modifiers"), logger);
            statMap.put(race, Collections.unmodifiableList(loadedStats));
            resMap.put(race, Collections.unmodifiableList(loadedRes));
        }

        return new RaceModifierRegistry(statMap, resMap);
    }

    public List<StatModifier> getStatModifiers(Race race) {
        if (race == null) {
            return List.of();
        }
        return statModifiers.getOrDefault(race, List.of());
    }

    public List<ResourceModifier> getResourceModifiers(Race race) {
        if (race == null) {
            return List.of();
        }
        return resourceModifiers.getOrDefault(race, List.of());
    }

    private static List<StatModifier> parseStatModifiers(
            Race race,
            ConfigurationSection modSection,
            Logger logger
    ) {
        if (modSection == null) {
            return List.of();
        }
        List<StatModifier> result = new ArrayList<>();
        readStatOpSection(race, modSection.getConfigurationSection("flat"), ModifierOperation.FLAT, result, logger);
        readStatOpSection(race, modSection.getConfigurationSection("percent"), ModifierOperation.PERCENT, result, logger);
        return result;
    }

    private static void readStatOpSection(
            Race race,
            ConfigurationSection opSec,
            ModifierOperation op,
            List<StatModifier> out,
            Logger logger
    ) {
        if (opSec == null) {
            return;
        }
        for (String key : opSec.getKeys(false)) {
            var typeOpt = StatType.fromKey(key);
            if (typeOpt.isEmpty()) {
                if (logger != null) {
                    logger.warning("[races.yml] Unknown StatType '" + key + "' for race '" + race.getId() + "'.");
                }
                continue;
            }
            Object raw = opSec.get(key);
            if (!(raw instanceof Number num) || !Double.isFinite(num.doubleValue())) {
                if (logger != null) {
                    logger.warning("[races.yml] Invalid modifier value for race '" + race.getId() + "' stat '" + key + "'.");
                }
                continue;
            }
            out.add(raceStatMod(race, typeOpt.get(), op, num.doubleValue()));
        }
    }

    private static List<ResourceModifier> parseResourceModifiers(
            Race race,
            ConfigurationSection modSection,
            Logger logger
    ) {
        if (modSection == null) {
            return List.of();
        }
        List<ResourceModifier> result = new ArrayList<>();
        readResOpSection(race, modSection.getConfigurationSection("flat"), ModifierOperation.FLAT, result, logger);
        readResOpSection(race, modSection.getConfigurationSection("percent"), ModifierOperation.PERCENT, result, logger);
        return result;
    }

    private static void readResOpSection(
            Race race,
            ConfigurationSection opSec,
            ModifierOperation op,
            List<ResourceModifier> out,
            Logger logger
    ) {
        if (opSec == null) {
            return;
        }
        for (String key : opSec.getKeys(false)) {
            var typeOpt = ResourceType.fromKey(key);
            if (typeOpt.isEmpty()) {
                if (logger != null) {
                    logger.warning("[races.yml] Unknown ResourceType '" + key + "' for race '" + race.getId() + "'.");
                }
                continue;
            }
            Object raw = opSec.get(key);
            if (!(raw instanceof Number num) || !Double.isFinite(num.doubleValue())) {
                if (logger != null) {
                    logger.warning("[races.yml] Invalid modifier value for race '" + race.getId() + "' resource '" + key + "'.");
                }
                continue;
            }
            out.add(raceResMod(race, typeOpt.get(), op, num.doubleValue()));
        }
    }

    private static StatModifier raceStatMod(Race race, StatType stat, ModifierOperation op, double val) {
        String id = "race:" + race.getId() + ":stat:" + stat.getKey() + ":" + op.name().toLowerCase();
        return new StatModifier(id, StatModifierSource.RACE, stat, op, val);
    }

    private static ResourceModifier raceResMod(Race race, ResourceType res, ModifierOperation op, double val) {
        String id = "race:" + race.getId() + ":res:" + res.getKey() + ":" + op.name().toLowerCase();
        return new ResourceModifier(id, StatModifierSource.RACE, res, op, val);
    }
}

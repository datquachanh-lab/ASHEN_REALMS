package com.ashenrealms.rpg.stats;

import com.ashenrealms.rpg.classes.PlayerClass;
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
 * Centralized registry of stat and resource modifiers for the 4 Blueprint {@link PlayerClass}es,
 * loaded and validated from {@code config/classes.yml}.
 */
public final class ClassModifierRegistry {

    private final Map<PlayerClass, List<StatModifier>> statModifiers;
    private final Map<PlayerClass, List<ResourceModifier>> resourceModifiers;

    private ClassModifierRegistry(
            Map<PlayerClass, List<StatModifier>> statModifiers,
            Map<PlayerClass, List<ResourceModifier>> resourceModifiers
    ) {
        this.statModifiers = Collections.unmodifiableMap(new EnumMap<>(statModifiers));
        this.resourceModifiers = Collections.unmodifiableMap(new EnumMap<>(resourceModifiers));
    }

    /**
     * Blueprint defines class primary stat affinities without numeric bonus values yet,
     * so all defaults remain empty until configured/approved in {@code config/classes.yml}.
     */
    public static ClassModifierRegistry blueprintDefaults() {
        EnumMap<PlayerClass, List<StatModifier>> statMap = new EnumMap<>(PlayerClass.class);
        EnumMap<PlayerClass, List<ResourceModifier>> resMap = new EnumMap<>(PlayerClass.class);
        for (PlayerClass playerClass : PlayerClass.values()) {
            statMap.put(playerClass, List.of());
            resMap.put(playerClass, List.of());
        }
        return new ClassModifierRegistry(statMap, resMap);
    }

    public static ClassModifierRegistry fromConfig(FileConfiguration config, Logger logger) {
        ClassModifierRegistry defaults = blueprintDefaults();
        if (config == null) {
            return defaults;
        }
        ConfigurationSection classesSection = config.getConfigurationSection("classes");
        if (classesSection == null) {
            if (logger != null) {
                logger.warning("[classes.yml] Missing 'classes' section. Using empty defaults.");
            }
            return defaults;
        }

        EnumMap<PlayerClass, List<StatModifier>> statMap = new EnumMap<>(PlayerClass.class);
        EnumMap<PlayerClass, List<ResourceModifier>> resMap = new EnumMap<>(PlayerClass.class);

        for (PlayerClass playerClass : PlayerClass.values()) {
            ConfigurationSection clsSec = classesSection.getConfigurationSection(playerClass.getId());
            if (clsSec == null) {
                statMap.put(playerClass, List.of());
                resMap.put(playerClass, List.of());
                continue;
            }
            List<StatModifier> loadedStats = parseStatModifiers(playerClass, clsSec.getConfigurationSection("stat-modifiers"), logger);
            List<ResourceModifier> loadedRes = parseResourceModifiers(playerClass, clsSec.getConfigurationSection("resource-modifiers"), logger);
            statMap.put(playerClass, Collections.unmodifiableList(loadedStats));
            resMap.put(playerClass, Collections.unmodifiableList(loadedRes));
        }

        return new ClassModifierRegistry(statMap, resMap);
    }

    public List<StatModifier> getStatModifiers(PlayerClass playerClass) {
        if (playerClass == null) {
            return List.of();
        }
        return statModifiers.getOrDefault(playerClass, List.of());
    }

    public List<ResourceModifier> getResourceModifiers(PlayerClass playerClass) {
        if (playerClass == null) {
            return List.of();
        }
        return resourceModifiers.getOrDefault(playerClass, List.of());
    }

    private static List<StatModifier> parseStatModifiers(
            PlayerClass playerClass,
            ConfigurationSection modSection,
            Logger logger
    ) {
        if (modSection == null) {
            return List.of();
        }
        List<StatModifier> result = new ArrayList<>();
        readStatOpSection(playerClass, modSection.getConfigurationSection("flat"), ModifierOperation.FLAT, result, logger);
        readStatOpSection(playerClass, modSection.getConfigurationSection("percent"), ModifierOperation.PERCENT, result, logger);
        return result;
    }

    private static void readStatOpSection(
            PlayerClass playerClass,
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
                    logger.warning("[classes.yml] Unknown StatType '" + key + "' for class '" + playerClass.getId() + "'.");
                }
                continue;
            }
            Object raw = opSec.get(key);
            if (!(raw instanceof Number num) || !Double.isFinite(num.doubleValue())) {
                if (logger != null) {
                    logger.warning("[classes.yml] Invalid modifier value for class '" + playerClass.getId() + "' stat '" + key + "'.");
                }
                continue;
            }
            String id = "class:" + playerClass.getId() + ":stat:" + typeOpt.get().getKey() + ":" + op.name().toLowerCase();
            out.add(new StatModifier(id, StatModifierSource.CLASS, typeOpt.get(), op, num.doubleValue()));
        }
    }

    private static List<ResourceModifier> parseResourceModifiers(
            PlayerClass playerClass,
            ConfigurationSection modSection,
            Logger logger
    ) {
        if (modSection == null) {
            return List.of();
        }
        List<ResourceModifier> result = new ArrayList<>();
        readResOpSection(playerClass, modSection.getConfigurationSection("flat"), ModifierOperation.FLAT, result, logger);
        readResOpSection(playerClass, modSection.getConfigurationSection("percent"), ModifierOperation.PERCENT, result, logger);
        return result;
    }

    private static void readResOpSection(
            PlayerClass playerClass,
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
                    logger.warning("[classes.yml] Unknown ResourceType '" + key + "' for class '" + playerClass.getId() + "'.");
                }
                continue;
            }
            Object raw = opSec.get(key);
            if (!(raw instanceof Number num) || !Double.isFinite(num.doubleValue())) {
                if (logger != null) {
                    logger.warning("[classes.yml] Invalid modifier value for class '" + playerClass.getId() + "' resource '" + key + "'.");
                }
                continue;
            }
            String id = "class:" + playerClass.getId() + ":res:" + typeOpt.get().getKey() + ":" + op.name().toLowerCase();
            out.add(new ResourceModifier(id, StatModifierSource.CLASS, typeOpt.get(), op, num.doubleValue()));
        }
    }
}

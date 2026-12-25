package com.ashenrealms.rpg.stats;

import com.ashenrealms.rpg.resources.ResourceMaxChangePolicy;
import com.ashenrealms.rpg.resources.ResourceType;
import org.bukkit.configuration.file.FileConfiguration;

import java.util.Collections;
import java.util.EnumMap;
import java.util.Map;
import java.util.logging.Logger;

/**
 * Validated configuration for base stats, base resources, scaling factors,
 * and resource max-change policy loaded from {@code config/stats.yml}.
 */
public final class StatConfig {

    public static final int DEFAULT_DIRTY_SAVE_INTERVAL_SECONDS = 30;
    public static final int MIN_DIRTY_SAVE_INTERVAL_SECONDS = 5;
    public static final int MAX_DIRTY_SAVE_INTERVAL_SECONDS = 3600;

    private final BaseStats baseStats;
    private final Map<ResourceType, Double> baseResources;
    private final StatGrowth growth;
    private final double vitToHp;
    private final double wisToMp;
    private final double agiToSta;
    private final double defToPoise;
    private final ResourceMaxChangePolicy resourceMaxChangePolicy;
    private final int dirtySaveIntervalSeconds;

    public StatConfig(
            BaseStats baseStats,
            Map<ResourceType, Double> baseResources,
            double perLevelStatGrowth,
            double vitToHp,
            double wisToMp,
            double agiToSta,
            double defToPoise,
            ResourceMaxChangePolicy resourceMaxChangePolicy
    ) {
        this(
                baseStats,
                baseResources,
                perLevelStatGrowth,
                vitToHp,
                wisToMp,
                agiToSta,
                defToPoise,
                resourceMaxChangePolicy,
                DEFAULT_DIRTY_SAVE_INTERVAL_SECONDS
        );
    }

    public StatConfig(
            BaseStats baseStats,
            Map<ResourceType, Double> baseResources,
            double perLevelStatGrowth,
            double vitToHp,
            double wisToMp,
            double agiToSta,
            double defToPoise,
            ResourceMaxChangePolicy resourceMaxChangePolicy,
            int dirtySaveIntervalSeconds
    ) {
        this(baseStats, baseResources, new StatGrowth(perLevelStatGrowth, 0.0),
                vitToHp, wisToMp, agiToSta, defToPoise, resourceMaxChangePolicy, dirtySaveIntervalSeconds);
    }

    private StatConfig(
            BaseStats baseStats, Map<ResourceType, Double> baseResources, StatGrowth growth,
            double vitToHp, double wisToMp, double agiToSta, double defToPoise,
            ResourceMaxChangePolicy resourceMaxChangePolicy, int dirtySaveIntervalSeconds
    ) {
        this.baseStats = baseStats;
        this.baseResources = Collections.unmodifiableMap(new EnumMap<>(baseResources));
        this.growth = growth;
        this.vitToHp = vitToHp;
        this.wisToMp = wisToMp;
        this.agiToSta = agiToSta;
        this.defToPoise = defToPoise;
        this.resourceMaxChangePolicy = resourceMaxChangePolicy;
        this.dirtySaveIntervalSeconds = Math.max(
                MIN_DIRTY_SAVE_INTERVAL_SECONDS,
                Math.min(MAX_DIRTY_SAVE_INTERVAL_SECONDS, dirtySaveIntervalSeconds)
        );
    }

    public static StatConfig defaults() {
        EnumMap<ResourceType, Double> res = new EnumMap<>(ResourceType.class);
        res.put(ResourceType.HP, 100.0);
        res.put(ResourceType.MP, 50.0);
        res.put(ResourceType.STA, 100.0);
        res.put(ResourceType.POISE, 50.0);
        return new StatConfig(
                BaseStats.defaults(),
                res,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                ResourceMaxChangePolicy.CLAMP_CURRENT,
                DEFAULT_DIRTY_SAVE_INTERVAL_SECONDS
        );
    }

    public static StatConfig fromConfig(FileConfiguration config, Logger logger) {
        StatConfig def = defaults();
        if (config == null) {
            return def;
        }

        EnumMap<StatType, Double> statsMap = new EnumMap<>(StatType.class);
        for (StatType type : StatType.values()) {
            double val = readNonNegative(
                    config,
                    "base-stats." + type.getKey(),
                    def.baseStats.get(type),
                    type.getMinValue(),
                    logger
            );
            statsMap.put(type, type.clamp(val));
        }

        EnumMap<ResourceType, Double> resMap = new EnumMap<>(ResourceType.class);
        for (ResourceType type : ResourceType.values()) {
            double val = readNonNegative(
                    config,
                    "base-resources." + type.getKey(),
                    def.getBaseResource(type),
                    type.getMinMaximum(),
                    logger
            );
            resMap.put(type, type.clampMaximum(val));
        }

        double growth = readNonNegative(config, "scaling.per-level-stat-growth", 0.0, 0.0, logger);
        double critGrowth = readNonNegative(config, "scaling.per-level-crit-growth", 0.0, 0.0, logger);
        double vitToHp = readNonNegative(config, "scaling.vit-to-hp", 0.0, 0.0, logger);
        double wisToMp = readNonNegative(config, "scaling.wis-to-mp", 0.0, 0.0, logger);
        double agiToSta = readNonNegative(config, "scaling.agi-to-sta", 0.0, 0.0, logger);
        double defToPoise = readNonNegative(config, "scaling.def-to-poise", 0.0, 0.0, logger);

        String rawPolicy = config.getString("resource-policy.max-change", ResourceMaxChangePolicy.CLAMP_CURRENT.name());
        ResourceMaxChangePolicy policy = ResourceMaxChangePolicy.fromString(rawPolicy, null);
        if (policy == null) {
            if (logger != null) {
                logger.warning("[stats.yml] Invalid resource-policy.max-change '" + rawPolicy
                        + "'. Falling back to CLAMP_CURRENT.");
            }
            policy = ResourceMaxChangePolicy.CLAMP_CURRENT;
        }

        int dirtySaveIntervalSeconds = readIntervalSeconds(
                config,
                "resource-persistence.dirty-save-interval-seconds",
                DEFAULT_DIRTY_SAVE_INTERVAL_SECONDS,
                logger
        );

        return new StatConfig(
                new BaseStats(statsMap),
                resMap,
                new StatGrowth(growth, critGrowth),
                vitToHp,
                wisToMp,
                agiToSta,
                defToPoise,
                policy,
                dirtySaveIntervalSeconds
        );
    }

    public BaseStats getBaseStats() {
        return baseStats;
    }

    public BaseStats baseStatsForLevel(int level) {
        return growth.atLevel(baseStats, level);
    }

    public double getBaseResource(ResourceType type) {
        return baseResources.getOrDefault(type, type.getMinMaximum());
    }

    public Map<ResourceType, Double> getBaseResources() {
        return baseResources;
    }

    public double getPerLevelStatGrowth() {
        return growth.common();
    }

    public double getPerLevelCritGrowth() {
        return growth.crit();
    }

    public double getVitToHp() {
        return vitToHp;
    }

    public double getWisToMp() {
        return wisToMp;
    }

    public double getAgiToSta() {
        return agiToSta;
    }

    public double getDefToPoise() {
        return defToPoise;
    }

    public ResourceMaxChangePolicy getResourceMaxChangePolicy() {
        return resourceMaxChangePolicy;
    }

    public int getDirtySaveIntervalSeconds() {
        return dirtySaveIntervalSeconds;
    }

    private static int readIntervalSeconds(
            FileConfiguration cfg,
            String path,
            int fallback,
            Logger logger
    ) {
        if (!cfg.contains(path)) {
            return fallback;
        }
        Object raw = cfg.get(path);
        if (!(raw instanceof Number num)) {
            if (logger != null) {
                logger.warning("[stats.yml] Non-numeric value at '" + path + "'. Using default " + fallback + "s.");
            }
            return fallback;
        }
        double rawDouble = num.doubleValue();
        if (!Double.isFinite(rawDouble)) {
            if (logger != null) {
                logger.warning("[stats.yml] Invalid interval at '" + path + "'. Using default " + fallback + "s.");
            }
            return fallback;
        }
        int val = num.intValue();
        if (val < MIN_DIRTY_SAVE_INTERVAL_SECONDS || val > MAX_DIRTY_SAVE_INTERVAL_SECONDS) {
            int clamped = Math.max(MIN_DIRTY_SAVE_INTERVAL_SECONDS, Math.min(MAX_DIRTY_SAVE_INTERVAL_SECONDS, val));
            if (logger != null) {
                logger.warning("[stats.yml] Interval " + val + "s at '" + path + "' out of range ["
                        + MIN_DIRTY_SAVE_INTERVAL_SECONDS + ".." + MAX_DIRTY_SAVE_INTERVAL_SECONDS
                        + "]. Clamping to " + clamped + "s.");
            }
            return clamped;
        }
        return val;
    }

    private static double readNonNegative(
            FileConfiguration cfg,
            String path,
            double fallback,
            double minAllowed,
            Logger logger
    ) {
        if (!cfg.contains(path)) {
            return fallback;
        }
        Object raw = cfg.get(path);
        if (!(raw instanceof Number num)) {
            if (logger != null) {
                logger.warning("[stats.yml] Non-numeric value at '" + path + "'. Using default " + fallback);
            }
            return fallback;
        }
        double val = num.doubleValue();
        if (!Double.isFinite(val) || val < minAllowed) {
            if (logger != null) {
                logger.warning("[stats.yml] Invalid value " + val + " at '" + path
                        + "' (must be finite and >= " + minAllowed + "). Using default " + fallback);
            }
            return fallback;
        }
        return val;
    }
}

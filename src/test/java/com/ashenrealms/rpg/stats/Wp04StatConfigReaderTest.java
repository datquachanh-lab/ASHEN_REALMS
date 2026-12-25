package com.ashenrealms.rpg.stats;

import com.ashenrealms.rpg.character.ProgressionRuleConfig;
import com.ashenrealms.rpg.resources.ResourceType;
import org.bukkit.configuration.file.YamlConfiguration;
import org.junit.jupiter.api.Test;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import static org.junit.jupiter.api.Assertions.*;

class Wp04StatConfigReaderTest {
    @Test
    void legacyConstructorAndMissingKeyUseZeroCritGrowth() {
        var defaults = StatConfig.defaults();
        var legacy = new StatConfig(BaseStats.defaults(), defaults.getBaseResources(), 2,
                0, 0, 0, 0, defaults.getResourceMaxChangePolicy());
        var yaml = new YamlConfiguration();
        yaml.set("scaling.per-level-stat-growth", 2);
        for (var config : new StatConfig[]{legacy, StatConfig.fromConfig(yaml, null)}) {
            assertEquals(0, config.getPerLevelCritGrowth());
            assertEquals(5, config.baseStatsForLevel(50).get(StatType.CRIT));
            assertEquals(108, config.baseStatsForLevel(50).get(StatType.STR));
        }
    }

    @Test
    void readerAcceptsCritOnlyAndDefaultsInvalidKeysIndependently() {
        var yaml = new YamlConfiguration();
        yaml.set("scaling.per-level-crit-growth", 0.10);
        assertEquals(9.9, StatConfig.fromConfig(yaml, null).baseStatsForLevel(50).get(StatType.CRIT), 1e-10);
        for (Object bad : new Object[]{-1, Double.NaN, Double.POSITIVE_INFINITY, "text"}) {
            yaml.set("scaling.per-level-stat-growth", 2);
            yaml.set("scaling.per-level-crit-growth", bad);
            var invalidCrit = StatConfig.fromConfig(yaml, null);
            assertEquals(0, invalidCrit.getPerLevelCritGrowth());
            assertEquals(2, invalidCrit.getPerLevelStatGrowth());
            yaml.set("scaling.per-level-stat-growth", bad);
            yaml.set("scaling.per-level-crit-growth", 0.10);
            var invalidCommon = StatConfig.fromConfig(yaml, null);
            assertEquals(0, invalidCommon.getPerLevelStatGrowth());
            assertEquals(0.10, invalidCommon.getPerLevelCritGrowth());
        }
    }

    @Test
    void legacyProgressionAndCombatReadTheirOwnHpKeys() {
        var legacy = new YamlConfiguration();
        legacy.set("base-stats.hp", 180);
        var combat = new YamlConfiguration();
        combat.set("base-resources.hp", 150);
        combat.set("base-stats.hp", 99);
        assertEquals(180, ProgressionRuleConfig.fromConfig(legacy).baseHp());
        assertEquals(150, StatConfig.fromConfig(combat, null).getBaseResource(ResourceType.HP));
    }

    @Test
    void packagedCombatDefaultsMatchOwnerSignOff() throws Exception {
        try (var stream = getClass().getResourceAsStream("/config/stats.yml")) {
            assertNotNull(stream);
            var cfg = StatConfig.fromConfig(YamlConfiguration.loadConfiguration(
                    new InputStreamReader(stream, StandardCharsets.UTF_8)), null);
            assertEquals(150, cfg.getBaseResource(ResourceType.HP));
            assertEquals(50, cfg.getBaseResource(ResourceType.MP));
            assertEquals(100, cfg.getBaseResource(ResourceType.STA));
            assertEquals(50, cfg.getBaseResource(ResourceType.POISE));
            assertEquals(2, cfg.getPerLevelStatGrowth());
            assertEquals(0.10, cfg.getPerLevelCritGrowth());
            assertEquals(10, cfg.getVitToHp());
            assertEquals(4, cfg.getWisToMp());
            assertEquals(1, cfg.getAgiToSta());
            assertEquals(1.5, cfg.getDefToPoise());
        }
    }
}

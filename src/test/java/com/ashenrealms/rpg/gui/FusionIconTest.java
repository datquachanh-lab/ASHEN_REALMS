package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.items.ItemConfigLoader;
import com.ashenrealms.rpg.items.Tier;
import java.nio.file.Path;
import org.bukkit.Material;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.assertEquals;

class FusionIconTest {
    @Test void usesSourceStoneAndKeepsFallbackForMissingTier() throws java.io.IOException {
        var dir = Path.of("src/main/resources/config");
        var registry = ItemConfigLoader.loadFromPaths(dir.resolve("items.yml"), dir.resolve("runes.yml"));
        assertEquals(Material.QUARTZ, BlacksmithGui.fusionIcon(registry, Tier.T1));
        assertEquals(Material.LAPIS_LAZULI, BlacksmithGui.fusionIcon(registry, Tier.T2));
        assertEquals(Material.EMERALD, BlacksmithGui.fusionIcon(registry, Tier.T3));
        assertEquals(Material.AMETHYST_CLUSTER, BlacksmithGui.fusionIcon(registry, Tier.T4));
        assertEquals(Material.ECHO_SHARD, BlacksmithGui.fusionIcon(registry, Tier.T5));
        assertEquals(Material.NETHERITE_INGOT, BlacksmithGui.fusionIcon(registry, Tier.T6));
        assertEquals(Material.AMETHYST_SHARD, BlacksmithGui.fusionIcon(registry, null));
    }
}

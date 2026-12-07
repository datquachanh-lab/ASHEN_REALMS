package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.items.EquipmentManager;
import com.ashenrealms.rpg.items.EquipmentSlot;
import com.ashenrealms.rpg.items.EquipmentStatProvider;
import com.ashenrealms.rpg.items.ItemConfigLoader;
import com.ashenrealms.rpg.items.ItemInstance;
import com.ashenrealms.rpg.items.ItemRegistry;
import com.ashenrealms.rpg.items.Rarity;
import com.ashenrealms.rpg.items.Tier;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.stats.CharacterStats;
import com.ashenrealms.rpg.stats.ClassModifierRegistry;
import com.ashenrealms.rpg.stats.RaceModifierRegistry;
import com.ashenrealms.rpg.stats.StatConfig;
import com.ashenrealms.rpg.stats.StatManager;
import com.ashenrealms.rpg.stats.StatType;
import org.bukkit.configuration.file.YamlConfiguration;
import org.bukkit.event.inventory.ClickType;
import org.junit.jupiter.api.Test;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.UUID;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * S3 GUI security &amp; non-mutating Stat Preview tests (M3-QA-11).
 */
class BlacksmithGuiSecurityTest {

    @Test
    void blacksmithClickFilterBlocksExploitClicks() {
        assertTrue(BlacksmithGui.isAllowedClick(ClickType.LEFT));
        assertTrue(BlacksmithGui.isAllowedClick(ClickType.RIGHT));

        assertFalse(BlacksmithGui.isAllowedClick(ClickType.SHIFT_LEFT));
        assertFalse(BlacksmithGui.isAllowedClick(ClickType.SHIFT_RIGHT));
        assertFalse(BlacksmithGui.isAllowedClick(ClickType.DOUBLE_CLICK));
        assertFalse(BlacksmithGui.isAllowedClick(ClickType.NUMBER_KEY));
        assertFalse(BlacksmithGui.isAllowedClick(ClickType.SWAP_OFFHAND));
        assertFalse(BlacksmithGui.isAllowedClick(ClickType.DROP));
        assertFalse(BlacksmithGui.isAllowedClick(ClickType.CONTROL_DROP));
        assertFalse(BlacksmithGui.isAllowedClick(ClickType.MIDDLE));
        assertFalse(BlacksmithGui.isAllowedClick(ClickType.CREATIVE));
    }

    @Test
    void blacksmithMapsExactTabAndActionSlots() {
        assertEquals(BlacksmithGui.Tab.CRAFT_T1, BlacksmithGui.getTabForSlot(0).orElseThrow());
        assertEquals(BlacksmithGui.Tab.TIER_UPGRADE, BlacksmithGui.getTabForSlot(1).orElseThrow());
        assertEquals(BlacksmithGui.Tab.REPAIR, BlacksmithGui.getTabForSlot(2).orElseThrow());
        assertEquals(BlacksmithGui.Tab.RUNE_INFUSION, BlacksmithGui.getTabForSlot(3).orElseThrow());
        assertEquals(BlacksmithGui.Tab.STONE_FUSION, BlacksmithGui.getTabForSlot(4).orElseThrow());
        assertEquals(BlacksmithGui.Tab.STAT_PREVIEW, BlacksmithGui.getTabForSlot(5).orElseThrow());

        assertTrue(BlacksmithGui.getTabForSlot(-1).isEmpty());
        assertTrue(BlacksmithGui.getTabForSlot(6).isEmpty());
        assertTrue(BlacksmithGui.getTabForSlot(40).isEmpty());

        assertTrue(BlacksmithGui.isActionSlot(40));
        assertFalse(BlacksmithGui.isActionSlot(0));
    }

    @Test
    void statPreviewDoesNotMutateEquippedLoadoutOrStatCache() throws Exception {
        ItemRegistry itemRegistry;
        StatConfig statConfig;
        RaceModifierRegistry raceMods;
        ClassModifierRegistry classMods;
        try (InputStream items = getClass().getClassLoader().getResourceAsStream("config/items.yml");
             InputStream runes = getClass().getClassLoader().getResourceAsStream("config/runes.yml");
             InputStream stats = getClass().getClassLoader().getResourceAsStream("config/stats.yml");
             InputStream races = getClass().getClassLoader().getResourceAsStream("config/races.yml");
             InputStream classes = getClass().getClassLoader().getResourceAsStream("config/classes.yml")) {
            itemRegistry = ItemConfigLoader.loadFromStreams(items, runes);
            statConfig = StatConfig.fromConfig(YamlConfiguration.loadConfiguration(new InputStreamReader(stats, StandardCharsets.UTF_8)), null);
            raceMods = RaceModifierRegistry.fromConfig(YamlConfiguration.loadConfiguration(new InputStreamReader(races, StandardCharsets.UTF_8)), null);
            classMods = ClassModifierRegistry.fromConfig(YamlConfiguration.loadConfiguration(new InputStreamReader(classes, StandardCharsets.UTF_8)), null);
        }

        EquipmentManager eqManager = new EquipmentManager(itemRegistry);
        StatManager statManager = new StatManager(statConfig, raceMods, classMods);
        statManager.registerProvider(new EquipmentStatProvider(eqManager));

        UUID playerUuid = UUID.randomUUID();
        CharacterData character = CharacterData.createNew(playerUuid, "Previewer", Race.HUMAN, 1, 1000L);
        character.setPlayerClass(PlayerClass.VANGUARD);

        ItemInstance t1Chest = ItemInstance.createNew(
                UUID.randomUUID(), playerUuid, itemRegistry.requireTemplate("armor_ashen_chestplate"), Rarity.COMMON);
        eqManager.equip(character, EquipmentSlot.CHESTPLATE, t1Chest);
        CharacterStats baseline = statManager.recalculate(character, 1L);

        ItemInstance t4Chest = t1Chest.withTier(Tier.T4);
        CharacterStats preview = eqManager.previewEquip(character, EquipmentSlot.CHESTPLATE, t4Chest, statManager);

        assertTrue(preview.getFinal(StatType.DEF) > baseline.getFinal(StatType.DEF));
        assertEquals(Tier.T1, eqManager.getLoadout(playerUuid).get(EquipmentSlot.CHESTPLATE).orElseThrow().tier());
        assertEquals(baseline.getFinal(StatType.DEF), statManager.getStats(playerUuid).orElseThrow().getFinal(StatType.DEF));
    }
}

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

    private EquipmentManager eqManager;
    private StatManager statManager;
    private UUID playerUuid;
    private CharacterData character;
    private ItemInstance t1Chest, sword;

    @org.junit.jupiter.api.BeforeEach
    void setup() throws Exception {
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

        eqManager = new EquipmentManager(itemRegistry);
        statManager = new StatManager(statConfig, raceMods, classMods);
        statManager.registerProvider(new EquipmentStatProvider(eqManager));

        playerUuid = UUID.randomUUID();
        character = CharacterData.createNew(playerUuid, "Previewer", Race.HUMAN, 1, 1000L);
        character.setPlayerClass(PlayerClass.VANGUARD);

        t1Chest = ItemInstance.createNew(
                UUID.randomUUID(), playerUuid, itemRegistry.requireTemplate("armor_ashen_chestplate"), Rarity.COMMON);
        sword = ItemInstance.createNew(UUID.randomUUID(), playerUuid,
                itemRegistry.requireTemplate("wpn_vanguard_greatsword"), Rarity.COMMON);
    }

    private final BlacksmithGui.SessionState state = new BlacksmithGui.SessionState();

    private ItemInstance resolve(ItemInstance weapon) {
        return state.resolve(playerUuid, java.util.Map.of(EquipmentSlot.CHESTPLATE, t1Chest, EquipmentSlot.WEAPON, weapon));
    }

    private void select(ItemInstance item) {
        BlacksmithGui.applyContentSelection(state, BlacksmithGui.SessionState.token(item));
    }

    @Test
    void neverSelectsFirstOrParsesMalformedAction() {
        assertEquals(null, resolve(sword));
        BlacksmithGui.applyContentSelection(state, "item:invalid");
        assertEquals(null, resolve(sword));
        select(sword);
        assertEquals(sword, resolve(sword));
        assertEquals(null, state.resolve(playerUuid, java.util.Map.of(EquipmentSlot.CHESTPLATE, t1Chest)));
        assertEquals(null, resolve(sword));
    }

    @Test
    void revisionOrTabChangeInvalidatesSelection() {
        select(sword);
        assertEquals(null, resolve(sword.withNextRevision()));
        assertEquals(null, resolve(sword));
        select(t1Chest);
        state.setActiveTab(BlacksmithGui.Tab.REPAIR);
        assertEquals(null, resolve(sword));
    }

    @Test
    void checksOwnerAndGenerationEvenWithMatchingToken() {
        select(sword);
        assertEquals(null, resolve(sword.withOwner(UUID.randomUUID())));
        ItemInstance other = new ItemInstance(sword.instanceId(), playerUuid, sword.templateId(), sword.rarity(),
                sword.tier(), sword.durability(), sword.revision(), 0, sword.sockets(), 2);
        select(other);
        assertEquals(null, resolve(other));
    }

    @Test
    void weaponDeltaMatchesRealReplacementAndPreservesCache() {
        eqManager.equip(character, EquipmentSlot.WEAPON, sword);
        CharacterStats base = statManager.recalculate(character, 1L);
        var lines = BlacksmithGui.compareTier(character, sword, eqManager, statManager);
        assertTrue(lines.contains("Sức mạnh vũ khí  18.00 → 20.70"), lines.toString());
        assertEquals(sword, eqManager.getLoadout(playerUuid).weapon().orElseThrow());
        assertEquals(base, statManager.getStats(playerUuid).orElseThrow());
        eqManager.equip(character, EquipmentSlot.WEAPON, sword.withTier(Tier.T2));
        CharacterStats actual = statManager.recalculate(character, 2L);
        assertTrue(lines.contains(String.format(java.util.Locale.ROOT, "STR  %.2f → %.2f",
                base.getFinal(StatType.STR), actual.getFinal(StatType.STR))), lines.toString());
    }

    @Test
    void disabledWeaponDoesNotLeakIntoArmorPreview() {
        eqManager.equip(character, EquipmentSlot.CHESTPLATE, t1Chest);
        var before = BlacksmithGui.compareTier(character, t1Chest, eqManager, statManager);
        assertTrue(before.stream().anyMatch(s -> s.startsWith("DEF ")));
        eqManager.equip(character, EquipmentSlot.WEAPON, sword);
        eqManager.bindWeaponGate((item, epoch) -> false);
        assertEquals(before, BlacksmithGui.compareTier(character, t1Chest, eqManager, statManager));
        assertTrue(BlacksmithGui.compareTier(character, sword, eqManager, statManager).getFirst().contains("chưa có hiệu lực"));
    }

    @Test
    void maxTierHasNoFictitiousUpgrade() {
        ItemInstance max = sword.withTier(Tier.T7);
        eqManager.equip(character, EquipmentSlot.WEAPON, max);
        assertEquals(java.util.List.of("Đã đạt bậc tối đa T7."), BlacksmithGui.compareTier(character, max, eqManager, statManager));
    }

    @Test
    void statPreviewDoesNotMutateEquippedLoadoutOrStatCache() throws Exception {
        eqManager.equip(character, EquipmentSlot.CHESTPLATE, t1Chest);
        CharacterStats baseline = statManager.recalculate(character, 1L);

        ItemInstance t4Chest = t1Chest.withTier(Tier.T4);
        CharacterStats preview = eqManager.previewEquip(character, EquipmentSlot.CHESTPLATE, t4Chest, statManager);

        assertTrue(preview.getFinal(StatType.DEF) > baseline.getFinal(StatType.DEF));
        assertEquals(Tier.T1, eqManager.getLoadout(playerUuid).get(EquipmentSlot.CHESTPLATE).orElseThrow().tier());
        assertEquals(baseline.getFinal(StatType.DEF), statManager.getStats(playerUuid).orElseThrow().getFinal(StatType.DEF));
    }
}

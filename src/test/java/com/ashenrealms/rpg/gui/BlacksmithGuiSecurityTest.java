package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.crafting.TransactionCoordinator.TxStatus;
import com.ashenrealms.rpg.crafting.TransactionCoordinator.TxOutcome;
import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.items.EquipmentManager;
import com.ashenrealms.rpg.items.EquipmentSlot;
import com.ashenrealms.rpg.items.EquipmentStatProvider;
import com.ashenrealms.rpg.items.ItemConfigLoader;
import com.ashenrealms.rpg.items.ItemInstance;
import com.ashenrealms.rpg.items.ItemRegistry;
import com.ashenrealms.rpg.items.Rarity;
import com.ashenrealms.rpg.items.WeaponCustody;
import com.ashenrealms.rpg.items.SocketState;
import com.ashenrealms.rpg.database.DeathDurability;
import com.ashenrealms.rpg.items.Tier;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.resources.ResourceType;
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
import static org.junit.jupiter.api.Assertions.assertNotNull;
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

    private WeaponCustody physical(ItemInstance item,int slot) {
        return new WeaponCustody(playerUuid,1,12,slot,item.instanceId(),item.templateId(),item.revision());
    }

    private String tooltip(GearSheet sheet, EquipmentSlot slot) {
        return sheet.cards().stream().filter(c->c.slot()==slot).findFirst().orElseThrow().label().lore()
                .stream().map(line->((net.kyori.adventure.text.TextComponent)line).content())
                .collect(java.util.stream.Collectors.joining("\n"));
    }

    @Test void gearHasSevenDistinctCellsAndReadsFullSetWithoutMutation() {
        character.withIdentity(1,null);
        var proofs=new java.util.EnumMap<EquipmentSlot,WeaponCustody>(EquipmentSlot.class);
        var indexes=new java.util.HashSet<Integer>();
        for (var id:java.util.List.of("wpn_vanguard_greatsword","armor_ashen_helmet","armor_ashen_chestplate",
                "armor_ashen_leggings","armor_ashen_boots","acc_ashen_ring","acc_ashen_amulet")) {
            var template=eqManager.getRegistry().requireTemplate(id);
            var slot=template.slot();
            int index=PlayerJournal.GearCell.valueOf(slot.name()).index;
            assertTrue(indexes.add(index) && index>8 && index<45 && index!=29);
            var item=ItemInstance.createNew(UUID.randomUUID(),playerUuid,template,Rarity.COMMON).issuedFor(1);
            eqManager.equip(character,slot,item);
            proofs.put(slot,physical(item,slot.isWeapon()?0:DeathDurability.Armor.index(slot)));
        }
        var before=eqManager.getLoadout(playerUuid);
        var stats=statManager.calculateSnapshotOnly(character);
        var sheet=GearSheet.read(character,eqManager,stats,12,proofs).orElseThrow();
        assertEquals(7,sheet.cards().size());
        assertTrue(sheet.cards().stream().allMatch(c->c.label()!=null));
        for (var card:sheet.cards()) {
            assertEquals(before.get(card.slot()).orElseThrow().tier(),card.tier());
            assertEquals(card.slot(),card.template().slot());
            assertNotNull(WeaponArt.key(character.getRace(),character.getPlayerClass(),card.template().templateId(),card.tier()));
        }
        assertTrue(sheet.set().getFirst().endsWith("6/6"));
        assertTrue(tooltip(sheet,EquipmentSlot.WEAPON).contains("Sức mạnh vũ khí: 18"));
        assertEquals(before,eqManager.getLoadout(playerUuid));
        proofs.remove(EquipmentSlot.AMULET);
        assertTrue(GearSheet.read(character,eqManager,stats,12,proofs).isEmpty());
    }

    @Test void gearRejectsStaleModifiersAndWrongProof() {
        character.withIdentity(1,null);
        var stale=statManager.calculateSnapshotOnly(character);
        var item=t1Chest.issuedFor(1);
        var slot=EquipmentSlot.CHESTPLATE;
        eqManager.equip(character,slot,item);
        var stats=statManager.calculateSnapshotOnly(character);
        var valid=java.util.Map.of(slot,physical(item,38));
        assertTrue(GearSheet.read(character,eqManager,stale,12,valid).isEmpty());
        assertTrue(GearSheet.read(character,eqManager,stats,13,valid).isEmpty());
        for (var bad:java.util.List.of(physical(item,37),physical(item.withRevision(1),38),
                new WeaponCustody(playerUuid,2,12,38,item.instanceId(),item.templateId(),0),
                new WeaponCustody(UUID.randomUUID(),1,12,38,item.instanceId(),item.templateId(),0))) {
            assertTrue(GearSheet.read(character,eqManager,stats,12,java.util.Map.of(slot,bad)).isEmpty());
        }
    }

    @Test void brokenArmorDoesNotCountOrShowAnActiveRune() {
        character.withIdentity(1,null);
        var slot=EquipmentSlot.CHESTPLATE;
        var item=t1Chest.issuedFor(1).withSockets(new SocketState(2,1,java.util.List.of("rune_ruby:2")));
        eqManager.equip(character,slot,item);
        var sheet=GearSheet.read(character,eqManager,statManager.calculateSnapshotOnly(character),12,
                java.util.Map.of(slot,physical(item,38))).orElseThrow();
        var text=tooltip(sheet,slot);
        assertTrue(text.contains("RUBY Lv.2") && text.contains("STR +8"));
        assertTrue(text.contains("Ô trống 1 • Khóa 0") && text.contains("Ô hỏng: 1"));
        var broken=item.withDurability(new com.ashenrealms.rpg.items.DurabilityState(0,item.durability().max())).withNextRevision();
        eqManager.syncUpdatedItemInLoadout(playerUuid,broken);
        var off=GearSheet.read(character,eqManager,statManager.calculateSnapshotOnly(character),12,
                java.util.Map.of(slot,physical(broken,38))).orElseThrow();
        assertTrue(off.set().isEmpty());
        assertTrue(tooltip(off,slot).contains("RUBY Lv.2 • Tắt"));
        assertFalse(tooltip(off,slot).contains("STR +8"));
    }

    @Test void savedWeaponWithoutCustodyHasNoGearBonusOrCard() {
        character.withIdentity(1,null);
        eqManager.equip(character,EquipmentSlot.WEAPON,sword.issuedFor(1));
        eqManager.bindWeaponGate((item,epoch)->false);
        var sheet=GearSheet.read(character,eqManager,statManager.calculateSnapshotOnly(character),12,
                java.util.Map.of()).orElseThrow();
        assertEquals(7,sheet.cards().size());
        assertTrue(sheet.cards().stream().allMatch(c->c.label()==null));
        assertTrue(eqManager.getLoadout(playerUuid).weapon().isPresent());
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
    void profileShowsOnlyAppliedBonusesAndRejectsOldSnapshots() {
        var empty = statManager.calculateSnapshotOnly(character);
        assertTrue(ProfileSet.lines(character,eqManager,empty).isEmpty());
        eqManager.equip(character, EquipmentSlot.CHESTPLATE, t1Chest);
        var one = statManager.calculateSnapshotOnly(character);
        assertTrue(ProfileSet.lines(character,eqManager,one).getFirst().endsWith("1/6"));
        var helm = eqManager.getRegistry().requireTemplate("armor_ashen_helmet");
        var item = ItemInstance.createNew(UUID.randomUUID(), playerUuid, helm, Rarity.COMMON);
        eqManager.equip(character, EquipmentSlot.HELMET, item);
        assertTrue(ProfileSet.lines(character,eqManager,one).isEmpty());
        var two = statManager.calculateSnapshotOnly(character);
        var before = eqManager.getLoadout(playerUuid);
        var live = ProfileSet.lines(character,eqManager,two);
        assertTrue(live.get(1).startsWith("2 món đang dùng"));
        assertNotNull(ProfileSet.summary(live).hoverEvent());
        assertEquals(before,eqManager.getLoadout(playerUuid));
        var broken = item.withDurability(item.durability().withDamage(item.durability().current()));
        assertTrue(broken.isBroken());
        eqManager.syncUpdatedItemInLoadout(playerUuid,broken);
        assertTrue(ProfileSet.lines(character,eqManager,two).isEmpty());
        assertTrue(ProfileSet.lines(character,eqManager,statManager.calculateSnapshotOnly(character))
                .get(1).startsWith("2 món chưa đủ"));
    }

    @Test
    void profilePortraitOnlyUsesTheTwoLeftColumnsOfTheUpperInventory() {
        for (int n=-1;n<91;n++) assertEquals(java.util.Set.of(0,1,9,10,18,19,27,28,36,37,45,46).contains(n),
                ProfileSet.portrait(n));
    }

    @Test
    void setThresholdsFollowEffectivePiecesEvenWithMaxTierWeapon() {
        eqManager.equip(character, EquipmentSlot.WEAPON, sword.withTier(Tier.T7));
        assertTrue(BlacksmithGui.setPreview(character, eqManager).isEmpty());
        int count = 0;
        for (var id : java.util.List.of("armor_ashen_helmet", "armor_ashen_chestplate", "armor_ashen_leggings",
                "armor_ashen_boots", "acc_ashen_ring", "acc_ashen_amulet")) {
            var template = eqManager.getRegistry().requireTemplate(id);
            var piece = ItemInstance.createNew(UUID.randomUUID(), playerUuid, template, Rarity.COMMON);
            eqManager.equip(character, template.slot(), piece);
            var lines = BlacksmithGui.setPreview(character, eqManager);
            assertEquals("Ashen Sentinel Set • " + (++count) + "/6", lines.getFirst());
            for (int n : java.util.List.of(2, 4, 6))
                assertTrue(lines.get(n / 2).startsWith(n + " món " + (count >= n ? "đang dùng" : "chưa đủ")));
            assertTrue(lines.get(1).contains("DEF +8"));
            assertTrue(lines.get(2).contains("STR +6"));
            assertTrue(lines.get(3).contains("VIT +12"));
            assertEquals(lines,ProfileSet.lines(character,eqManager,statManager.calculateSnapshotOnly(character)));
        }
    }

    @Test
    void sentinelStatsTrackWeaponSwapsAndBrokenAmuletWithoutStacking() {
        for (var id : java.util.List.of("armor_ashen_helmet", "armor_ashen_chestplate", "armor_ashen_leggings",
                "armor_ashen_boots", "acc_ashen_ring", "acc_ashen_amulet")) {
            var t = eqManager.getRegistry().requireTemplate(id);
            eqManager.equip(character, t.slot(), ItemInstance.createNew(UUID.randomUUID(), playerUuid, t, Rarity.COMMON));
        }
        // Independent level-one Human Vanguard expectations for the configured common T1 set.
        var scales = java.util.Map.of(Tier.T1, 1.00, Tier.T4, 1.52, Tier.T7, 2.35);
        for (var tier : java.util.List.of(Tier.T1, Tier.T4, Tier.T7)) {
            assertSentinelStats(0, true);
            var equipped = sword.withTier(tier);
            eqManager.equip(character, EquipmentSlot.WEAPON, equipped);
            assertSentinelStats(scales.get(tier), true);
            BlacksmithGui.compareTier(character, equipped, eqManager, statManager);
            assertSentinelStats(scales.get(tier), true);
            eqManager.unequip(playerUuid, EquipmentSlot.WEAPON);
        }
        var amulet = eqManager.getLoadout(playerUuid).get(EquipmentSlot.AMULET).orElseThrow();
        eqManager.syncUpdatedItemInLoadout(playerUuid, amulet.withDurability(amulet.durability().withDamage(100)));
        assertSentinelStats(0, false);
        eqManager.syncUpdatedItemInLoadout(playerUuid, amulet);
        assertSentinelStats(0, true);
    }

    private void assertSentinelStats(double weaponScale, boolean amulet) {
        var stats = statManager.calculateSnapshotOnly(character);
        double vit = (25 + (amulet ? 12 : 0) + 3 * weaponScale) * 1.15;
        double def = 47 * 1.23;
        assertEquals((22 + 6 * weaponScale) * 1.12, stats.getFinal(StatType.STR), 1e-6);
        assertEquals(vit, stats.getFinal(StatType.VIT), 1e-6);
        assertEquals(def, stats.getFinal(StatType.DEF), 1e-6);
        assertEquals((amulet ? 20 : 16) * 1.03, stats.getFinal(StatType.RES), 1e-6);
        assertEquals((amulet ? 12.5 : 7.5) * 1.03, stats.getFinal(StatType.CRIT), 1e-6);
        assertEquals((165 + 10 * vit) * 1.10, stats.getMaxResource(ResourceType.HP), 1e-6);
        assertEquals(amulet ? 102 : 90, stats.getMaxResource(ResourceType.MP), 1e-6);
        assertEquals(126, stats.getMaxResource(ResourceType.STA), 1e-6);
        assertEquals((65 + 1.5 * def) * 1.20, stats.getMaxResource(ResourceType.POISE), 1e-6);
        var lines = BlacksmithGui.setPreview(character, eqManager);
        assertTrue(lines.get(3).startsWith(amulet ? "6 món đang dùng" : "6 món chưa đủ"));
    }

    @Test
    void brokenPieceCannotActivateSetPreview() {
        eqManager.equip(character, EquipmentSlot.CHESTPLATE, t1Chest);
        var helm = ItemInstance.createNew(UUID.randomUUID(), playerUuid,
                eqManager.getRegistry().requireTemplate("armor_ashen_helmet"), Rarity.COMMON);
        eqManager.equip(character, EquipmentSlot.HELMET, helm);
        eqManager.syncUpdatedItemInLoadout(playerUuid, helm.withDurability(helm.durability().withDamage(120)));
        var lines = BlacksmithGui.setPreview(character, eqManager);
        assertTrue(lines.getFirst().endsWith("1/6"));
        assertTrue(lines.get(1).startsWith("2 món chưa đủ"));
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

    private TxOutcome outcome(TxStatus status, ItemInstance item) {
        return new TxOutcome(UUID.randomUUID(), status, null, null, item, "Committed and delivered");
    }

    @Test
    void onlyFreshDeliveryCanReportSuccess() {
        for (var status : TxStatus.values()) {
            var result = outcome(status, sword.withTier(Tier.T2).withNextRevision());
            var feedback = SmithFeedback.describe(result.txId(), "TIER_UPGRADE", sword.templateId(), sword, result);
            assertEquals(status == TxStatus.COMMITTED_DELIVERED, feedback.success(), status.toString());
            assertFalse(feedback.message().contains("Committed"));
            if (status == TxStatus.DATABASE_ERROR) assertTrue(feedback.message().contains("Đừng bấm lại"));
        }
    }

    @Test
    void conflictingCallbacksCannotReportUpgrade() {
        ItemInstance next = sword.withTier(Tier.T2).withNextRevision();
        var good = outcome(TxStatus.COMMITTED_DELIVERED, next);
        assertFalse(SmithFeedback.describe(UUID.randomUUID(), "TIER_UPGRADE", "", sword, good).success());
        for (var wrong : java.util.List.of(next.withOwner(UUID.randomUUID()), next.withNextRevision(), next.withTier(Tier.T3))) {
            var result = outcome(TxStatus.COMMITTED_DELIVERED, wrong);
            assertTrue(SmithFeedback.describe(result.txId(), "TIER_UPGRADE", "", sword, result)
                    .message().contains("đối soát"));
        }
    }

    @Test
    void failedRuneCanLeaveSocketIntact() {
        ItemInstance open = sword.withSockets(sword.sockets().withUnlockedSocket());
        var miss = outcome(TxStatus.COMMITTED_DELIVERED, open.withNextRevision());
        var feedback = SmithFeedback.describe(miss.txId(), "INFUSE_RUNE", "rune_ruby", open, miss);
        assertFalse(feedback.success());
        assertTrue(feedback.message().contains("còn nguyên"));
        var other = outcome(TxStatus.COMMITTED_DELIVERED,
                open.withSockets(open.sockets().withSocketedRune("rune_topaz")).withNextRevision());
        assertFalse(SmithFeedback.describe(other.txId(), "INFUSE_RUNE", "rune_ruby", open, other).success());
    }

    @Test
    void oddsAreNotTruncatedAndRuneSelectionCannotLeakAcrossItems() {
        assertEquals("29%", SmithFeedback.percent(.29));
        assertEquals("0.25%", SmithFeedback.percent(.0025));
        select(sword);
        BlacksmithGui.applyContentSelection(state, "rune:rune_ruby");
        assertEquals("rune_ruby", state.selectedRuneId());
        select(t1Chest);
        assertEquals(null, state.selectedRuneId());
        BlacksmithGui.applyContentSelection(state, "rune:rune_topaz");
        state.setActiveTab(BlacksmithGui.Tab.REPAIR);
        assertEquals(null, state.selectedRuneId());
    }

    @Test
    void staleResultCannotRefreshClosedReopenedOrChangedMenu() {
        UUID first = UUID.randomUUID(), second = UUID.randomUUID();
        state.beginAction(first);
        assertFalse(state.acceptFeedback(null, first));
        assertFalse(state.acceptFeedback(new BlacksmithGui.SessionState(), first));
        state.beginAction(second);
        assertFalse(state.acceptFeedback(state, first));
        assertTrue(state.acceptFeedback(state, second));
        assertFalse(state.acceptFeedback(state, second));
        state.beginAction(first);
        select(sword);
        assertFalse(state.acceptFeedback(state, first));
        state.beginAction(second);
        state.setActiveTab(BlacksmithGui.Tab.REPAIR);
        assertFalse(state.acceptFeedback(state, second));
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

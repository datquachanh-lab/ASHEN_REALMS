package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.character.CharacterManager;
import com.ashenrealms.rpg.character.ProgressionRuleConfig;
import com.ashenrealms.rpg.character.SelectionResult;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.crafting.CraftingConfigLoader;
import com.ashenrealms.rpg.crafting.CraftingRecipe;
import com.ashenrealms.rpg.crafting.CraftingRecipeRegistry;
import com.ashenrealms.rpg.crafting.DualMaterialCraftingEngine;
import com.ashenrealms.rpg.crafting.EnhancementConfig;
import com.ashenrealms.rpg.crafting.EquipmentRepairService;
import com.ashenrealms.rpg.crafting.RuneInfusionService;
import com.ashenrealms.rpg.crafting.StoneFusionEngine;
import com.ashenrealms.rpg.crafting.TierUpgradeEngine;
import com.ashenrealms.rpg.crafting.TransactionCoordinator;
import com.ashenrealms.rpg.database.CharacterRepository;
import com.ashenrealms.rpg.database.DatabaseManager;
import com.ashenrealms.rpg.database.EquipmentRepository;
import com.ashenrealms.rpg.database.ItemInstanceRepository;
import com.ashenrealms.rpg.database.ItemTransactionLedger;
import com.ashenrealms.rpg.database.MaterialWalletRepository;
import com.ashenrealms.rpg.database.PityRepository;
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
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.time.Clock;
import java.time.Instant;
import java.time.ZoneOffset;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.logging.Logger;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * Phase 6 Adapter &amp; End-to-End 6-Tab Blacksmith Integration Regression Suite.
 */
class BlacksmithGuiIntegrationTest {

    private static final Clock FIXED_CLOCK = Clock.fixed(Instant.parse("2026-12-06T08:30:00Z"), ZoneOffset.UTC);

    @TempDir
    Path tempDir;

    private DatabaseManager db;
    private CharacterManager charManager;
    private ItemInstanceRepository itemRepo;
    private EquipmentRepository equipmentRepo;
    private MaterialWalletRepository walletRepo;
    private ItemTransactionLedger ledger;
    private PityRepository pityRepo;
    private ItemRegistry itemRegistry;
    private CraftingRecipeRegistry recipeRegistry;
    private EnhancementConfig enhancementConfig;
    private EquipmentManager equipmentManager;
    private StatManager statManager;
    private TransactionCoordinator coordinator;

    @BeforeEach
    void setUp() throws Exception {
        Logger logger = Logger.getLogger("blacksmith-gui-int");
        logger.setUseParentHandlers(false);
        db = new DatabaseManager(tempDir.resolve("gui_int.db").toFile(), DatabaseManager.m3Migrations(), logger);
        db.initialize();

        CharacterRepository charRepo = new CharacterRepository(FIXED_CLOCK);
        charManager = CharacterManager.open(db, charRepo, ProgressionRuleConfig.defaults(), logger, tempDir.resolve("char_rec"));
        itemRepo = new ItemInstanceRepository();
        equipmentRepo = new EquipmentRepository();
        walletRepo = new MaterialWalletRepository(FIXED_CLOCK);
        ledger = new ItemTransactionLedger(FIXED_CLOCK);
        pityRepo = new PityRepository(FIXED_CLOCK);

        try (InputStream items = getClass().getClassLoader().getResourceAsStream("config/items.yml");
             InputStream runes = getClass().getClassLoader().getResourceAsStream("config/runes.yml");
             InputStream recipes = getClass().getClassLoader().getResourceAsStream("config/recipes.yml");
             InputStream enh = getClass().getClassLoader().getResourceAsStream("config/enhancement.yml")) {
            itemRegistry = ItemConfigLoader.loadFromStreams(items, runes);
            recipeRegistry = CraftingConfigLoader.loadRecipes(recipes);
            enhancementConfig = CraftingConfigLoader.loadEnhancement(enh);
        }

        equipmentManager = new EquipmentManager(itemRegistry);
        statManager = new StatManager(
                StatConfig.defaults(),
                RaceModifierRegistry.blueprintDefaults(),
                ClassModifierRegistry.blueprintDefaults()
        );
        statManager.registerProvider(new EquipmentStatProvider(equipmentManager));
        coordinator = new TransactionCoordinator(
                db, charManager, charRepo, itemRepo, walletRepo, ledger, pityRepo, equipmentManager, statManager, FIXED_CLOCK);
    }

    @org.junit.jupiter.params.ParameterizedTest
    @org.junit.jupiter.params.provider.CsvSource({
            "VANGUARD,wpn_vanguard_greatsword,4,150,0",
            "ARCANIST,wpn_arcanist_staff,3,160,10",
            "RANGER,wpn_ranger_longbow,3,155,5",
            "WARDEN,wpn_warden_tower_mace,3,165,15"
    })
    void valtheraWeaponUsesActualClassAndFloor(PlayerClass role, String expected, int shards, int price, int shortage) {
        var recipe = BlacksmithGui.starter(role, itemRegistry, recipeRegistry).orElseThrow();
        assertEquals(expected, recipe.templateId());
        assertEquals("mat_floor_01", recipe.materialAId());
        assertEquals(shards, recipe.materialAAmount());
        assertEquals("mat_floor_02", recipe.materialBId());
        assertEquals(2, recipe.materialBAmount());
        assertEquals(price, recipe.goldCost());
        assertEquals("Vàng 150/" + price + " • " + (shortage == 0 ? "đủ" : "thiếu " + shortage),
                BlacksmithGui.costLine("Vàng", 150, recipe.goldCost()));
        var weapon = itemRegistry.requireTemplate(expected);
        assertEquals("Dành cho " + role.getDisplayName(), BlacksmithGui.equipmentRestriction(weapon, role));
        for (var other : PlayerClass.values()) if (role != other)
            assertTrue(BlacksmithGui.equipmentRestriction(weapon, other).startsWith("Khác lớp"));
    }

    @Test
    void noSuggestionForUnassignedOrHigherFloorOrAmbiguousRecipe() {
        assertTrue(BlacksmithGui.starter(null, itemRegistry, recipeRegistry).isEmpty());
        var sword = recipeRegistry.findByTemplateId("wpn_vanguard_greatsword").orElseThrow();
        var other = recipeRegistry.getRecipes().values().stream().filter(r -> !r.equals(sword)).toList();
        assertTrue(BlacksmithGui.starter(PlayerClass.VANGUARD, itemRegistry, new CraftingRecipeRegistry(other)).isEmpty());
        var duplicate = new CraftingRecipe("duplicate", sword.templateId(), sword.tier(), sword.rarity(),
                sword.materialAId(), 1, sword.materialBId(), 1, 10);
        assertTrue(BlacksmithGui.starter(PlayerClass.VANGUARD, itemRegistry,
                new CraftingRecipeRegistry(List.of(sword, duplicate))).isEmpty());
    }

    @org.junit.jupiter.params.ParameterizedTest
    @org.junit.jupiter.params.provider.CsvSource({
            "VANGUARD,Greatsword,150,150,đủ",
            "ARCANIST,Staff,150,160,thiếu 10",
            "RANGER,Longbow,150,155,thiếu 5",
            "WARDEN,Tower Mace,150,165,thiếu 15",
            "WARDEN,Tower Mace,0,165,thiếu 165",
            "RANGER,Longbow,180,155,đủ"
    })
    void classPreviewShowsOnlyGoldCoverage(PlayerClass role, String weapon, long gold, long price, String outcome) {
        var lines = BlacksmithGui.classPreview(role, gold, itemRegistry, recipeRegistry);
        assertEquals(2, lines.size());
        assertEquals("Rèn Ashen " + weapon + " [T1]",
                ((net.kyori.adventure.text.TextComponent) lines.getFirst()).content());
        assertEquals("Vàng " + gold + "/" + price + " • " + outcome,
                ((net.kyori.adventure.text.TextComponent) lines.getLast()).content());
        assertEquals(gold < price ? net.kyori.adventure.text.format.NamedTextColor.YELLOW
                : net.kyori.adventure.text.format.NamedTextColor.WHITE, lines.getLast().color());
    }

    @Test
    void classPreviewOmitsUnavailableRecipe() {
        var recipes = recipeRegistry.getRecipes().values().stream()
                .filter(r -> !r.templateId().equals("wpn_ranger_longbow")).toList();
        assertTrue(BlacksmithGui.classPreview(PlayerClass.RANGER, 150, itemRegistry,
                new CraftingRecipeRegistry(recipes)).isEmpty());
    }

    @AfterEach
    void tearDown() {
        if (db != null) {
            db.shutdown();
        }
    }

    @Test
    void craftTabHasCapacityForAll18RecipesAndSessionStatePreservesSelectionAcrossTabs() {
        assertTrue(BlacksmithGui.contentSlotCount() >= recipeRegistry.getRecipes().size(),
                "CONTENT_SLOTS must fit all " + recipeRegistry.getRecipes().size() + " recipes");
        assertTrue(BlacksmithGui.isAllowedClick(ClickType.LEFT));
        assertTrue(BlacksmithGui.isAllowedClick(ClickType.RIGHT));
        assertFalse(BlacksmithGui.isAllowedClick(ClickType.SHIFT_LEFT));

        BlacksmithGui.SessionState state = new BlacksmithGui.SessionState();
        state.setSelectedRecipeId("recipe_wpn_vanguard_greatsword");
        state.setActiveTab(BlacksmithGui.Tab.TIER_UPGRADE);
        assertEquals("recipe_wpn_vanguard_greatsword", state.selectedRecipeId());
        assertEquals(BlacksmithGui.Tab.TIER_UPGRADE, state.activeTab());
    }

    @Test
    void endToEndSixTabsCraftUpgradeRepairRuneFusionAndPreview() throws Exception {
        UUID player = UUID.nameUUIDFromBytes("AshenTester1-GUI".getBytes(StandardCharsets.UTF_8));
        assertTrue(charManager.loadPlayer(player, "AshenTester1").get(5, TimeUnit.SECONDS).isEmpty());
        assertEquals(SelectionResult.SUCCESS, charManager.selectRace(player, "AshenTester1", Race.DRAKARI).get(5, TimeUnit.SECONDS));
        assertTrue(charManager.setTutorialCompleted(player, true).get(5, TimeUnit.SECONDS));
        assertEquals(SelectionResult.SUCCESS, charManager.selectClass(player, PlayerClass.VANGUARD).get(5, TimeUnit.SECONDS));
        assertEquals(CharacterManager.GoldMutationStatus.SUCCESS,
                charManager.creditGoldAsync(player, 10_000_000L).get(5, TimeUnit.SECONDS).status());
        db.executeSyncWithTimeout(conn -> {
            walletRepo.credit(conn, player, "mat_floor_01", 1000L);
            walletRepo.credit(conn, player, "mat_floor_02", 1000L);
            walletRepo.credit(conn, player, "stone_t1", 1000L);
            walletRepo.credit(conn, player, "rune_ruby", 10L);
            return null;
        }, 2000L);

        // 1. CRAFT_T1 -> 1 ItemInstance, Material A/B debited, Gold debited, 1 delivery
        DualMaterialCraftingEngine craftEngine = new DualMaterialCraftingEngine(coordinator, itemRegistry, recipeRegistry);
        CraftingRecipe recipe = recipeRegistry.getRecipes().get("recipe_wpn_vanguard_greatsword");
        AtomicInteger deliveries = new AtomicInteger();
        UUID craftTx = UUID.randomUUID();
        var craftOut = craftEngine.craft(craftTx, player, recipe.id(), Tier.T1, (owner, rec) -> {
            deliveries.incrementAndGet();
            return true;
        }).get(5, TimeUnit.SECONDS);
        assertEquals(TransactionCoordinator.TxStatus.COMMITTED_DELIVERED, craftOut.status());
        assertEquals(1, deliveries.get());
        assertEquals(10_000_000L - recipe.goldCost(), charManager.getCached(player).orElseThrow().getGold());
        assertEquals(1000L - recipe.materialAAmount(), db.executeSyncWithTimeout(
                conn -> walletRepo.getBalance(conn, player, "mat_floor_01"), 2000L).longValue());
        assertEquals(1000L - recipe.materialBAmount(), db.executeSyncWithTimeout(
                conn -> walletRepo.getBalance(conn, player, "mat_floor_02"), 2000L).longValue());

        // Duplicate replay of same txId must NOT create a second item or debit again
        var replayOut = craftEngine.craft(craftTx, player, recipe.id(), Tier.T1, (owner, rec) -> {
            deliveries.incrementAndGet();
            return true;
        }).get(5, TimeUnit.SECONDS);
        assertEquals(TransactionCoordinator.TxStatus.IDEMPOTENT_REPLAY, replayOut.status());
        assertEquals(1, deliveries.get());

        List<ItemInstance> owned = db.executeSyncWithTimeout(conn -> itemRepo.findByOwner(conn, player), 2000L);
        assertEquals(1, owned.size());
        ItemInstance crafted = owned.get(0);

        // 2. STAT_PREVIEW (non-mutating)
        CharacterData data = charManager.getCached(player).orElseThrow();
        CharacterStats baseStats = statManager.calculateSnapshotOnly(data);
        CharacterStats previewStats = equipmentManager.previewEquip(data, EquipmentSlot.WEAPON, crafted, statManager);
        assertTrue(previewStats.getFinal(StatType.STR) > baseStats.getFinal(StatType.STR));
        assertTrue(equipmentManager.getLoadout(player).isEmpty(), "Stat preview must not mutate equipped loadout");

        // Equip crafted item for Tier Upgrade / Repair / Rune tests
        db.executeSyncWithTimeout(conn -> {
            equipmentRepo.equip(conn, player, EquipmentSlot.WEAPON, crafted.instanceId());
            return null;
        }, 2000L);
        equipmentManager.equip(data, EquipmentSlot.WEAPON, crafted);

        // 3. TIER_UPGRADE (deterministic 100% roll)
        TierUpgradeEngine upgradeEngine = new TierUpgradeEngine(coordinator, itemRegistry, enhancementConfig, () -> 0.0);
        var upgOut = upgradeEngine.upgrade(UUID.randomUUID(), player, crafted.instanceId(), crafted.revision())
                .get(5, TimeUnit.SECONDS);
        assertEquals(TransactionCoordinator.TxStatus.COMMITTED_DELIVERED, upgOut.status());
        ItemInstance t2Item = db.executeSyncWithTimeout(
                conn -> itemRepo.findById(conn, crafted.instanceId()).orElseThrow(), 2000L);
        assertEquals(Tier.T2, t2Item.tier());
        assertNotEquals(crafted.revision(), t2Item.revision());

        // 4. RUNE_INFUSION (unlock socket -> infuse rune_ruby)
        RuneInfusionService runeService = new RuneInfusionService(coordinator, itemRegistry, enhancementConfig, () -> 0.0);
        var unlockOut = runeService.unlockSocket(UUID.randomUUID(), player, t2Item.instanceId(), t2Item.revision())
                .get(5, TimeUnit.SECONDS);
        assertEquals(TransactionCoordinator.TxStatus.COMMITTED_DELIVERED, unlockOut.status());
        ItemInstance unlocked = db.executeSyncWithTimeout(
                conn -> itemRepo.findById(conn, t2Item.instanceId()).orElseThrow(), 2000L);
        var infuseOut = runeService.infuseRune(UUID.randomUUID(), player, unlocked.instanceId(), unlocked.revision(), "rune_ruby")
                .get(5, TimeUnit.SECONDS);
        assertEquals(TransactionCoordinator.TxStatus.COMMITTED_DELIVERED, infuseOut.status());
        ItemInstance infused = db.executeSyncWithTimeout(
                conn -> itemRepo.findById(conn, t2Item.instanceId()).orElseThrow(), 2000L);
        assertEquals(List.of("rune_ruby"), infused.sockets().socketedRunes());

        // 5. REPAIR (damage item in DB, then repair to max)
        ItemInstance damaged = infused.withDurability(infused.durability().withDamage(20));
        int revBeforeRepair = db.executeSyncWithTimeout(conn -> {
            itemRepo.updateWithRevision(conn, damaged, infused.revision());
            return itemRepo.findById(conn, damaged.instanceId()).orElseThrow().revision();
        }, 2000L);
        EquipmentRepairService repairService = new EquipmentRepairService(coordinator, enhancementConfig);
        var repOut = repairService.repair(UUID.randomUUID(), player, damaged.instanceId(), revBeforeRepair)
                .get(5, TimeUnit.SECONDS);
        assertEquals(TransactionCoordinator.TxStatus.COMMITTED_DELIVERED, repOut.status());
        ItemInstance repaired = db.executeSyncWithTimeout(
                conn -> itemRepo.findById(conn, damaged.instanceId()).orElseThrow(), 2000L);
        assertEquals(repaired.durability().max(), repaired.durability().current());

        // 6. STONE_FUSION 5:1 (T1 -> T2)
        StoneFusionEngine fusionEngine = new StoneFusionEngine(coordinator, itemRegistry, enhancementConfig);
        long t1Before = db.executeSyncWithTimeout(conn -> walletRepo.getBalance(conn, player, "stone_t1"), 2000L);
        var fusOut = fusionEngine.fuse(UUID.randomUUID(), player, Tier.T1).get(5, TimeUnit.SECONDS);
        assertEquals(TransactionCoordinator.TxStatus.COMMITTED_DELIVERED, fusOut.status());
        assertEquals(t1Before - 5L, db.executeSyncWithTimeout(
                conn -> walletRepo.getBalance(conn, player, "stone_t1"), 2000L).longValue());
        assertEquals(1L, db.executeSyncWithTimeout(
                conn -> walletRepo.getBalance(conn, player, "stone_t2"), 2000L).longValue());

        // 7. Full-bag pending delivery + reconnect reconcile
        Set<UUID> bag = new HashSet<>();
        UUID fullBagTx = UUID.randomUUID();
        var pendingOut = craftEngine.craft(fullBagTx, player, recipe.id(), Tier.T1, (owner, rec) -> false)
                .get(5, TimeUnit.SECONDS);
        assertEquals(TransactionCoordinator.TxStatus.COMMITTED_PENDING_DELIVERY, pendingOut.status());
        List<UUID> reconciled = coordinator.reconcilePendingDeliveries(player, bag::contains, (owner, rec) -> true)
                .get(5, TimeUnit.SECONDS);
        assertEquals(List.of(fullBagTx), reconciled);
    }
}

package com.ashenrealms.rpg.items;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.character.CharacterManager;
import com.ashenrealms.rpg.character.ProgressionRuleConfig;
import com.ashenrealms.rpg.character.SelectionResult;
import com.ashenrealms.rpg.character.XpResult;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.crafting.CraftingConfigLoader;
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
import com.ashenrealms.rpg.database.DurabilityDeathLedger;
import com.ashenrealms.rpg.database.EquipmentRepository;
import com.ashenrealms.rpg.database.ItemInstanceRepository;
import com.ashenrealms.rpg.database.ItemTransactionLedger;
import com.ashenrealms.rpg.database.MaterialWalletRepository;
import com.ashenrealms.rpg.database.PityRepository;
import com.ashenrealms.rpg.database.ResourceRepository;
import com.ashenrealms.rpg.database.ShutdownResult;
import com.ashenrealms.rpg.database.TestDatabaseAccess;
import com.ashenrealms.rpg.listeners.EquipmentDurabilityExtension;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.resources.ResourceManager;
import com.ashenrealms.rpg.resources.ResourceMaxChangePolicy;
import com.ashenrealms.rpg.resources.ResourceRecoveryLog;
import com.ashenrealms.rpg.resources.ResourceType;
import com.ashenrealms.rpg.resources.RetryPolicy;
import com.ashenrealms.rpg.skills.BasicAttackRules;
import com.ashenrealms.rpg.skills.RaceModifierResolver;
import com.ashenrealms.rpg.skills.SkillBehaviorId;
import com.ashenrealms.rpg.skills.SkillCatalog;
import com.ashenrealms.rpg.skills.SkillDefinition;
import com.ashenrealms.rpg.skills.SkillPhase;
import com.ashenrealms.rpg.skills.SkillPorts;
import com.ashenrealms.rpg.skills.WeaponPowerBridge;
import com.ashenrealms.rpg.stats.CharacterStats;
import com.ashenrealms.rpg.stats.ClassModifierRegistry;
import com.ashenrealms.rpg.stats.DamageCalculator;
import com.ashenrealms.rpg.stats.DamageInput;
import com.ashenrealms.rpg.stats.DamageResult;
import com.ashenrealms.rpg.stats.DamageType;
import com.ashenrealms.rpg.stats.RaceModifierRegistry;
import com.ashenrealms.rpg.stats.StatConfig;
import com.ashenrealms.rpg.stats.StatManager;
import com.ashenrealms.rpg.stats.StatModifier;
import com.ashenrealms.rpg.stats.StatType;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import org.yaml.snakeyaml.Yaml;

import java.io.InputStream;
import java.nio.file.Path;
import java.time.Clock;
import java.time.Instant;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.EnumMap;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicLong;
import java.util.function.DoubleSupplier;
import java.util.logging.Logger;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * M3-S4 Pure-Java Adversarial Exploit &amp; 28 Race x Class Balance Validation Suite.
 * Zero Thread.sleep, zero org.bukkit.*, zero io.papermc.*.
 */
class M3AdversarialAndBalanceTest {

    private static final Clock FIXED_CLOCK = Clock.fixed(Instant.parse("2026-12-05T18:00:00Z"), ZoneOffset.UTC);

    @TempDir
    Path tempDir;

    private Path dbPath;
    private DatabaseManager db;
    private Logger logger;
    private CharacterRepository charRepo;
    private CharacterManager charManager;
    private ItemInstanceRepository itemRepo;
    private EquipmentRepository equipmentRepo;
    private MaterialWalletRepository walletRepo;
    private ItemTransactionLedger ledger;
    private PityRepository pityRepo;
    private DurabilityDeathLedger deathLedger;
    private ItemRegistry itemRegistry;
    private CraftingRecipeRegistry recipeRegistry;
    private EnhancementConfig enhancementConfig;
    private EquipmentManager equipmentManager;
    private EquipmentStatProvider statProvider;
    private StatManager statManager;
    private TransactionCoordinator coordinator;

    @BeforeEach
    void setUp() throws Exception {
        logger = Logger.getLogger("m3-s4-test");
        logger.setUseParentHandlers(false);
        dbPath = tempDir.resolve("m3_s4_test.db");
        db = new DatabaseManager(dbPath.toFile(), DatabaseManager.m3Migrations(), logger);
        db.initialize();

        charRepo = new CharacterRepository(FIXED_CLOCK);
        charManager = CharacterManager.open(db, charRepo, ProgressionRuleConfig.defaults(), logger, tempDir.resolve("char_rec"));
        itemRepo = new ItemInstanceRepository();
        equipmentRepo = new EquipmentRepository();
        walletRepo = new MaterialWalletRepository(FIXED_CLOCK);
        ledger = new ItemTransactionLedger(FIXED_CLOCK);
        pityRepo = new PityRepository(FIXED_CLOCK);
        deathLedger = new DurabilityDeathLedger(FIXED_CLOCK);

        try (InputStream items = getClass().getClassLoader().getResourceAsStream("config/items.yml");
             InputStream runes = getClass().getClassLoader().getResourceAsStream("config/runes.yml");
             InputStream recipes = getClass().getClassLoader().getResourceAsStream("config/recipes.yml");
             InputStream enh = getClass().getClassLoader().getResourceAsStream("config/enhancement.yml")) {
            itemRegistry = ItemConfigLoader.loadFromStreams(items, runes);
            recipeRegistry = CraftingConfigLoader.loadRecipes(recipes);
            enhancementConfig = CraftingConfigLoader.loadEnhancement(enh);
        }

        equipmentManager = new EquipmentManager(itemRegistry);
        statProvider = new EquipmentStatProvider(equipmentManager);
        statManager = new StatManager(
                StatConfig.defaults(),
                RaceModifierRegistry.blueprintDefaults(),
                ClassModifierRegistry.blueprintDefaults()
        );
        statManager.registerProvider(statProvider);

        coordinator = new TransactionCoordinator(
                db, charManager, charRepo, itemRepo, walletRepo, ledger, pityRepo,
                equipmentManager, statManager, FIXED_CLOCK
        );
    }

    @AfterEach
    void tearDown() {
        if (db != null) {
            db.shutdown();
        }
    }

    private UUID createPlayer(String name, Race race, PlayerClass playerClass, long gold) throws Exception {
        UUID uuid = UUID.nameUUIDFromBytes(name.getBytes());
        assertTrue(charManager.loadPlayer(uuid, name).get(5, TimeUnit.SECONDS).isEmpty());
        assertEquals(SelectionResult.SUCCESS, charManager.selectRace(uuid, name, race).get(5, TimeUnit.SECONDS));
        if (playerClass != null) {
            assertTrue(charManager.setTutorialCompleted(uuid, true).get(5, TimeUnit.SECONDS));
            assertEquals(SelectionResult.SUCCESS, charManager.selectClass(uuid, playerClass).get(5, TimeUnit.SECONDS));
        }
        if (gold > 0) {
            assertEquals(CharacterManager.GoldMutationStatus.SUCCESS,
                    charManager.creditGoldAsync(uuid, gold).get(5, TimeUnit.SECONDS).status());
        }
        return uuid;
    }

    // -------------------------------------------------------------------------
    // 1. Adversarial Exploit Tests
    // -------------------------------------------------------------------------

    @Test
    void adv01_transactionReplayNeverDuplicatesItemsMaterialsStonesOrGold() throws Exception {
        UUID player = createPlayer("ReplayTester", Race.HUMAN, PlayerClass.VANGUARD, 5_000L);
        TestDatabaseAccess.executeSync(db, conn -> {
            walletRepo.credit(conn, player, "mat_floor_01", 10L);
            walletRepo.credit(conn, player, "mat_floor_02", 10L);
            walletRepo.credit(conn, player, "stone_t1", 10L);
            return null;
        });

        DualMaterialCraftingEngine craftEngine = new DualMaterialCraftingEngine(coordinator, itemRegistry, recipeRegistry);
        UUID craftTx = UUID.randomUUID();
        var craft1 = craftEngine.craft(craftTx, player, "recipe_wpn_vanguard_greatsword", Tier.T1, null)
                .get(5, TimeUnit.SECONDS);
        assertEquals(TransactionCoordinator.TxStatus.COMMITTED_DELIVERED, craft1.status());

        // Replay exact same craftTx -> IDEMPOTENT_REPLAY, zero second item, zero second debit
        var craftReplay = craftEngine.craft(craftTx, player, "recipe_wpn_vanguard_greatsword", Tier.T1, null)
                .get(5, TimeUnit.SECONDS);
        assertEquals(TransactionCoordinator.TxStatus.IDEMPOTENT_REPLAY, craftReplay.status());
        assertEquals(craft1.updatedGold().longValue(),
                TestDatabaseAccess.<Long>executeSync(db, conn -> charRepo.findGold(conn, player).orElseThrow()).longValue());
        assertEquals(1, TestDatabaseAccess.executeSync(db, conn -> itemRepo.findByOwner(conn, player)).size());
        long expectedMatA = 10L - recipeRegistry.findById("recipe_wpn_vanguard_greatsword").orElseThrow().materialAAmount();
        assertEquals(expectedMatA, TestDatabaseAccess.<Long>executeSync(db, conn -> walletRepo.getBalance(conn, player, "mat_floor_01")).longValue());

        // Stone fusion replay
        StoneFusionEngine fusionEngine = new StoneFusionEngine(coordinator, itemRegistry, enhancementConfig);
        UUID fuseTx = UUID.randomUUID();
        var fuse1 = fusionEngine.fuse(fuseTx, player, Tier.T1).get(5, TimeUnit.SECONDS);
        assertEquals(TransactionCoordinator.TxStatus.COMMITTED_DELIVERED, fuse1.status());
        var fuseReplay = fusionEngine.fuse(fuseTx, player, Tier.T1).get(5, TimeUnit.SECONDS);
        assertEquals(TransactionCoordinator.TxStatus.IDEMPOTENT_REPLAY, fuseReplay.status());
        assertEquals(5L, TestDatabaseAccess.<Long>executeSync(db, conn -> walletRepo.getBalance(conn, player, "stone_t1")).longValue());
        assertEquals(1L, TestDatabaseAccess.<Long>executeSync(db, conn -> walletRepo.getBalance(conn, player, "stone_t2")).longValue());

        // Insufficient stone fusion rejected before debit
        var fuse2 = fusionEngine.fuse(UUID.randomUUID(), player, Tier.T1).get(5, TimeUnit.SECONDS);
        assertEquals(TransactionCoordinator.TxStatus.COMMITTED_DELIVERED, fuse2.status());
        var fuseInsufficient = fusionEngine.fuse(UUID.randomUUID(), player, Tier.T1).get(5, TimeUnit.SECONDS);
        assertEquals(TransactionCoordinator.TxStatus.REJECTED_INSUFFICIENT_RESOURCES, fuseInsufficient.status());
        assertEquals(0L, TestDatabaseAccess.<Long>executeSync(db, conn -> walletRepo.getBalance(conn, player, "stone_t1")).longValue());
    }

    @Test
    void adv02_rngRerollPreventionOnRetryInTierUpgradeEngine() throws Exception {
        UUID player = createPlayer("RngRetryTester", Race.HIGH_ELF, PlayerClass.ARCANIST, 20_000L);
        TestDatabaseAccess.executeSync(db, conn -> {
            walletRepo.credit(conn, player, "stone_t1", 20L);
            return null;
        });

        UUID itemId = UUID.randomUUID();
        ItemInstance staff = ItemInstance.createNew(
                itemId, player, itemRegistry.requireTemplate("wpn_arcanist_staff"), Rarity.RARE);
        TestDatabaseAccess.executeSync(db, conn -> {
            itemRepo.insert(conn, staff);
            return null;
        });

        // First call returns 0.99 (guaranteed fail on T1->T2), second call would return 0.0 (success) if RNG were re-invoked
        AtomicInteger rngCalls = new AtomicInteger(0);
        DoubleSupplier adversarialRng = () -> rngCalls.getAndIncrement() == 0 ? 0.99 : 0.0;
        TierUpgradeEngine engine = new TierUpgradeEngine(coordinator, itemRegistry, enhancementConfig, adversarialRng);

        UUID txId = UUID.randomUUID();
        var firstAttempt = engine.upgrade(txId, player, itemId, 0).get(5, TimeUnit.SECONDS);
        assertEquals(TransactionCoordinator.TxStatus.COMMITTED_DELIVERED, firstAttempt.status());
        assertEquals(Tier.T1, firstAttempt.updatedItem().tier());
        assertEquals(1, firstAttempt.updatedItem().revision());
        assertEquals(1, rngCalls.get());
        long goldAfterFirst = firstAttempt.updatedGold();

        // Retry with same txId and original revision=0 -> must NOT invoke RNG again or reroll to T2
        var retryAttempt = engine.upgrade(txId, player, itemId, 0).get(5, TimeUnit.SECONDS);
        assertEquals(TransactionCoordinator.TxStatus.IDEMPOTENT_REPLAY, retryAttempt.status());
        assertEquals(1, rngCalls.get(), "RNG must never be re-invoked on idempotent retry");
        assertEquals(goldAfterFirst, TestDatabaseAccess.<Long>executeSync(db, conn -> charRepo.findGold(conn, player).orElseThrow()).longValue());
        assertEquals(Tier.T1, TestDatabaseAccess.executeSync(db, conn -> itemRepo.findById(conn, itemId)).orElseThrow().tier());
    }

    @Test
    void adv03_tierOverflowRejectedBeforeDebitAndNoPlus0To10Path() throws Exception {
        UUID player = createPlayer("TierCapTester", Race.DWARF, PlayerClass.WARDEN, 50_000L);
        TestDatabaseAccess.executeSync(db, conn -> {
            walletRepo.credit(conn, player, "stone_t7", 10L);
            return null;
        });

        UUID itemId = UUID.randomUUID();
        ItemTemplate tpl = itemRegistry.requireTemplate("wpn_warden_tower_mace");
        ItemInstance t7Item = ItemInstance.createNew(itemId, player, tpl, Rarity.MYTHIC).withTier(Tier.T7);
        TestDatabaseAccess.executeSync(db, conn -> {
            itemRepo.insert(conn, t7Item);
            return null;
        });

        TierUpgradeEngine upgradeEngine = new TierUpgradeEngine(coordinator, itemRegistry, enhancementConfig, () -> 0.0);
        var rejectedUpgrade = upgradeEngine.upgrade(UUID.randomUUID(), player, itemId, 0).get(5, TimeUnit.SECONDS);
        assertEquals(TransactionCoordinator.TxStatus.REJECTED_VALIDATION, rejectedUpgrade.status());
        assertEquals(50_000L, TestDatabaseAccess.<Long>executeSync(db, conn -> charRepo.findGold(conn, player).orElseThrow()).longValue());
        assertEquals(10L, TestDatabaseAccess.<Long>executeSync(db, conn -> walletRepo.getBalance(conn, player, "stone_t7")).longValue());

        StoneFusionEngine fusionEngine = new StoneFusionEngine(coordinator, itemRegistry, enhancementConfig);
        var rejectedFusion = fusionEngine.fuse(UUID.randomUUID(), player, Tier.T7).get(5, TimeUnit.SECONDS);
        assertEquals(TransactionCoordinator.TxStatus.REJECTED_VALIDATION, rejectedFusion.status());
        assertEquals(10L, TestDatabaseAccess.<Long>executeSync(db, conn -> walletRepo.getBalance(conn, player, "stone_t7")).longValue());

        // Verify strictly 7 tiers (T1..T7) and zero +0..+10 multiplier effect
        assertEquals(7, Tier.values().length);
        assertThrows(IllegalArgumentException.class, () -> Tier.fromValue(0));
        assertThrows(IllegalArgumentException.class, () -> Tier.fromValue(8));

        ItemInstance legacyPlus10 = new ItemInstance(
                UUID.randomUUID(), player, tpl.templateId(), Rarity.MYTHIC, Tier.T7,
                DurabilityState.full(tpl.baseMaxDurability()), 0, 10, SocketState.EMPTY);
        assertTrue(legacyPlus10.isLegacyEnhanced());
        assertEquals(tpl.scaledWeaponPower(Tier.T7, Rarity.MYTHIC),
                tpl.scaledWeaponPower(legacyPlus10.tier(), legacyPlus10.rarity()), 1e-9);
    }

    @Test
    void adv04_unauthorizedEquipmentAndFullBagPendingDeliveryRecovery() throws Exception {
        UUID owner = createPlayer("OwnerOne", Race.BEASTFOLK, PlayerClass.RANGER, 5_000L);
        UUID thief = createPlayer("ThiefTwo", Race.DRAKARI, PlayerClass.VANGUARD, 5_000L);

        CharacterData ownerData = charManager.getCached(owner).orElseThrow();
        CharacterData thiefData = charManager.getCached(thief).orElseThrow();

        ItemInstance rangerBow = ItemInstance.createNew(
                UUID.randomUUID(), owner, itemRegistry.requireTemplate("wpn_ranger_longbow"), Rarity.RARE);
        ItemInstance vanguardSword = ItemInstance.createNew(
                UUID.randomUUID(), owner, itemRegistry.requireTemplate("wpn_vanguard_greatsword"), Rarity.RARE);

        // Wrong owner_uuid rejected
        assertThrows(IllegalArgumentException.class,
                () -> equipmentManager.equip(thiefData, EquipmentSlot.WEAPON, rangerBow));
        assertTrue(equipmentManager.getLoadout(thief).isEmpty());

        // Class-bound mismatch rejected (Ranger trying to equip Vanguard greatsword)
        assertThrows(IllegalArgumentException.class,
                () -> equipmentManager.equip(ownerData, EquipmentSlot.WEAPON, vanguardSword));
        assertTrue(equipmentManager.getLoadout(owner).isEmpty());

        // Full-bag pending delivery recovery
        TestDatabaseAccess.executeSync(db, conn -> {
            walletRepo.credit(conn, owner, "mat_floor_01", 10L);
            walletRepo.credit(conn, owner, "mat_floor_02", 10L);
            return null;
        });
        DualMaterialCraftingEngine craftEngine = new DualMaterialCraftingEngine(coordinator, itemRegistry, recipeRegistry);
        UUID pendingTx = UUID.randomUUID();
        var pending = craftEngine.craft(pendingTx, owner, "recipe_wpn_ranger_longbow", Tier.T1, (u, r) -> false)
                .get(5, TimeUnit.SECONDS);
        assertEquals(TransactionCoordinator.TxStatus.COMMITTED_PENDING_DELIVERY, pending.status());

        AtomicInteger delivered = new AtomicInteger(0);
        List<UUID> firstReconcile = coordinator.reconcilePendingDeliveries(owner, (u, r) -> {
            delivered.incrementAndGet();
            return true;
        }).get(5, TimeUnit.SECONDS);
        assertEquals(List.of(pendingTx), firstReconcile);
        assertEquals(1, delivered.get());

        // Second reconcile must deliver 0 items
        List<UUID> secondReconcile = coordinator.reconcilePendingDeliveries(owner, (u, r) -> {
            delivered.incrementAndGet();
            return true;
        }).get(5, TimeUnit.SECONDS);
        assertTrue(secondReconcile.isEmpty());
        assertEquals(1, delivered.get());
    }

    @Test
    void adv05_staleSessionEpochRejectedAndGoldSurvivesFlushForShutdown() throws Exception {
        UUID player = createPlayer("EpochGoldTester", Race.UMBRAKIN, PlayerClass.ARCANIST, 1_000L);
        long epoch1 = charManager.sessions().currentEpoch(player);
        assertEquals(XpResult.Status.COMMITTED, charManager.addXpAsync(player, 100L, epoch1).get(5, TimeUnit.SECONDS).status());

        // Disconnect & reconnect -> epoch2
        charManager.unloadPlayer(player, epoch1).get(5, TimeUnit.SECONDS);
        assertTrue(charManager.loadPlayer(player, "EpochGoldTester").get(5, TimeUnit.SECONDS).isPresent());
        long epoch2 = charManager.sessions().currentEpoch(player);
        assertTrue(epoch2 > epoch1);

        // Stale epoch1 write rejected
        assertEquals(XpResult.Status.STALE_SESSION,
                charManager.addXpAsync(player, 999L, epoch1).get(5, TimeUnit.SECONDS).status());

        // Perform Gold mutation via TransactionCoordinator (Repair) + CharacterManager
        UUID itemId = UUID.randomUUID();
        ItemInstance damaged = new ItemInstance(
                itemId, player, "armor_ashen_helmet", Rarity.COMMON, Tier.T1,
                new DurabilityState(10, 120), 0, 0, SocketState.EMPTY);
        TestDatabaseAccess.executeSync(db, conn -> {
            itemRepo.insert(conn, damaged);
            return null;
        });
        EquipmentRepairService repairService = new EquipmentRepairService(coordinator, enhancementConfig);
        var repairRes = repairService.repair(UUID.randomUUID(), player, itemId, 0).get(5, TimeUnit.SECONDS);
        assertTrue(repairRes.isCommitted());
        long expectedGold = repairRes.updatedGold();
        assertTrue(expectedGold < 1_000L);

        // Shutdown with flushForShutdown -> verify Gold is not overwritten by stale batch snapshot
        ShutdownResult shutdown = db.shutdownWithRecoveryFlush(charManager::flushForShutdown, 5000L, 2000L, 2000L);
        assertTrue(shutdown.isClean());
        db = null;

        DatabaseManager verifyDb = new DatabaseManager(dbPath.toFile(), DatabaseManager.m3Migrations(), logger);
        verifyDb.initialize();
        try {
            long persistedGold = TestDatabaseAccess.executeSync(verifyDb, conn -> charRepo.findGold(conn, player)).orElseThrow();
            assertEquals(expectedGold, persistedGold);
        } finally {
            verifyDb.shutdown();
        }
    }

    @Test
    void adv06_deathDurabilityReplayAcrossRestartNeverDoubleDecrements() throws Exception {
        UUID player = createPlayer("DeathReplayTester", Race.HUMAN, PlayerClass.VANGUARD, 1_000L);
        CharacterData ch = charManager.getCached(player).orElseThrow();

        ItemInstance sword = ItemInstance.createNew(
                UUID.randomUUID(), player, itemRegistry.requireTemplate("wpn_vanguard_greatsword"), Rarity.COMMON);
        ItemInstance helm = ItemInstance.createNew(
                UUID.randomUUID(), player, itemRegistry.requireTemplate("armor_ashen_helmet"), Rarity.COMMON);
        TestDatabaseAccess.executeSync(db, conn -> {
            itemRepo.insert(conn, sword);
            itemRepo.insert(conn, helm);
            equipmentManager.equip(conn, equipmentRepo, ch, EquipmentSlot.WEAPON, sword);
            equipmentManager.equip(conn, equipmentRepo, ch, EquipmentSlot.HELMET, helm);
            return null;
        });

        AtomicLong currentDeathId = new AtomicLong(100L);
        EquipmentDurabilityExtension ext = new EquipmentDurabilityExtension(
                db, equipmentManager, itemRepo, equipmentRepo, deathLedger,
                k -> currentDeathId.get(), EquipmentDurabilityExtension.DEFAULT_DURABILITY_LOSS_PER_DEATH, logger);

        SessionKey key = new SessionKey(player, charManager.sessions().currentEpoch(player));
        ext.captureAtDeathClaim(key);
        ext.durability(key);

        int expectedSwordDur = sword.durability().max() - EquipmentDurabilityExtension.DEFAULT_DURABILITY_LOSS_PER_DEATH;
        assertEquals(expectedSwordDur, TestDatabaseAccess.executeSync(db, conn -> itemRepo.findById(conn, sword.instanceId())).orElseThrow().durability().current());
        assertEquals(100L, TestDatabaseAccess.<Long>executeSync(db, conn -> deathLedger.getLastDeathId(conn, player)).longValue());

        // Immediate replay with same deathId=100 -> zero extra loss
        ext.durability(key);
        assertEquals(expectedSwordDur, TestDatabaseAccess.executeSync(db, conn -> itemRepo.findById(conn, sword.instanceId())).orElseThrow().durability().current());

        // Simulated restart
        db.shutdown();
        db = new DatabaseManager(dbPath.toFile(), DatabaseManager.m3Migrations(), logger);
        db.initialize();
        EquipmentManager restartedEq = new EquipmentManager(itemRegistry);
        EquipmentDurabilityExtension restartedExt = new EquipmentDurabilityExtension(
                db, restartedEq, itemRepo, equipmentRepo, deathLedger,
                k -> currentDeathId.get(), EquipmentDurabilityExtension.DEFAULT_DURABILITY_LOSS_PER_DEATH, logger);

        // Replay deathId=100 after restart -> still zero extra loss
        restartedExt.durability(key);
        assertEquals(expectedSwordDur, TestDatabaseAccess.executeSync(db, conn -> itemRepo.findById(conn, sword.instanceId())).orElseThrow().durability().current());

        // New deathId=101 -> decrements once more
        currentDeathId.set(101L);
        restartedExt.durability(key);
        assertEquals(expectedSwordDur - EquipmentDurabilityExtension.DEFAULT_DURABILITY_LOSS_PER_DEATH,
                TestDatabaseAccess.executeSync(db, conn -> itemRepo.findById(conn, sword.instanceId())).orElseThrow().durability().current());
    }

    @Test
    void adv07_equipUnequipAbuseAndBrokenWeaponFallback() throws Exception {
        UUID player = createPlayer("EquipAbuseTester", Race.SERAPHIM, PlayerClass.WARDEN, 1_000L);
        CharacterData ch = charManager.getCached(player).orElseThrow();
        ch.setLevel(10);

        ItemTemplate maceTpl = itemRegistry.requireTemplate("wpn_warden_tower_mace");
        ItemInstance mace = ItemInstance.createNew(UUID.randomUUID(), player, maceTpl, Rarity.EPIC).withTier(Tier.T4);

        // Rapid equip/unequip loop
        for (int i = 0; i < 20; i++) {
            equipmentManager.equip(ch, EquipmentSlot.WEAPON, mace);
            equipmentManager.unequip(player, EquipmentSlot.WEAPON);
        }
        assertTrue(equipmentManager.getLoadout(player).isEmpty());
        assertEquals(40L, equipmentManager.getLoadout(player).revision());

        // Equip valid mace -> check WeaponPowerBridge
        equipmentManager.equip(ch, EquipmentSlot.WEAPON, mace);
        WeaponPowerBridge bridge = new WeaponPowerBridge(equipmentManager, itemRegistry);
        SkillCatalog catalog = loadSkillsPureJava();
        SkillDefinition basicWarden = catalog.get("basic_warden");
        SkillPorts.Life life = new SkillPorts.Life(new SessionKey(player, 1L), 1L, UUID.randomUUID());
        SkillPorts.Actor actor = new SkillPorts.Actor(life, "warden", "seraphim", 10, 100, 200, 0, Map.of("STR", 15.0));

        var valid = bridge.resolve(actor, basicWarden);
        assertEquals(WeaponPowerBridge.WeaponState.EQUIPPED_VALID, valid.state());
        double unequippedPower = BasicAttackRules.weaponPower(10);
        assertTrue(valid.weaponPower() > unequippedPower);

        // Break weapon -> BROKEN fallback must be <= UNEQUIPPED and < EQUIPPED_VALID, and 0 stat modifiers
        ItemInstance brokenMace = mace.withDurability(mace.durability().withDamage(mace.durability().max()));
        equipmentManager.syncUpdatedItemInLoadout(player, brokenMace);
        var broken = bridge.resolve(actor, basicWarden);
        assertEquals(WeaponPowerBridge.WeaponState.BROKEN, broken.state());
        assertTrue(broken.weaponPower() <= unequippedPower);
        assertTrue(broken.weaponPower() < valid.weaponPower());
        assertEquals(0.0, broken.weaponPower(), 1e-9);
        assertTrue(statProvider.getStatModifiers(ch).isEmpty());
    }

    @Test
    void adv08_runeExploitSetBoundsResourceClampAndFiniteDamage() throws Exception {
        UUID player = createPlayer("RuneSetClampTester", Race.DWARF, PlayerClass.VANGUARD, 20_000L);
        CharacterData ch = charManager.getCached(player).orElseThrow();

        // 1. Rune exploit: cannot infuse into 0-socket item or with unknown rune
        UUID helmId = UUID.randomUUID();
        ItemInstance helm = ItemInstance.createNew(
                helmId, player, itemRegistry.requireTemplate("armor_ashen_helmet"), Rarity.RARE);
        TestDatabaseAccess.executeSync(db, conn -> {
            itemRepo.insert(conn, helm);
            return null;
        });
        RuneInfusionService runeService = new RuneInfusionService(coordinator, itemRegistry, enhancementConfig, () -> 0.0);
        var noSocket = runeService.infuseRune(UUID.randomUUID(), player, helmId, 0, "rune_ruby").get(5, TimeUnit.SECONDS);
        assertEquals(TransactionCoordinator.TxStatus.REJECTED_VALIDATION, noSocket.status());
        assertEquals(20_000L, TestDatabaseAccess.<Long>executeSync(db, conn -> charRepo.findGold(conn, player).orElseThrow()).longValue());

        var unlocked = runeService.unlockSocket(UUID.randomUUID(), player, helmId, 0).get(5, TimeUnit.SECONDS);
        assertTrue(unlocked.isCommitted());
        var unknownRune = runeService.infuseRune(UUID.randomUUID(), player, helmId, unlocked.updatedItem().revision(), "rune_fake")
                .get(5, TimeUnit.SECONDS);
        assertEquals(TransactionCoordinator.TxStatus.REJECTED_VALIDATION, unknownRune.status());

        // 2. Set bonus 2/4/6 bounds
        List<ItemTemplate> setPieces = itemRegistry.getTemplates().values().stream()
                .filter(t -> "ashen_sentinel_set".equals(t.setId()))
                .toList();
        assertEquals(6, setPieces.size());
        SetDefinition setDef = itemRegistry.findSet("ashen_sentinel_set").orElseThrow();
        assertTrue(setDef.activeBonuses(1).isEmpty());
        assertEquals(setDef.activeBonuses(6), setDef.activeBonuses(7));

        // 3. Resource clamping (CLAMP_CURRENT)
        StatConfig hpConfig = new StatConfig(
                StatConfig.defaults().getBaseStats(), StatConfig.defaults().getBaseResources(),
                StatConfig.defaults().getPerLevelStatGrowth(), 10.0, 5.0, 5.0, 2.0,
                ResourceMaxChangePolicy.CLAMP_CURRENT);
        StatManager hpStatMgr = new StatManager(hpConfig, RaceModifierRegistry.blueprintDefaults(), ClassModifierRegistry.blueprintDefaults());
        hpStatMgr.registerProvider(statProvider);
        ResourceManager resMgr = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT, db, new ResourceRepository(), logger,
                FIXED_CLOCK, RetryPolicy.defaults(), new ResourceRecoveryLog(tempDir.resolve("res_clamp.log"), logger));
        hpStatMgr.registerListener((id, prev, next) -> resMgr.syncMaxResources(id, next));

        CharacterStats base = hpStatMgr.recalculate(ch);
        resMgr.initializeOrSync(player, base);
        double baseMax = base.getMaxResource(ResourceType.HP);
        resMgr.applyLossUpToCurrent(player, ResourceType.HP, baseMax * 0.5);
        double half = resMgr.getCurrent(player, ResourceType.HP);

        ItemInstance chest = ItemInstance.createNew(
                UUID.randomUUID(), player, itemRegistry.requireTemplate("armor_ashen_chestplate"), Rarity.MYTHIC).withTier(Tier.T7);
        equipmentManager.equip(ch, EquipmentSlot.CHESTPLATE, chest);
        CharacterStats boosted = hpStatMgr.recalculate(ch);
        assertTrue(boosted.getMaxResource(ResourceType.HP) > baseMax);
        assertEquals(half, resMgr.getCurrent(player, ResourceType.HP), 1e-6);

        resMgr.restore(player, ResourceType.HP, boosted.getMaxResource(ResourceType.HP));
        equipmentManager.unequip(player, EquipmentSlot.CHESTPLATE);
        hpStatMgr.recalculate(ch);
        assertEquals(baseMax, resMgr.getCurrent(player, ResourceType.HP), 1e-6);

        // 4. Finite combat damage & non-finite rejection
        DamageCalculator calc = new DamageCalculator();
        assertThrows(IllegalArgumentException.class, () -> new DamageInput.Power(Double.NaN, 10.0, 1.0));
        DamageResult validDmg = calc.calculate(new DamageInput(
                DamageType.PHYSICAL,
                new DamageInput.Power(100.0, 50.0, 1.0),
                new DamageInput.Armor(50.0, 50.0, 0.0, 0.0),
                new DamageInput.Element(0.0, 0.0),
                new DamageInput.Critical(true, 25.0, 0.0),
                List.of(), List.of(), false, false, false), 0.1);
        assertTrue(Double.isFinite(validDmg.finalDamage()) && validDmg.finalDamage() >= 1.0);
    }

    // -------------------------------------------------------------------------
    // 2. 28 Race x Class Balance Validation (Early / Mid / Late)
    // -------------------------------------------------------------------------

    @Test
    void bal01_all28RaceClassCombinationsScaleAcrossEarlyMidLateWithFinitePositiveBounds() throws Exception {
        SkillCatalog catalog = loadSkillsPureJava();
        DamageCalculator calculator = new DamageCalculator();
        WeaponPowerBridge bridge = new WeaponPowerBridge(equipmentManager, itemRegistry);

        record Stage(String label, int level, Tier tier, Rarity rarity, int runeCount, double dummyDef, double dummyRes, double dummyHp) {}
        List<Stage> stages = List.of(
                new Stage("EARLY", 1, Tier.T1, Rarity.COMMON, 0, 20.0, 20.0, 150.0),
                new Stage("MID", 25, Tier.T4, Rarity.RARE, 1, 60.0, 60.0, 600.0),
                new Stage("LATE", 50, Tier.T7, Rarity.MYTHIC, 3, 120.0, 120.0, 2000.0)
        );

        Map<PlayerClass, String> weaponByClass = Map.of(
                PlayerClass.VANGUARD, "wpn_vanguard_greatsword",
                PlayerClass.ARCANIST, "wpn_arcanist_staff",
                PlayerClass.RANGER, "wpn_ranger_longbow",
                PlayerClass.WARDEN, "wpn_warden_tower_mace"
        );
        Map<PlayerClass, String> runeByClass = Map.of(
                PlayerClass.VANGUARD, "rune_ruby",
                PlayerClass.ARCANIST, "rune_sapphire",
                PlayerClass.RANGER, "rune_topaz",
                PlayerClass.WARDEN, "rune_amethyst"
        );
        Map<PlayerClass, String> basicSkillByClass = Map.of(
                PlayerClass.VANGUARD, "basic_vanguard",
                PlayerClass.ARCANIST, "basic_arcanist",
                PlayerClass.RANGER, "basic_ranger",
                PlayerClass.WARDEN, "basic_warden"
        );
        List<String> armorSlots = List.of(
                "armor_ashen_helmet", "armor_ashen_chestplate", "armor_ashen_leggings",
                "armor_ashen_boots", "acc_ashen_ring", "acc_ashen_amulet"
        );

        int combinations = 0;
        for (Race race : Race.values()) {
            for (PlayerClass playerClass : PlayerClass.values()) {
                combinations++;
                UUID uuid = UUID.randomUUID();
                CharacterData character = CharacterData.createNew(uuid, race.getId() + "_" + playerClass.getId(), race, 1, 1_000L);
                character.setPlayerClass(playerClass);

                SkillDefinition basicSkill = catalog.get(basicSkillByClass.get(playerClass));
                String classRune = runeByClass.get(playerClass);
                ItemTemplate weaponTpl = itemRegistry.requireTemplate(weaponByClass.get(playerClass));

                double prevDps = 0.0;
                double prevEhp = 0.0;
                double prevPower = 0.0;

                for (Stage stage : stages) {
                    character.setLevel(stage.level());
                    SocketState sockets = buildSockets(stage.runeCount(), classRune);

                    ItemInstance weapon = ItemInstance.createNew(UUID.randomUUID(), uuid, weaponTpl, stage.rarity())
                            .withTier(stage.tier())
                            .withSockets(sockets);
                    equipmentManager.equip(character, EquipmentSlot.WEAPON, weapon);

                    for (String armorId : armorSlots) {
                        ItemTemplate armorTpl = itemRegistry.requireTemplate(armorId);
                        ItemInstance piece = ItemInstance.createNew(UUID.randomUUID(), uuid, armorTpl, stage.rarity())
                                .withTier(stage.tier())
                                .withSockets(sockets);
                        equipmentManager.equip(character, armorTpl.slot(), piece);
                    }

                    CharacterStats stats = statManager.calculateSnapshotOnly(character);
                    Map<String, Double> statMap = toStatMap(stats);
                    SkillPorts.Life life = new SkillPorts.Life(new SessionKey(uuid, 1L), 1L, UUID.randomUUID());
                    SkillPorts.Actor actor = new SkillPorts.Actor(
                            life, playerClass.getId(), race.getId(), stage.level(),
                            stats.getMaxResource(ResourceType.HP),
                            stats.getMaxResource(ResourceType.MP),
                            stats.getMaxResource(ResourceType.STA),
                            statMap
                    );

                    var wpRes = bridge.resolve(actor, basicSkill);
                    assertEquals(WeaponPowerBridge.WeaponState.EQUIPPED_VALID, wpRes.state());

                    double scalingStat = stats.getFinal(StatType.valueOf(basicSkill.scalingStat()));
                    DamageType dmgType = "PHYSICAL".equals(basicSkill.element()) ? DamageType.PHYSICAL : DamageType.MAGICAL;
                    double critChance = Math.clamp(
                            RaceModifierResolver.critChance(stats.getFinal(StatType.CRIT), false, 0.0) / 100.0, 0.0, 1.0);
                    double critMult = RaceModifierResolver.critMultiplier(race.getId());

                    DamageInput nonCritInput = new DamageInput(
                            dmgType,
                            new DamageInput.Power(wpRes.weaponPower(), scalingStat, basicSkill.multiplier()),
                            new DamageInput.Armor(stage.dummyDef(), stage.dummyRes(), 0.0, 0.0),
                            new DamageInput.Element(RaceModifierResolver.fireBonus(race.getId(), basicSkill.element()), 0.0),
                            DamageInput.Critical.disabled(),
                            List.of(), List.of(), false, false, false
                    );
                    DamageInput critInput = new DamageInput(
                            dmgType,
                            new DamageInput.Power(wpRes.weaponPower(), scalingStat, basicSkill.multiplier()),
                            new DamageInput.Armor(stage.dummyDef(), stage.dummyRes(), 0.0, 0.0),
                            new DamageInput.Element(RaceModifierResolver.fireBonus(race.getId(), basicSkill.element()), 0.0),
                            new DamageInput.Critical(true, 100.0, critMult, 0.0),
                            List.of(), List.of(), false, false, false
                    );

                    double nonCritHit = calculator.calculate(nonCritInput, 0.5).finalDamage();
                    double critHit = calculator.calculate(critInput, 0.0).finalDamage();
                    double expectedHit = nonCritHit * (1.0 - critChance) + critHit * critChance;
                    double cadence = BasicAttackRules.cadence(basicSkill, stats.getFinal(StatType.AGI));
                    double dps = expectedHit / cadence;
                    double ttk = stage.dummyHp() / dps;

                    double hp = stats.getMaxResource(ResourceType.HP);
                    double mp = stats.getMaxResource(ResourceType.MP);
                    double sta = stats.getMaxResource(ResourceType.STA);
                    double avgMitigation = Math.max(0.12, 150.0 / (150.0 + (stats.getFinal(StatType.DEF) + stats.getFinal(StatType.RES)) * 0.5));
                    double ehp = hp / avgMitigation;

                    // Assertions: finite, strictly positive, strict Early -> Mid -> Late progression
                    assertTrue(Double.isFinite(dps) && dps > 0.0, "Non-finite/non-positive DPS");
                    assertTrue(Double.isFinite(ehp) && ehp > 0.0, "Non-finite/non-positive EHP");
                    assertTrue(Double.isFinite(ttk) && ttk > 0.0, "Non-finite/non-positive TTK");
                    assertTrue(Double.isFinite(hp) && hp > 0.0 && Double.isFinite(mp) && mp > 0.0 && Double.isFinite(sta) && sta > 0.0);

                    assertTrue(wpRes.weaponPower() > prevPower, "WeaponPower must increase across stages");
                    assertTrue(dps > prevDps, "DPS must strictly increase across Early -> Mid -> Late for " + race + " " + playerClass);
                    assertTrue(ehp > prevEhp, "EHP must strictly increase across Early -> Mid -> Late for " + race + " " + playerClass);

                    prevPower = wpRes.weaponPower();
                    prevDps = dps;
                    prevEhp = ehp;

                    System.out.printf(Locale.US,
                            "[M3-BALANCE] race=%s class=%s stage=%s lv=%d tier=%s rarity=%s wp=%.2f dps=%.2f ehp=%.2f ttk=%.2fs hp=%.1f mp=%.1f sta=%.1f%n",
                            race.getId(), playerClass.getId(), stage.label(), stage.level(),
                            stage.tier().name(), stage.rarity().name(),
                            wpRes.weaponPower(), dps, ehp, ttk, hp, mp, sta);
                }
                equipmentManager.invalidate(uuid);
            }
        }
        assertEquals(28, combinations);
    }

    private static SocketState buildSockets(int count, String runeId) {
        if (count <= 0) {
            return SocketState.EMPTY;
        }
        List<String> runes = new ArrayList<>(count);
        for (int i = 0; i < count; i++) {
            runes.add(runeId);
        }
        return new SocketState(count, 0, runes);
    }

    private static Map<String, Double> toStatMap(CharacterStats stats) {
        Map<String, Double> map = new HashMap<>();
        for (StatType type : StatType.values()) {
            map.put(type.name(), stats.getFinal(type));
        }
        return map;
    }

    @SuppressWarnings("unchecked")
    private SkillCatalog loadSkillsPureJava() throws Exception {
        Yaml yaml = new Yaml();
        try (InputStream in = getClass().getClassLoader().getResourceAsStream("config/skills.yml")) {
            Map<String, Object> root = yaml.load(in);
            int version = ((Number) root.get("schema-version")).intValue();
            List<Map<String, Object>> rawSkills = (List<Map<String, Object>>) root.get("skills");
            List<SkillDefinition> defs = new ArrayList<>(rawSkills.size());
            for (Map<String, Object> row : rawSkills) {
                List<Map<String, Object>> rawPhases = (List<Map<String, Object>>) row.get("phases");
                List<SkillPhase> phases = new ArrayList<>(rawPhases.size());
                for (Map<String, Object> p : rawPhases) {
                    phases.add(new SkillPhase(
                            SkillPhase.Kind.valueOf(String.valueOf(p.get("kind")).toUpperCase(Locale.ROOT)),
                            Boolean.TRUE.equals(p.get("can-dodge")),
                            Boolean.TRUE.equals(p.get("can-crit")),
                            Boolean.TRUE.equals(p.get("applies-poise")),
                            Boolean.TRUE.equals(p.get("can-parry"))
                    ));
                }
                Map<String, Object> rawParams = (Map<String, Object>) row.get("parameters");
                Map<String, Double> params = new HashMap<>();
                if (rawParams != null) {
                    for (Map.Entry<String, Object> e : rawParams.entrySet()) {
                        params.put(e.getKey(), ((Number) e.getValue()).doubleValue());
                    }
                }
                defs.add(new SkillDefinition(
                        String.valueOf(row.get("id")),
                        SkillDefinition.OwnerType.valueOf(String.valueOf(row.get("owner-type")).toUpperCase(Locale.ROOT)),
                        String.valueOf(row.get("owner-id")),
                        ((Number) row.get("slot")).intValue(),
                        SkillBehaviorId.valueOf(String.valueOf(row.get("behavior-id")).toUpperCase(Locale.ROOT)),
                        SkillDefinition.Resource.valueOf(String.valueOf(row.get("resource-type")).toUpperCase(Locale.ROOT)),
                        ((Number) row.get("base-cost")).doubleValue(),
                        ((Number) row.get("cooldown-sec")).doubleValue(),
                        ((Number) row.get("cast-time-sec")).doubleValue(),
                        ((Number) row.get("duration-sec")).doubleValue(),
                        ((Number) row.get("base-power")).doubleValue(),
                        ((Number) row.get("multiplier")).doubleValue(),
                        ((Number) row.get("hits")).intValue(),
                        String.valueOf(row.get("scaling-stat")),
                        String.valueOf(row.get("element")),
                        ((Number) row.get("base-poise")).doubleValue(),
                        ((Number) row.get("aoe-targets")).intValue(),
                        ((Number) row.get("range")).doubleValue(),
                        ((Number) row.get("radius")).doubleValue(),
                        ((Number) row.get("angle-deg")).doubleValue(),
                        Boolean.TRUE.equals(row.get("is-ultimate")),
                        Boolean.TRUE.equals(row.get("is-heal")),
                        Boolean.TRUE.equals(row.get("is-shield")),
                        Boolean.TRUE.equals(row.get("party-scale")),
                        Boolean.TRUE.equals(row.get("micro-gcd")),
                        phases,
                        params
                ));
            }
            return SkillCatalog.build(version, defs);
        }
    }
}

package com.ashenrealms.rpg.crafting;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.character.CharacterManager;
import com.ashenrealms.rpg.character.ProgressionRuleConfig;
import com.ashenrealms.rpg.character.SelectionResult;
import com.ashenrealms.rpg.database.CharacterRepository;
import com.ashenrealms.rpg.database.DatabaseManager;
import com.ashenrealms.rpg.database.ItemInstanceRepository;
import com.ashenrealms.rpg.database.ItemTransactionLedger;
import com.ashenrealms.rpg.database.MaterialWalletRepository;
import com.ashenrealms.rpg.database.PityRepository;
import com.ashenrealms.rpg.database.ShutdownResult;
import com.ashenrealms.rpg.database.TestDatabaseAccess;
import com.ashenrealms.rpg.items.EquipmentManager;
import com.ashenrealms.rpg.items.ItemConfigLoader;
import com.ashenrealms.rpg.items.ItemInstance;
import com.ashenrealms.rpg.items.ItemRegistry;
import com.ashenrealms.rpg.items.Rarity;
import com.ashenrealms.rpg.items.SocketState;
import com.ashenrealms.rpg.items.Tier;
import com.ashenrealms.rpg.race.Race;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.io.InputStream;
import java.nio.file.Path;
import java.sql.Statement;
import java.time.Clock;
import java.time.Instant;
import java.time.ZoneOffset;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.logging.Logger;

import com.ashenrealms.rpg.gui.SmithFeedback;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * S3 JUnit 5 verification suite covering M3-QA-09, M3-QA-10, and M3-QA-11:
 * T1-only Dual-Material Crafting, 6 Tier Upgrades with deterministic RNG &amp; Pity,
 * idempotent retry, crash/full-bag recovery, stale Gold cache prevention,
 * Stone Fusion 5:1 capped at T7, Repair, and Rune/Broken Socket operations.
 */
class CraftingAndBlacksmithTest {

    private static final Clock FIXED_CLOCK = Clock.fixed(Instant.parse("2026-12-05T12:00:00Z"), ZoneOffset.UTC);

    @TempDir
    Path tempDir;

    private Path dbPath;
    private DatabaseManager db;
    private CharacterRepository charRepo;
    private CharacterManager charManager;
    private ItemInstanceRepository itemRepo;
    private MaterialWalletRepository walletRepo;
    private ItemTransactionLedger ledger;
    private PityRepository pityRepo;
    private ItemRegistry itemRegistry;
    private CraftingRecipeRegistry recipeRegistry;
    private EnhancementConfig enhancementConfig;
    private EquipmentManager equipmentManager;
    private TransactionCoordinator coordinator;

    @BeforeEach
    void setUp() throws Exception {
        dbPath = tempDir.resolve("s3_blacksmith.db");
        Logger logger = Logger.getLogger("s3-test");
        db = new DatabaseManager(dbPath.toFile(), DatabaseManager.m3Migrations(), logger);
        db.initialize();

        charRepo = new CharacterRepository(FIXED_CLOCK);
        charManager = CharacterManager.open(db, charRepo, ProgressionRuleConfig.defaults(), logger, tempDir.resolve("rec"));
        itemRepo = new ItemInstanceRepository();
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
        coordinator = new TransactionCoordinator(
                db, charManager, charRepo, itemRepo, walletRepo, ledger, pityRepo, equipmentManager, null, FIXED_CLOCK);
    }

    @AfterEach
    void tearDown() {
        if (db != null) {
            db.shutdown();
        }
    }

    private UUID createPlayerWithGold(String name, long gold) throws Exception {
        UUID uuid = UUID.nameUUIDFromBytes(name.getBytes());
        assertTrue(charManager.loadPlayer(uuid, name).get(5, TimeUnit.SECONDS).isEmpty());
        assertEquals(SelectionResult.SUCCESS,
                charManager.selectRace(uuid, name, Race.HUMAN).get(5, TimeUnit.SECONDS));
        assertEquals(CharacterManager.GoldMutationStatus.SUCCESS,
                charManager.creditGoldAsync(uuid, gold).get(5, TimeUnit.SECONDS).status());
        return uuid;
    }

    @Test
    void qa09_craftT1OnlyRejectsT2ThroughT7BeforeDebit() throws Exception {
        UUID player = createPlayerWithGold("CrafterOne", 1000L);
        TestDatabaseAccess.executeSync(db, conn -> {
            walletRepo.credit(conn, player, "mat_floor_01", 10L);
            walletRepo.credit(conn, player, "mat_floor_02", 10L);
            return null;
        });

        DualMaterialCraftingEngine engine = new DualMaterialCraftingEngine(coordinator, itemRegistry, recipeRegistry);

        for (Tier forbidden : List.of(Tier.T2, Tier.T3, Tier.T4, Tier.T5, Tier.T6, Tier.T7)) {
            var rejected = engine.craft(UUID.randomUUID(), player, "recipe_wpn_vanguard_greatsword", forbidden, null)
                    .get(5, TimeUnit.SECONDS);
            assertEquals(TransactionCoordinator.TxStatus.REJECTED_VALIDATION, rejected.status());
        }

        // Verify zero debits occurred
        long goldAfterReject = TestDatabaseAccess.<Long>executeSync(db, conn -> charRepo.findGold(conn, player).orElseThrow());
        long matAAfterReject = TestDatabaseAccess.<Long>executeSync(db, conn -> walletRepo.getBalance(conn, player, "mat_floor_01"));
        assertEquals(1000L, goldAfterReject);
        assertEquals(10L, matAAfterReject);

        // Now craft T1 successfully
        var crafted = engine.craft(UUID.randomUUID(), player, "recipe_wpn_vanguard_greatsword", Tier.T1, null)
                .get(5, TimeUnit.SECONDS);
        assertEquals(TransactionCoordinator.TxStatus.COMMITTED_DELIVERED, crafted.status());
        assertEquals(Tier.T1, crafted.updatedItem().tier());
        assertEquals(850L, crafted.updatedGold().longValue());
    }

    @Test
    void qa09_crashBeforeCommitRollsBackAndFullBagRecoversOnReconcile() throws Exception {
        UUID player = createPlayerWithGold("CrashTester", 1000L);
        TestDatabaseAccess.executeSync(db, conn -> {
            walletRepo.credit(conn, player, "mat_floor_01", 10L);
            walletRepo.credit(conn, player, "mat_floor_02", 10L);
            return null;
        });

        DualMaterialCraftingEngine engine = new DualMaterialCraftingEngine(coordinator, itemRegistry, recipeRegistry);

        // 1. Crash before commit -> full rollback
        coordinator.setCheckpointListenerForTest((cp, txId) -> {
            if (cp == TransactionCoordinator.TxCheckpoint.BEFORE_COMMIT) {
                throw new RuntimeException("Simulated crash before commit");
            }
        });
        var crashed = engine.craft(UUID.randomUUID(), player, "recipe_wpn_vanguard_greatsword", Tier.T1, null)
                .get(5, TimeUnit.SECONDS);
        assertEquals(TransactionCoordinator.TxStatus.ROLLED_BACK, crashed.status());
        assertEquals(1000L, TestDatabaseAccess.<Long>executeSync(db, conn -> charRepo.findGold(conn, player).orElseThrow()).longValue());
        assertEquals(10L, TestDatabaseAccess.<Long>executeSync(db, conn -> walletRepo.getBalance(conn, player, "mat_floor_01")).longValue());

        // 2. Full bag -> COMMITTED_PENDING_DELIVERY, then reconcile delivers once
        coordinator.setCheckpointListenerForTest((cp, txId) -> {});
        UUID fullBagTx = UUID.randomUUID();
        var pending = engine.craft(fullBagTx, player, "recipe_wpn_vanguard_greatsword", Tier.T1, (u, rec) -> false)
                .get(5, TimeUnit.SECONDS);
        assertEquals(TransactionCoordinator.TxStatus.COMMITTED_PENDING_DELIVERY, pending.status());

        // Retry with same txId while bag still full -> IDEMPOTENT_REPLAY, no double debit
        var replay = engine.craft(fullBagTx, player, "recipe_wpn_vanguard_greatsword", Tier.T1, (u, rec) -> false)
                .get(5, TimeUnit.SECONDS);
        assertEquals(TransactionCoordinator.TxStatus.IDEMPOTENT_REPLAY, replay.status());
        assertEquals(850L, TestDatabaseAccess.<Long>executeSync(db, conn -> charRepo.findGold(conn, player).orElseThrow()).longValue());

        // Reconcile when bag has space
        AtomicInteger deliveredCount = new AtomicInteger(0);
        List<UUID> reconciled = coordinator.reconcilePendingDeliveries(player, (u, rec) -> {
            deliveredCount.incrementAndGet();
            return true;
        }).get(5, TimeUnit.SECONDS);
        assertEquals(List.of(fullBagTx), reconciled);
        assertEquals(1, deliveredCount.get());
        assertTrue(TestDatabaseAccess.executeSync(db, conn -> ledger.findPendingByOwner(conn, player)).isEmpty());
    }

    @Test
    void qa09_atomicGoldSyncPreventsBatchShutdownStaleCacheOverwrite() throws Exception {
        UUID player = createPlayerWithGold("BatchGoldPlayer", 500L);
        assertEquals(CharacterManager.GoldMutationStatus.SUCCESS,
                charManager.debitGoldAsync(player, 200L).get(5, TimeUnit.SECONDS).status());

        ShutdownResult shutdown = db.shutdownWithRecoveryFlush(charManager::flushForShutdown, 5000L, 2000L, 2000L);
        assertTrue(shutdown.isClean());
        db = null;

        DatabaseManager verifyDb = new DatabaseManager(dbPath.toFile(), DatabaseManager.m3Migrations(), Logger.getLogger("verify"));
        verifyDb.initialize();
        try {
            long persistedGold = TestDatabaseAccess.executeSync(verifyDb, conn -> charRepo.findGold(conn, player).orElseThrow());
            assertEquals(300L, persistedGold, "flushForShutdown updateBatch must not overwrite committed Gold with stale cache");
        } finally {
            verifyDb.shutdown();
        }
    }

    @Test
    void qa10_sixTierTransitionsDeterministicRngPityRetryAndT7Reject() throws Exception {
        UUID player = createPlayerWithGold("Upgrader", 50_000L);
        TestDatabaseAccess.executeSync(db, conn -> {
            for (Tier t : List.of(Tier.T1, Tier.T2, Tier.T3, Tier.T4, Tier.T5, Tier.T6)) {
                walletRepo.credit(conn, player, "stone_" + t.name().toLowerCase(), 50L);
            }
            return null;
        });

        UUID itemId = UUID.randomUUID();
        ItemInstance baseItem = new ItemInstance(
                itemId, player, "wpn_vanguard_greatsword", Rarity.EPIC, Tier.T1,
                new com.ashenrealms.rpg.items.DurabilityState(100, 120),
                0, 0, new SocketState(1, 0, List.of("rune_ruby"))
        );
        TestDatabaseAccess.executeSync(db, conn -> {
            itemRepo.insert(conn, baseItem);
            return null;
        });

        AtomicBoolean forceSuccess = new AtomicBoolean(false);
        TierUpgradeEngine engine = new TierUpgradeEngine(
                coordinator, itemRegistry, enhancementConfig, () -> forceSuccess.get() ? 0.0 : 0.99);

        // Fail 3 times on T1->T2 (pityThreshold=3), then 4th attempt succeeds via Pity even with RNG=0.99!
        int rev = 0;
        for (int i = 0; i < 3; i++) {
            var failOutcome = engine.upgrade(UUID.randomUUID(), player, itemId, rev).get(5, TimeUnit.SECONDS);
            assertTrue(failOutcome.isCommitted());
            assertEquals(Tier.T1, failOutcome.updatedItem().tier());
            assertEquals(rev + 1, failOutcome.updatedItem().revision());
            var feedback = SmithFeedback.describe(failOutcome.txId(), "TIER_UPGRADE", baseItem.templateId(),
                    baseItem.withRevision(rev), failOutcome);
            assertFalse(feedback.success());
            assertTrue(feedback.message().contains("Vẫn ở T1"), feedback.message());
            rev = failOutcome.updatedItem().revision();
        }
        assertEquals(3, TestDatabaseAccess.<Integer>executeSync(db, conn -> pityRepo.getFailCount(conn, player, Tier.T2)).intValue());

        // Pity trigger on 4th attempt -> T2 and pity reset to 0
        UUID pityTx = UUID.randomUUID();
        var pityOutcome = engine.upgrade(pityTx, player, itemId, rev).get(5, TimeUnit.SECONDS);
        assertEquals(Tier.T2, pityOutcome.updatedItem().tier());
        assertEquals(List.of("rune_ruby"), pityOutcome.updatedItem().sockets().socketedRunes());
        assertEquals(0, TestDatabaseAccess.<Integer>executeSync(db, conn -> pityRepo.getFailCount(conn, player, Tier.T2)).intValue());
        assertTrue(SmithFeedback.describe(pityTx, "TIER_UPGRADE", baseItem.templateId(),
                baseItem.withRevision(rev), pityOutcome).success());
        long goldAfterPity = pityOutcome.updatedGold();

        // Retry same txId -> IDEMPOTENT_REPLAY, never rerolls or double-debits
        var retry = engine.upgrade(pityTx, player, itemId, rev).get(5, TimeUnit.SECONDS);
        assertEquals(TransactionCoordinator.TxStatus.IDEMPOTENT_REPLAY, retry.status());
        assertEquals(goldAfterPity, TestDatabaseAccess.<Long>executeSync(db, conn -> charRepo.findGold(conn, player).orElseThrow()).longValue());

        // Advance T2->T3..T6->T7 with deterministic success
        forceSuccess.set(true);
        ItemInstance current = pityOutcome.updatedItem();
        for (Tier expectedNext : List.of(Tier.T3, Tier.T4, Tier.T5, Tier.T6, Tier.T7)) {
            var res = engine.upgrade(UUID.randomUUID(), player, itemId, current.revision()).get(5, TimeUnit.SECONDS);
            assertTrue(res.isCommitted());
            current = res.updatedItem();
            assertEquals(expectedNext, current.tier());
        }

        // T7 reject before debit
        long goldAtT7 = TestDatabaseAccess.executeSync(db, conn -> charRepo.findGold(conn, player).orElseThrow());
        var maxRejected = engine.upgrade(UUID.randomUUID(), player, itemId, current.revision()).get(5, TimeUnit.SECONDS);
        assertEquals(TransactionCoordinator.TxStatus.REJECTED_VALIDATION, maxRejected.status());
        assertEquals(goldAtT7, TestDatabaseAccess.<Long>executeSync(db, conn -> charRepo.findGold(conn, player).orElseThrow()).longValue());
    }

    @Test
    void qa10_qa11_stoneFusion5To1CappedAtT7RepairAndRuneBrokenSocket() throws Exception {
        UUID player = createPlayerWithGold("BlacksmithUser", 10_000L);
        TestDatabaseAccess.executeSync(db, conn -> {
            walletRepo.credit(conn, player, "stone_t1", 5L);
            walletRepo.credit(conn, player, "stone_t7", 5L);
            return null;
        });

        StoneFusionEngine fusion = new StoneFusionEngine(coordinator, itemRegistry, enhancementConfig);
        var fused = fusion.fuse(UUID.randomUUID(), player, Tier.T1).get(5, TimeUnit.SECONDS);
        assertEquals(TransactionCoordinator.TxStatus.COMMITTED_DELIVERED, fused.status());
        assertEquals(0L, TestDatabaseAccess.<Long>executeSync(db, conn -> walletRepo.getBalance(conn, player, "stone_t1")).longValue());
        assertEquals(1L, TestDatabaseAccess.<Long>executeSync(db, conn -> walletRepo.getBalance(conn, player, "stone_t2")).longValue());

        var capped = fusion.fuse(UUID.randomUUID(), player, Tier.T7).get(5, TimeUnit.SECONDS);
        assertEquals(TransactionCoordinator.TxStatus.REJECTED_VALIDATION, capped.status());
        assertEquals(5L, TestDatabaseAccess.<Long>executeSync(db, conn -> walletRepo.getBalance(conn, player, "stone_t7")).longValue());

        // Repair & Rune / Broken Socket
        UUID itemId = UUID.randomUUID();
        ItemInstance damaged = new ItemInstance(
                itemId, player, "armor_ashen_chestplate", Rarity.RARE, Tier.T1,
                new com.ashenrealms.rpg.items.DurabilityState(10, 160),
                0, 0, SocketState.EMPTY
        );
        TestDatabaseAccess.executeSync(db, conn -> {
            itemRepo.insert(conn, damaged);
            return null;
        });

        EquipmentRepairService repairService = new EquipmentRepairService(coordinator, enhancementConfig);
        var repaired = repairService.repair(UUID.randomUUID(), player, itemId, 0).get(5, TimeUnit.SECONDS);
        assertTrue(repaired.isCommitted());
        assertTrue(repaired.updatedItem().durability().isFull());

        AtomicBoolean runeSuccess = new AtomicBoolean(false);
        RuneInfusionService runeService = new RuneInfusionService(
                coordinator, itemRegistry, enhancementConfig, () -> runeSuccess.get() ? 0.0 : 0.99);

        var unlocked = runeService.unlockSocket(UUID.randomUUID(), player, itemId, repaired.updatedItem().revision())
                .get(5, TimeUnit.SECONDS);
        assertEquals(1, unlocked.updatedItem().sockets().unlockedSockets());

        // Fail infusion -> Broken Socket
        var failedInfuse = runeService.infuseRune(
                UUID.randomUUID(), player, itemId, unlocked.updatedItem().revision(), "rune_ruby")
                .get(5, TimeUnit.SECONDS);
        assertEquals(1, failedInfuse.updatedItem().sockets().brokenSockets());
        assertEquals(0, failedInfuse.updatedItem().sockets().unlockedSockets());

        assertTrue(SmithFeedback.describe(repaired.txId(), "REPAIR", damaged.templateId(), damaged, repaired).success());
        assertTrue(SmithFeedback.describe(unlocked.txId(), "UNLOCK_SOCKET", damaged.templateId(),
                repaired.updatedItem(), unlocked).success());
        var miss = SmithFeedback.describe(failedInfuse.txId(), "INFUSE_RUNE", "rune_ruby",
                unlocked.updatedItem(), failedInfuse);
        assertFalse(miss.success());
        assertTrue(miss.message().contains("hỏng một ô Rune"), miss.message());

        // Repair broken socket, then succeed infusion
        var repairedSocket = runeService.repairBrokenSocket(
                UUID.randomUUID(), player, itemId, failedInfuse.updatedItem().revision())
                .get(5, TimeUnit.SECONDS);
        assertEquals(0, repairedSocket.updatedItem().sockets().brokenSockets());
        assertEquals(1, repairedSocket.updatedItem().sockets().unlockedSockets());

        runeSuccess.set(true);
        var infused = runeService.infuseRune(
                UUID.randomUUID(), player, itemId, repairedSocket.updatedItem().revision(), "rune_ruby")
                .get(5, TimeUnit.SECONDS);
        assertTrue(SmithFeedback.describe(repairedSocket.txId(), "REPAIR_BROKEN_SOCKET", damaged.templateId(),
                failedInfuse.updatedItem(), repairedSocket).success());
        assertTrue(SmithFeedback.describe(infused.txId(), "INFUSE_RUNE", "rune_ruby",
                repairedSocket.updatedItem(), infused).success());
        assertEquals(List.of("rune_ruby"), infused.updatedItem().sockets().socketedRunes());
    }
}

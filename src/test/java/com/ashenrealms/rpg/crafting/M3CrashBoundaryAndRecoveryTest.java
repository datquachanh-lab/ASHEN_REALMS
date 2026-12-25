package com.ashenrealms.rpg.crafting;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.character.CharacterManager;
import com.ashenrealms.rpg.character.ProgressionRuleConfig;
import com.ashenrealms.rpg.character.SelectionResult;
import com.ashenrealms.rpg.character.SessionRegistry;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.combat.CombatClock;
import com.ashenrealms.rpg.combat.CombatLife;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.database.CharacterRepository;
import com.ashenrealms.rpg.database.DatabaseManager;
import com.ashenrealms.rpg.database.DurabilityDeathLedger;
import com.ashenrealms.rpg.database.EquipmentRepository;
import com.ashenrealms.rpg.database.ItemInstanceRepository;
import com.ashenrealms.rpg.database.ItemTransactionLedger;
import com.ashenrealms.rpg.database.MaterialWalletRepository;
import com.ashenrealms.rpg.database.PityRepository;
import com.ashenrealms.rpg.items.EquipmentManager;
import com.ashenrealms.rpg.items.EquipmentSlot;
import com.ashenrealms.rpg.items.ItemConfigLoader;
import com.ashenrealms.rpg.items.ItemInstance;
import com.ashenrealms.rpg.items.ItemRegistry;
import com.ashenrealms.rpg.items.Rarity;
import com.ashenrealms.rpg.items.Tier;
import com.ashenrealms.rpg.listeners.EquipmentDurabilityExtension;
import com.ashenrealms.rpg.listeners.PaperCombat;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.resources.ResourceManager;
import com.ashenrealms.rpg.resources.ResourceMaxChangePolicy;
import com.ashenrealms.rpg.stats.CharacterStats;
import com.ashenrealms.rpg.stats.ClassModifierRegistry;
import com.ashenrealms.rpg.stats.RaceModifierRegistry;
import com.ashenrealms.rpg.stats.StatConfig;
import com.ashenrealms.rpg.stats.StatManager;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.io.InputStream;
import java.nio.file.Path;
import java.time.Clock;
import java.time.Instant;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.ExecutionException;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.logging.Logger;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.junit.jupiter.api.Assertions.fail;

/**
 * Task 3: Comprehensive Crash Boundary, Idempotent Delivery, and Runtime CombatLife Durable Death Token Tests.
 * Pure-Java JUnit 5, zero Thread.sleep.
 */
class M3CrashBoundaryAndRecoveryTest {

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
    private EquipmentManager equipmentManager;
    private StatManager statManager;
    private TransactionCoordinator coordinator;

    @BeforeEach
    void setUp() throws Exception {
        logger = Logger.getLogger("m3-crash-test");
        logger.setUseParentHandlers(false);
        dbPath = tempDir.resolve("crash_test.db");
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
             InputStream recipes = getClass().getClassLoader().getResourceAsStream("config/recipes.yml")) {
            itemRegistry = ItemConfigLoader.loadFromStreams(items, runes);
            recipeRegistry = CraftingConfigLoader.loadRecipes(recipes);
        }

        equipmentManager = new EquipmentManager(itemRegistry);
        statManager = new StatManager(
                StatConfig.defaults(),
                RaceModifierRegistry.blueprintDefaults(),
                ClassModifierRegistry.blueprintDefaults()
        );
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

    @Test
    void crashBeforeCommitRollsBackCompletely() throws Exception {
        UUID player = seedPlayer("CrashBefore", 1000L, "mat_floor_01", 10, "mat_floor_02", 10);
        DualMaterialCraftingEngine engine = new DualMaterialCraftingEngine(coordinator, itemRegistry, recipeRegistry);

        coordinator.setCheckpointListenerForTest((cp, txId) -> {
            if (cp == TransactionCoordinator.TxCheckpoint.BEFORE_COMMIT) {
                throw new IllegalStateException("Simulated crash before commit");
            }
        });

        UUID txId = UUID.randomUUID();
        TransactionCoordinator.TxOutcome outcome = engine.craft(
                txId, player, "recipe_wpn_vanguard_greatsword", Tier.T1, (owner, rec) -> true
        ).get(5, TimeUnit.SECONDS);

        assertEquals(TransactionCoordinator.TxStatus.ROLLED_BACK, outcome.status());
        assertEquals(1000L, charManager.getCached(player).orElseThrow().getGold());
        assertTrue(db.executeSyncWithTimeout(conn -> itemRepo.findByOwner(conn, player), 2000L).isEmpty());
        long matBalance = db.executeSyncWithTimeout(conn -> walletRepo.getBalance(conn, player, "mat_floor_01"), 2000L);
        assertEquals(10L, matBalance);
    }

    @Test
    void crashAfterCommitBeforeDeliveryReconcilesOnceOnRestart() throws Exception {
        UUID player = seedPlayer("CrashAfterCommit", 1000L, "mat_floor_01", 10, "mat_floor_02", 10);
        DualMaterialCraftingEngine engine = new DualMaterialCraftingEngine(coordinator, itemRegistry, recipeRegistry);

        coordinator.setCheckpointListenerForTest((cp, txId) -> {
            if (cp == TransactionCoordinator.TxCheckpoint.AFTER_COMMIT_BEFORE_DELIVERY) {
                throw new IllegalStateException("Simulated crash after commit before delivery");
            }
        });

        UUID txId = UUID.randomUUID();
        assertThrows(ExecutionException.class, () -> engine.craft(
                txId, player, "recipe_wpn_vanguard_greatsword", Tier.T1, (owner, rec) -> true
        ).get(5, TimeUnit.SECONDS));

        // Simulated restart: reopen DB + coordinator and reconcile pending delivery
        db.shutdown();
        db = new DatabaseManager(dbPath.toFile(), DatabaseManager.m3Migrations(), logger);
        db.initialize();
        TransactionCoordinator restarted = new TransactionCoordinator(
                db, null, charRepo, itemRepo, walletRepo, ledger, pityRepo, equipmentManager, statManager, FIXED_CLOCK);

        Set<String> inventory = new HashSet<>();
        AtomicInteger grants = new AtomicInteger();
        List<UUID> reconciled = restarted.reconcilePendingDeliveries(player, (owner, rec) -> {
            if (inventory.add(rec.payloadJson())) {
                grants.incrementAndGet();
            }
            return true;
        }).get(5, TimeUnit.SECONDS);

        assertEquals(List.of(txId), reconciled);
        assertEquals(1, grants.get());
        assertTrue(restarted.reconcilePendingDeliveries(player, (owner, rec) -> true).get(5, TimeUnit.SECONDS).isEmpty());
    }

    @Test
    void crashAfterDeliveryBeforeAckIsIdempotentAcrossReconcile() throws Exception {
        UUID player = seedPlayer("CrashBeforeAck", 1000L, "mat_floor_01", 10, "mat_floor_02", 10);
        DualMaterialCraftingEngine engine = new DualMaterialCraftingEngine(coordinator, itemRegistry, recipeRegistry);

        Set<String> projectedInstances = new HashSet<>();
        AtomicInteger actualItemSpawns = new AtomicInteger();

        coordinator.setCheckpointListenerForTest((cp, txId) -> {
            if (cp == TransactionCoordinator.TxCheckpoint.AFTER_DELIVERY_BEFORE_ACK) {
                throw new IllegalStateException("Simulated crash after delivery before ack");
            }
        });

        UUID txId = UUID.randomUUID();
        assertThrows(ExecutionException.class, () -> engine.craft(
                txId, player, "recipe_wpn_vanguard_greatsword", Tier.T1, (owner, rec) -> {
                    String inst = extractField(rec.payloadJson(), "instanceId");
                    if (projectedInstances.add(inst)) {
                        actualItemSpawns.incrementAndGet();
                    }
                    return true;
                }
        ).get(5, TimeUnit.SECONDS));

        assertEquals(1, actualItemSpawns.get());

        // Clear listener and reconcile: idempotent projection must NOT spawn a 2nd item, and MUST mark DELIVERED
        coordinator.setCheckpointListenerForTest((cp, id) -> {});
        List<UUID> acked = coordinator.reconcilePendingDeliveries(player, (owner, rec) -> {
            String inst = extractField(rec.payloadJson(), "instanceId");
            if (projectedInstances.add(inst)) {
                actualItemSpawns.incrementAndGet();
            }
            return true;
        }).get(5, TimeUnit.SECONDS);

        assertEquals(List.of(txId), acked);
        assertEquals(1, actualItemSpawns.get(), "Idempotent delivery must never duplicate ItemStack");
        assertEquals(ItemTransactionLedger.TxState.DELIVERED,
                db.executeSyncWithTimeout(conn -> ledger.findByTxId(conn, txId).orElseThrow().state(), 2000L));
    }

    @Test
    void crashAfterAckBeforePlayerSaveAndDuplicateTxMismatch() throws Exception {
        UUID player = seedPlayer("CrashAfterAck", 1000L, "mat_floor_01", 10, "mat_floor_02", 10);
        DualMaterialCraftingEngine engine = new DualMaterialCraftingEngine(coordinator, itemRegistry, recipeRegistry);

        AtomicBoolean ackHookHit = new AtomicBoolean(false);
        coordinator.setCheckpointListenerForTest((cp, txId) -> {
            if (cp == TransactionCoordinator.TxCheckpoint.AFTER_ACK_BEFORE_SAVE) {
                ackHookHit.set(true);
            }
        });

        UUID txId = UUID.randomUUID();
        TransactionCoordinator.TxOutcome first = engine.craft(
                txId, player, "recipe_wpn_vanguard_greatsword", Tier.T1, (owner, rec) -> true
        ).get(5, TimeUnit.SECONDS);
        assertTrue(ackHookHit.get());
        assertEquals(TransactionCoordinator.TxStatus.COMMITTED_DELIVERED, first.status());

        // Same txId + same action -> IDEMPOTENT_REPLAY
        TransactionCoordinator.TxOutcome replay = engine.craft(
                txId, player, "recipe_wpn_vanguard_greatsword", Tier.T1, (owner, rec) -> true
        ).get(5, TimeUnit.SECONDS);
        assertEquals(TransactionCoordinator.TxStatus.IDEMPOTENT_REPLAY, replay.status());

        // Same txId + different action -> REJECTED_VALIDATION
        TransactionCoordinator.TxOutcome mismatch = coordinator.executeAsync(
                txId, player, "DIFFERENT_ACTION",
                conn -> new TransactionCoordinator.WorkResult("{}", null, null),
                (owner, rec) -> true
        ).get(5, TimeUnit.SECONDS);
        assertEquals(TransactionCoordinator.TxStatus.REJECTED_VALIDATION, mismatch.status());
    }

    @Test
    void runtimeCombatLifeDeathIdDurableDedupAcrossRestart() throws Exception {
        UUID player = seedPlayer("RuntimeDeath", 500L, "mat_floor_01", 0, "mat_floor_02", 0);
        ItemInstance sword = ItemInstance.createNew(
                UUID.randomUUID(), player, itemRegistry.requireTemplate("wpn_vanguard_greatsword"), Rarity.RARE)
                .withTier(Tier.T3);
        db.executeSyncWithTimeout(conn -> {
            itemRepo.insert(conn, sword);
            equipmentRepo.equip(conn, player, EquipmentSlot.WEAPON, sword.instanceId());
            return null;
        }, 2000L);
        CharacterData charData = charManager.getCached(player).orElseThrow();
        equipmentManager.equip(charData, EquipmentSlot.WEAPON, sword);

        // Real runtime CombatLife + PaperCombat.Contributions
        CombatClock clock = new CombatClock(() -> 1_000_000_000L);
        ResourceManager resourceManager = new ResourceManager(ResourceMaxChangePolicy.CLAMP_CURRENT);
        CharacterStats stats = statManager.recalculate(charData, 1L);
        long epoch = charManager.sessions().currentEpoch(player);
        SessionKey sessionKey = new SessionKey(player, epoch);
        resourceManager.initializeOrSync(player, stats);
        CombatLife combatLife = new CombatLife(charManager.sessions(), resourceManager, clock);
        assertTrue(combatLife.enter(sessionKey));

        PaperCombat.Contributions contributions = new PaperCombat.Contributions(combatLife::deathId);
        EquipmentDurabilityExtension ext = new EquipmentDurabilityExtension(
                db, equipmentManager, itemRepo, equipmentRepo, deathLedger, combatLife::deathId, 10, logger);
        ext.register(contributions);

        // Real runtime death claim generates deathId = 1
        long runtimeDeathId = combatLife.claim(sessionKey);
        assertTrue(runtimeDeathId > 0L);
        ext.captureAtDeathClaim(sessionKey);

        int expectedDurability = sword.durability().max() - 10;
        // First recovery applies -10 durability
        assertTrue(combatLife.recover(sessionKey, () -> contributions.durability(sessionKey)));
        int afterDeathDurability = db.executeSyncWithTimeout(
                conn -> itemRepo.findById(conn, sword.instanceId()).orElseThrow().durability().current(), 2000L);
        assertEquals(expectedDurability, afterDeathDurability);

        // Simulate server restart with new DB manager & new Contributions instance, replaying the SAME runtimeDeathId
        db.shutdown();
        db = new DatabaseManager(dbPath.toFile(), DatabaseManager.m3Migrations(), logger);
        db.initialize();
        EquipmentDurabilityExtension restartedExt = new EquipmentDurabilityExtension(
                db, equipmentManager, itemRepo, equipmentRepo, new DurabilityDeathLedger(FIXED_CLOCK),
                ignored -> runtimeDeathId, 10, logger);
        PaperCombat.Contributions restartedContrib = new PaperCombat.Contributions(ignored -> runtimeDeathId);
        restartedExt.register(restartedContrib);

        restartedContrib.durability(sessionKey);
        int afterRestartDurability = db.executeSyncWithTimeout(
                conn -> itemRepo.findById(conn, sword.instanceId()).orElseThrow().durability().current(), 2000L);
        assertEquals(expectedDurability, afterRestartDurability,
                "Restarted recovery with same runtime deathId must NOT decrement durability twice");
    }

    @Test
    void crash05DeliveredBeforeInventorySaveReconcilesWithoutDoubleDebit() throws Exception {
        UUID player = seedPlayer("Crash05", 500L, "mat_floor_01", 10L, "mat_floor_02", 10L);
        DualMaterialCraftingEngine engine = new DualMaterialCraftingEngine(coordinator, itemRegistry, recipeRegistry);
        UUID txId = UUID.randomUUID();
        Set<UUID> preDeliverySnapshot = new LinkedHashSet<>();
        List<UUID> liveBagBeforeCrash = new ArrayList<>();

        TransactionCoordinator.TxOutcome outcome = engine.craft(
                txId, player, "recipe_wpn_vanguard_greatsword", Tier.T1,
                (owner, rec) -> {
                    UUID instId = UUID.fromString(extractInstanceIdFromJson(rec.payloadJson()));
                    liveBagBeforeCrash.add(instId);
                    return true;
                }
        ).get(5, TimeUnit.SECONDS);

        assertEquals(TransactionCoordinator.TxStatus.COMMITTED_DELIVERED, outcome.status());
        assertEquals(1, liveBagBeforeCrash.size());
        UUID craftedInstanceId = liveBagBeforeCrash.get(0);

        // Simulate crash AFTER DELIVERED ack in SQLite, BEFORE player inventory was saved:
        // Reopen persistent DB, restore player inventory from preDeliverySnapshot (missing craftedInstanceId)
        db.shutdown();
        db = new DatabaseManager(dbPath.toFile(), DatabaseManager.m3Migrations(), logger);
        db.initialize();
        CharacterManager restartedCharMgr = CharacterManager.open(db, charRepo, ProgressionRuleConfig.defaults(), logger, tempDir.resolve("char_rec_cr01"));
        restartedCharMgr.loadPlayer(player, "Crash05").get(5, TimeUnit.SECONDS);
        TransactionCoordinator restarted = new TransactionCoordinator(
                db, restartedCharMgr, charRepo, itemRepo, walletRepo, ledger, pityRepo, equipmentManager, statManager, FIXED_CLOCK);

        List<UUID> reconciled = restarted.reconcilePendingDeliveries(
                player,
                preDeliverySnapshot::contains,
                (owner, rec) -> {
                    UUID instId = UUID.fromString(extractInstanceIdFromJson(rec.payloadJson()));
                    preDeliverySnapshot.add(instId);
                    return true;
                }
        ).get(5, TimeUnit.SECONDS);

        assertEquals(List.of(txId), reconciled);
        assertEquals(1, preDeliverySnapshot.size());
        assertTrue(preDeliverySnapshot.contains(craftedInstanceId));

        // Second reconcile after inventory now has the item must be a no-op
        List<UUID> secondReconcile = restarted.reconcilePendingDeliveries(
                player,
                preDeliverySnapshot::contains,
                (owner, rec) -> {
                    fail("Must not re-deliver item already present in restored inventory");
                    return true;
                }
        ).get(5, TimeUnit.SECONDS);
        assertTrue(secondReconcile.isEmpty());

        // Gold, materials, and ItemInstance count remain debited/created exactly once
        assertEquals(350L, restartedCharMgr.getCached(player).orElseThrow().getGold());
        assertEquals(6L, db.executeSyncWithTimeout(
                conn -> walletRepo.getBalance(conn, player, "mat_floor_01"), 2000L).longValue());
        assertEquals(8L, db.executeSyncWithTimeout(
                conn -> walletRepo.getBalance(conn, player, "mat_floor_02"), 2000L).longValue());
        assertEquals(1, db.executeSyncWithTimeout(
                conn -> itemRepo.findByOwner(conn, player).size(), 2000L).intValue());
    }

    @Test
    void crash06DeathAfterFullRuntimeRestartGeneratesNewMonotonicDeathIdAndAppliesDurabilityOnce() throws Exception {
        UUID player = seedPlayer("Crash06", 500L, "mat_floor_01", 0, "mat_floor_02", 0);
        ItemInstance sword = ItemInstance.createNew(
                UUID.randomUUID(), player, itemRegistry.requireTemplate("wpn_vanguard_greatsword"), Rarity.RARE)
                .withTier(Tier.T3);
        db.executeSyncWithTimeout(conn -> {
            itemRepo.insert(conn, sword);
            equipmentRepo.equip(conn, player, EquipmentSlot.WEAPON, sword.instanceId());
            return null;
        }, 2000L);
        CharacterData charData1 = charManager.getCached(player).orElseThrow();
        equipmentManager.equip(charData1, EquipmentSlot.WEAPON, sword);

        CombatClock clock1 = new CombatClock(() -> 1_000_000_000L);
        ResourceManager rm1 = new ResourceManager(ResourceMaxChangePolicy.CLAMP_CURRENT);
        CharacterStats stats1 = statManager.recalculate(charData1, 1L);
        SessionKey session1 = new SessionKey(player, charManager.sessions().currentEpoch(player));
        rm1.initializeOrSync(player, stats1);
        CombatLife life1 = new CombatLife(charManager.sessions(), rm1, clock1);
        assertTrue(life1.enter(session1));

        PaperCombat.Contributions contrib1 = new PaperCombat.Contributions(life1::deathId);
        EquipmentDurabilityExtension ext1 = new EquipmentDurabilityExtension(
                db, equipmentManager, itemRepo, equipmentRepo, deathLedger, life1::deathId, 10, logger);
        ext1.register(contrib1);

        long deathId1 = life1.claim(session1);
        assertTrue(deathId1 > 0L);
        ext1.captureAtDeathClaim(session1);
        assertTrue(life1.recover(session1, () -> contrib1.durability(session1)));

        int afterDeath1 = db.executeSyncWithTimeout(
                conn -> itemRepo.findById(conn, sword.instanceId()).orElseThrow().durability().current(), 2000L);
        assertEquals(sword.durability().max() - 10, afterDeath1);

        // Full runtime + DB restart: recreate DatabaseManager, SessionRegistry, ResourceManager, CombatLife, EquipmentManager
        db.shutdown();
        db = new DatabaseManager(dbPath.toFile(), DatabaseManager.m3Migrations(), logger);
        db.initialize();
        DurabilityDeathLedger ledger2 = new DurabilityDeathLedger(FIXED_CLOCK);
        long maxPersisted = db.executeSyncWithTimeout(ledger2::maxLastDeathId, 2000L);
        CombatLife.ensureDeathSequenceAtLeast(maxPersisted);

        EquipmentManager eqMgr2 = new EquipmentManager(itemRegistry);
        ItemInstance loadedSword = db.executeSyncWithTimeout(
                conn -> itemRepo.findById(conn, sword.instanceId()).orElseThrow(), 2000L);
        CharacterData charData2 = new CharacterData(player, "Crash06", Race.HUMAN, PlayerClass.VANGUARD, 1, 0L, 1, 500L, null, true, 1L, 1L);
        eqMgr2.equip(charData2, EquipmentSlot.WEAPON, loadedSword);

        CharacterManager charMgr2 = CharacterManager.open(db, charRepo, ProgressionRuleConfig.defaults(), logger, tempDir.resolve("char_rec_cr02"));
        charMgr2.loadPlayer(player, "Crash06").get(5, TimeUnit.SECONDS);
        long epoch2 = charMgr2.sessions().currentEpoch(player);
        SessionKey session2 = new SessionKey(player, epoch2);
        ResourceManager rm2 = new ResourceManager(ResourceMaxChangePolicy.CLAMP_CURRENT);
        rm2.initializeOrSync(player, stats1);
        CombatLife life2 = new CombatLife(charMgr2.sessions(), rm2, new CombatClock(() -> 2_000_000_000L));
        assertTrue(life2.enter(session2));

        // 1) Replaying old deathId1 must NOT deduct durability again
        EquipmentDurabilityExtension replayExt = new EquipmentDurabilityExtension(
                db, eqMgr2, itemRepo, equipmentRepo, ledger2, ignored -> deathId1, 10, logger);
        PaperCombat.Contributions replayContrib = new PaperCombat.Contributions(ignored -> deathId1);
        replayExt.register(replayContrib);
        replayContrib.durability(session2);
        assertEquals(afterDeath1, db.executeSyncWithTimeout(
                conn -> itemRepo.findById(conn, sword.instanceId()).orElseThrow().durability().current(), 2000L).intValue());

        // 2) New death on recreated CombatLife must generate deathId2 > deathId1 and deduct durability ONCE
        PaperCombat.Contributions contrib2 = new PaperCombat.Contributions(life2::deathId);
        EquipmentDurabilityExtension ext2 = new EquipmentDurabilityExtension(
                db, eqMgr2, itemRepo, equipmentRepo, ledger2, life2::deathId, 10, logger);
        ext2.register(contrib2);
        long deathId2 = life2.claim(session2);
        assertTrue(deathId2 > deathId1, "Post-restart deathId2 must be strictly > persisted deathId1");
        ext2.captureAtDeathClaim(session2);
        assertTrue(life2.recover(session2, () -> contrib2.durability(session2)));

        int afterDeath2 = db.executeSyncWithTimeout(
                conn -> itemRepo.findById(conn, sword.instanceId()).orElseThrow().durability().current(), 2000L);
        assertEquals(afterDeath1 - 10, afterDeath2);
    }

    private static String extractInstanceIdFromJson(String json) {
        Matcher m = Pattern.compile("\"instanceId\"\\s*:\\s*\"([0-9a-fA-F\\-]{36})\"").matcher(json);
        if (!m.find()) {
            throw new IllegalStateException("No instanceId in payload: " + json);
        }
        return m.group(1);
    }

    private UUID seedPlayer(String name, long gold, String matA, long qtyA, String matB, long qtyB) throws Exception {
        UUID uuid = UUID.nameUUIDFromBytes(name.getBytes());
        assertTrue(charManager.loadPlayer(uuid, name).get(5, TimeUnit.SECONDS).isEmpty());
        assertEquals(SelectionResult.SUCCESS, charManager.selectRace(uuid, name, Race.HUMAN).get(5, TimeUnit.SECONDS));
        assertTrue(charManager.setTutorialCompleted(uuid, true).get(5, TimeUnit.SECONDS));
        assertEquals(SelectionResult.SUCCESS, charManager.selectClass(uuid, PlayerClass.VANGUARD).get(5, TimeUnit.SECONDS));
        if (gold > 0) {
            assertEquals(CharacterManager.GoldMutationStatus.SUCCESS,
                    charManager.creditGoldAsync(uuid, gold).get(5, TimeUnit.SECONDS).status());
        }
        db.executeSyncWithTimeout(conn -> {
            if (qtyA > 0) walletRepo.credit(conn, uuid, matA, qtyA);
            if (qtyB > 0) walletRepo.credit(conn, uuid, matB, qtyB);
            return null;
        }, 2000L);
        return uuid;
    }

    private static String extractField(String json, String field) {
        String key = "\"" + field + "\":\"";
        int idx = json.indexOf(key);
        int start = idx + key.length();
        int end = json.indexOf('"', start);
        return json.substring(start, end);
    }
}

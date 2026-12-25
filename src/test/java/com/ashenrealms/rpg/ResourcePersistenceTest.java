package com.ashenrealms.rpg;

import com.ashenrealms.rpg.database.TestDatabaseAccess;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.character.CharacterManager;
import com.ashenrealms.rpg.character.ProgressionRuleConfig;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.database.CharacterRepository;
import com.ashenrealms.rpg.database.DatabaseManager;
import com.ashenrealms.rpg.database.ResourceRepository;
import com.ashenrealms.rpg.database.V1InitialSchemaMigration;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.resources.CharacterResources;
import com.ashenrealms.rpg.resources.ResourceManager;
import com.ashenrealms.rpg.resources.ResourceMaxChangePolicy;
import com.ashenrealms.rpg.resources.ResourceOperationResult;
import com.ashenrealms.rpg.resources.ResourceSnapshot;
import com.ashenrealms.rpg.resources.ResourceType;
import com.ashenrealms.rpg.resources.RetryPolicy;
import com.ashenrealms.rpg.resources.StoredResources;
import com.ashenrealms.rpg.stats.CharacterStats;
import com.ashenrealms.rpg.stats.ClassModifierRegistry;
import com.ashenrealms.rpg.stats.RaceModifierRegistry;
import com.ashenrealms.rpg.stats.StatConfig;
import com.ashenrealms.rpg.stats.StatManager;
import com.ashenrealms.rpg.stats.StatModifier;
import com.ashenrealms.rpg.stats.StatModifierSource;
import com.ashenrealms.rpg.resources.ResourceModifier;
import com.ashenrealms.rpg.stats.ModifierOperation;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.io.File;
import java.nio.file.Path;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import java.time.Clock;
import java.time.Instant;
import java.time.ZoneId;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicLong;
import java.util.concurrent.atomic.AtomicReference;
import java.util.logging.Logger;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * Comprehensive Option A resource persistence test suite covering schema v2 migration,
 * save/load, logout/relogin, restart persistence, max-change policies, corrupted row
 * sanitization, write failures, concurrency, and stale-overwrite prevention.
 */
class ResourcePersistenceTest {

    private static final Logger TEST_LOGGER = Logger.getLogger("ResourcePersistenceTest");

    @TempDir
    Path tempDir;

    private DatabaseManager databaseManager;

    @AfterEach
    void tearDown() {
        if (databaseManager != null) {
            databaseManager.shutdown();
            databaseManager = null;
        }
    }

    @Test
    void firstTimeCharacterResourceInitialization() throws SQLException {
        File dbFile = tempDir.resolve("first_init.db").toFile();
        databaseManager = new DatabaseManager(dbFile, TEST_LOGGER);
        databaseManager.initialize();

        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        StatManager statManager = newStatManager();
        ResourceManager resourceManager = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT, databaseManager, resRepo, TEST_LOGGER);

        UUID uuid = UUID.randomUUID();
        CharacterData data = CharacterData.createNew(uuid, "FirstHero", Race.HIGH_ELF, 1, 1000L);
        insertPlayer(charRepo, data);

        CharacterStats stats = statManager.recalculate(data);
        CharacterResources initialized = resourceManager.loadOrInitializeAsync(uuid, stats, true).join();

        assertEquals(98.0, initialized.getCurrent(ResourceType.HP), 1e-6);
        assertEquals(52.5, initialized.getCurrent(ResourceType.MP), 1e-6);
        assertEquals(100.0, initialized.getCurrent(ResourceType.STA), 1e-6);
        assertEquals(50.0, initialized.getCurrent(ResourceType.POISE), 1e-6);
        assertFalse(resourceManager.isDirty(uuid), "Initial persisted row must start clean");

        Optional<StoredResources> storedOpt = TestDatabaseAccess.executeSync(databaseManager, conn -> resRepo.findByUuid(conn, uuid));
        assertTrue(storedOpt.isPresent(), "First-time load must create character_resources row");
        assertEquals(98.0, storedOpt.get().currentHp(), 1e-6);
        assertEquals(52.5, storedOpt.get().currentMp(), 1e-6);
    }

    @Test
    void saveAllFourResources() throws SQLException {
        File dbFile = tempDir.resolve("save_all_four.db").toFile();
        databaseManager = new DatabaseManager(dbFile, TEST_LOGGER);
        databaseManager.initialize();

        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        UUID uuid = UUID.randomUUID();
        insertPlayer(charRepo, CharacterData.createNew(uuid, "RangerOne", Race.HUMAN, 1, 1000L));

        StoredResources saved = new StoredResources(uuid, 64.5, 19.25, 42.0, 12.75, 123456L);
        TestDatabaseAccess.executeSync(databaseManager, conn -> {
            resRepo.upsert(conn, saved);
            return null;
        });

        StoredResources loaded = TestDatabaseAccess.executeSync(databaseManager, conn -> resRepo.findByUuid(conn, uuid)).orElseThrow();
        assertEquals(64.5, loaded.currentHp(), 1e-6);
        assertEquals(19.25, loaded.currentMp(), 1e-6);
        assertEquals(42.0, loaded.currentSta(), 1e-6);
        assertEquals(12.75, loaded.currentPoise(), 1e-6);
        assertEquals(123456L, loaded.updatedAt());
    }

    @Test
    void loadAllFourResources() throws SQLException {
        File dbFile = tempDir.resolve("load_all_four.db").toFile();
        databaseManager = new DatabaseManager(dbFile, TEST_LOGGER);
        databaseManager.initialize();

        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        StatManager statManager = newStatManager();
        ResourceManager resourceManager = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT, databaseManager, resRepo, TEST_LOGGER);

        UUID uuid = UUID.randomUUID();
        CharacterData data = CharacterData.createNew(uuid, "Ward", Race.DWARF, 1, 1000L);
        insertPlayer(charRepo, data);
        TestDatabaseAccess.executeSync(databaseManager, conn -> {
            resRepo.upsert(conn, new StoredResources(uuid, 71.0, 31.5, 55.25, 18.0, 2000L));
            return null;
        });

        CharacterStats stats = statManager.recalculate(data);
        CharacterResources loaded = resourceManager.loadOrInitializeAsync(uuid, stats, true).join();
        assertEquals(71.0, loaded.getCurrent(ResourceType.HP), 1e-6);
        assertEquals(31.5, loaded.getCurrent(ResourceType.MP), 1e-6);
        assertEquals(55.25, loaded.getCurrent(ResourceType.STA), 1e-6);
        assertEquals(18.0, loaded.getCurrent(ResourceType.POISE), 1e-6);
    }

    @Test
    void logoutAndReloginPersistence() throws SQLException {
        File dbFile = tempDir.resolve("logout_relogin.db").toFile();
        databaseManager = new DatabaseManager(dbFile, TEST_LOGGER);
        databaseManager.initialize();

        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        StatManager statManager = newStatManager();
        ResourceManager resourceManager = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT, databaseManager, resRepo, TEST_LOGGER);

        UUID uuid = UUID.randomUUID();
        CharacterData data = CharacterData.createNew(uuid, "Relogger", Race.HUMAN, 1, 1000L);
        insertPlayer(charRepo, data);

        CharacterStats stats = statManager.recalculate(data);
        resourceManager.loadOrInitializeAsync(uuid, stats, true).join();

        assertEquals(ResourceOperationResult.SUCCESS, resourceManager.consume(uuid, ResourceType.HP, 35.0));
        assertEquals(ResourceOperationResult.SUCCESS, resourceManager.consume(uuid, ResourceType.MP, 22.0));
        assertEquals(ResourceOperationResult.SUCCESS, resourceManager.consume(uuid, ResourceType.STA, 48.0));
        assertEquals(ResourceOperationResult.SUCCESS, resourceManager.consume(uuid, ResourceType.POISE, 19.0));

        // Logout & immediately relogin: sequential worker execution ensures logout save commits before load reads
        CompletableFuture<Void> unload = resourceManager.unloadAndSaveAsync(uuid);
        CompletableFuture<CharacterResources> reload = resourceManager.loadOrInitializeAsync(uuid, stats, true);
        CompletableFuture.allOf(unload, reload).join();

        ResourceSnapshot snap = resourceManager.getSnapshot(uuid).orElseThrow();
        assertEquals(65.0, snap.getCurrent(ResourceType.HP), 1e-6);
        assertEquals(28.0, snap.getCurrent(ResourceType.MP), 1e-6);
        assertEquals(52.0, snap.getCurrent(ResourceType.STA), 1e-6);
        assertEquals(31.0, snap.getCurrent(ResourceType.POISE), 1e-6);
    }

    @Test
    void restartPersistenceAcrossDatabaseReopen() throws SQLException {
        File dbFile = tempDir.resolve("restart_persist.db").toFile();
        databaseManager = new DatabaseManager(dbFile, TEST_LOGGER);
        databaseManager.initialize();

        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        StatManager statManager = newStatManager();
        ResourceManager resourceManager = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT, databaseManager, resRepo, TEST_LOGGER);

        UUID uuid = UUID.randomUUID();
        CharacterData data = CharacterData.createNew(uuid, "RestartHero", Race.HIGH_ELF, 1, 1000L);
        insertPlayer(charRepo, data);

        CharacterStats stats = statManager.recalculate(data);
        resourceManager.loadOrInitializeAsync(uuid, stats, true).join();
        assertEquals(ResourceOperationResult.SUCCESS, resourceManager.consume(uuid, ResourceType.HP, 48.0));
        assertEquals(ResourceOperationResult.SUCCESS, resourceManager.consume(uuid, ResourceType.MP, 20.5));
        assertEquals(ResourceOperationResult.SUCCESS, resourceManager.consume(uuid, ResourceType.STA, 33.0));
        assertEquals(ResourceOperationResult.SUCCESS, resourceManager.consume(uuid, ResourceType.POISE, 40.0));

        // Simulate server shutdown flush
        databaseManager.shutdownWithFlush(resourceManager::saveAllBlocking);

        // Simulate full server restart with new DatabaseManager & ResourceManager
        databaseManager = new DatabaseManager(dbFile, TEST_LOGGER);
        databaseManager.initialize();
        ResourceManager restartedManager = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT, databaseManager, new ResourceRepository(), TEST_LOGGER);

        CharacterResources reloaded = restartedManager.loadOrInitializeAsync(uuid, stats, true).join();
        assertEquals(50.0, reloaded.getCurrent(ResourceType.HP), 1e-6);
        assertEquals(32.0, reloaded.getCurrent(ResourceType.MP), 1e-6);
        assertEquals(67.0, reloaded.getCurrent(ResourceType.STA), 1e-6);
        assertEquals(10.0, reloaded.getCurrent(ResourceType.POISE), 1e-6);
    }

    @Test
    void maxResourceIncreasePreservesCurrent() throws SQLException {
        File dbFile = tempDir.resolve("max_increase.db").toFile();
        databaseManager = new DatabaseManager(dbFile, TEST_LOGGER);
        databaseManager.initialize();

        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        StatManager statManager = newStatManager();
        ResourceManager resourceManager = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT, databaseManager, resRepo, TEST_LOGGER);

        UUID uuid = UUID.randomUUID();
        CharacterData data = CharacterData.createNew(uuid, "BoostMax", Race.HUMAN, 1, 1000L);
        insertPlayer(charRepo, data);

        CharacterStats initialStats = statManager.recalculate(data);
        resourceManager.loadOrInitializeAsync(uuid, initialStats, true).join();
        assertEquals(ResourceOperationResult.SUCCESS, resourceManager.consume(uuid, ResourceType.HP, 60.0)); // 40/100
        resourceManager.unloadAndSaveAsync(uuid).join();

        // Increase max HP to 150 while offline / before next login -> current must stay 40 (NO auto-refill)
        statManager.addCustomResourceModifier(
                uuid,
                new ResourceModifier("bonus_hp", StatModifierSource.EQUIPMENT, ResourceType.HP, ModifierOperation.FLAT, 50.0)
        );
        CharacterStats increasedStats = statManager.recalculate(data);
        CharacterResources reloaded = resourceManager.loadOrInitializeAsync(uuid, increasedStats, true).join();

        assertEquals(150.0, reloaded.getMax(ResourceType.HP), 1e-6);
        assertEquals(40.0, reloaded.getCurrent(ResourceType.HP), 1e-6);
    }

    @Test
    void maxResourceDecreaseClampsCurrentAndPersists() throws SQLException {
        File dbFile = tempDir.resolve("max_decrease.db").toFile();
        databaseManager = new DatabaseManager(dbFile, TEST_LOGGER);
        databaseManager.initialize();

        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        StatManager statManager = newStatManager();
        ResourceManager resourceManager = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT, databaseManager, resRepo, TEST_LOGGER);

        UUID uuid = UUID.randomUUID();
        CharacterData data = CharacterData.createNew(uuid, "ClampHero", Race.HUMAN, 1, 1000L);
        insertPlayer(charRepo, data);
        TestDatabaseAccess.executeSync(databaseManager, conn -> {
            resRepo.upsert(conn, new StoredResources(uuid, 95.0, 50.0, 100.0, 50.0, 1000L));
            return null;
        });

        // Decrease max HP from 100 -> 70 -> stored 95.0 must clamp down to 70.0 and mark dirty for persistence
        statManager.addCustomResourceModifier(
                uuid,
                new ResourceModifier("curse_hp", StatModifierSource.DEBUFF, ResourceType.HP, ModifierOperation.FLAT, -30.0)
        );
        CharacterStats reducedStats = statManager.recalculate(data);
        CharacterResources loaded = resourceManager.loadOrInitializeAsync(uuid, reducedStats, true).join();

        assertEquals(70.0, loaded.getMax(ResourceType.HP), 1e-6);
        assertEquals(70.0, loaded.getCurrent(ResourceType.HP), 1e-6);
        assertTrue(resourceManager.isDirty(uuid));

        resourceManager.flushDirtyAsync().join();
        StoredResources persisted = TestDatabaseAccess.executeSync(databaseManager, conn -> resRepo.findByUuid(conn, uuid)).orElseThrow();
        assertEquals(70.0, persisted.currentHp(), 1e-6);
    }

    @Test
    void corruptedStoredValuesAreSanitizedSafely() throws SQLException {
        File dbFile = tempDir.resolve("corrupted.db").toFile();
        databaseManager = new DatabaseManager(dbFile, TEST_LOGGER);
        databaseManager.initialize();

        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        StatManager statManager = newStatManager();
        ResourceManager resourceManager = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT, databaseManager, resRepo, TEST_LOGGER);

        UUID uuid = UUID.randomUUID();
        CharacterData data = CharacterData.createNew(uuid, "CorruptedHero", Race.HUMAN, 1, 1000L);
        insertPlayer(charRepo, data);

        // Inject invalid negative, oversized, and non-numeric text values directly into SQLite
        TestDatabaseAccess.executeSync(databaseManager, conn -> {
            try (PreparedStatement stmt = conn.prepareStatement("""
                    INSERT INTO character_resources (
                        uuid, current_hp, current_mp, current_sta, current_poise, updated_at
                    ) VALUES (?, -42.0, 99999.0, 'not-a-number', -1e999, 1000)
                    """)) {
                stmt.setString(1, uuid.toString());
                stmt.executeUpdate();
            }
            return null;
        });

        CharacterStats stats = statManager.recalculate(data);
        CharacterResources restored = resourceManager.loadOrInitializeAsync(uuid, stats, true).join();

        assertEquals(0.0, restored.getCurrent(ResourceType.HP), 1e-6, "Negative HP must clamp to 0");
        assertEquals(50.0, restored.getCurrent(ResourceType.MP), 1e-6, "Oversized MP must clamp to max");
        assertEquals(100.0, restored.getCurrent(ResourceType.STA), 1e-6, "NaN text STA must recover safely to max");
        assertEquals(0.0, restored.getCurrent(ResourceType.POISE), 1e-6, "-Infinity poise must clamp to 0");

        // Flush repaired state and verify SQLite now stores clean finite bounds
        resourceManager.flushDirtyAsync().join();
        StoredResources clean = TestDatabaseAccess.executeSync(databaseManager, conn -> resRepo.findByUuid(conn, uuid)).orElseThrow();
        assertEquals(0.0, clean.currentHp(), 1e-6);
        assertEquals(50.0, clean.currentMp(), 1e-6);
        assertEquals(100.0, clean.currentSta(), 1e-6);
        assertEquals(0.0, clean.currentPoise(), 1e-6);
    }

    @Test
    void databaseWriteFailureKeepsDirtyStateAndRetries() throws SQLException {
        File dbFile = tempDir.resolve("write_failure.db").toFile();
        databaseManager = new DatabaseManager(dbFile, TEST_LOGGER);
        databaseManager.initialize();

        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        StatManager statManager = newStatManager();
        AtomicLong fakeNow = new AtomicLong(1_000_000L);
        Clock testClock = new Clock() {
            @Override
            public ZoneId getZone() {
                return ZoneId.of("UTC");
            }

            @Override
            public Clock withZone(ZoneId zone) {
                return this;
            }

            @Override
            public Instant instant() {
                return Instant.ofEpochMilli(fakeNow.get());
            }
        };
        ResourceManager resourceManager = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT,
                databaseManager,
                resRepo,
                TEST_LOGGER,
                testClock,
                RetryPolicy.defaults(),
                null
        );

        UUID uuid = UUID.randomUUID();
        CharacterData data = CharacterData.createNew(uuid, "FailHero", Race.HUMAN, 1, 1000L);
        insertPlayer(charRepo, data);
        CharacterStats stats = statManager.recalculate(data);
        resourceManager.loadOrInitializeAsync(uuid, stats, true).join();

        // Install trigger to force SQLite write failure on UPDATE
        TestDatabaseAccess.executeSync(databaseManager, conn -> {
            try (Statement stmt = conn.createStatement()) {
                stmt.execute("""
                        CREATE TRIGGER block_res_update
                        BEFORE UPDATE ON character_resources
                        BEGIN
                            SELECT RAISE(ABORT, 'Simulated disk failure');
                        END;
                        """);
            }
            return null;
        });

        assertThrows(SQLException.class, () -> TestDatabaseAccess.executeSync(databaseManager, conn -> {
            resRepo.upsert(conn, new StoredResources(uuid, 10.0, 10.0, 10.0, 10.0, 1L));
            return null;
        }));

        // Mutate & logout while DB writes fail -> retry snapshot must be retained safely
        assertEquals(ResourceOperationResult.SUCCESS, resourceManager.consume(uuid, ResourceType.HP, 45.0)); // 55/100
        resourceManager.unloadAndSaveAsync(uuid).join();
        assertTrue(resourceManager.hasPendingRetry(uuid), "Failed logout save must retain pending retry snapshot");

        // Drop failure trigger and advance clock past initial 5s backoff -> next periodic flush persists 55.0 HP
        TestDatabaseAccess.executeSync(databaseManager, conn -> {
            try (Statement stmt = conn.createStatement()) {
                stmt.execute("DROP TRIGGER block_res_update");
            }
            return null;
        });
        fakeNow.addAndGet(RetryPolicy.DEFAULT_INITIAL_DELAY_MILLIS);
        assertEquals(1, resourceManager.flushDirtyAsync().join());
        assertFalse(resourceManager.hasPendingRetry(uuid));

        StoredResources saved = TestDatabaseAccess.executeSync(databaseManager, conn -> resRepo.findByUuid(conn, uuid)).orElseThrow();
        assertEquals(55.0, saved.currentHp(), 1e-6);
    }

    @Test
    void repeatedSaveOperationsSkipCleanAndPreventStaleOverwrite() throws SQLException {
        File dbFile = tempDir.resolve("repeated_saves.db").toFile();
        databaseManager = new DatabaseManager(dbFile, TEST_LOGGER);
        databaseManager.initialize();

        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        StatManager statManager = newStatManager();
        ResourceManager resourceManager = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT, databaseManager, resRepo, TEST_LOGGER);

        UUID uuid = UUID.randomUUID();
        CharacterData data = CharacterData.createNew(uuid, "RepeatHero", Race.HUMAN, 1, 1000L);
        insertPlayer(charRepo, data);
        CharacterStats stats = statManager.recalculate(data);
        resourceManager.loadOrInitializeAsync(uuid, stats, true).join();

        // Clean state -> periodic flush & single save do no DB writes
        assertEquals(0, resourceManager.flushDirtyAsync().join());
        assertFalse(resourceManager.savePlayerAsync(uuid).join());

        // Verify worker runs on dedicated ashen-db-worker thread
        AtomicReference<String> workerThreadName = new AtomicReference<>();
        TestDatabaseAccess.executeSync(databaseManager, conn -> {
            return null;
        });
        databaseManager.supplyAsync(conn -> {
            workerThreadName.set(Thread.currentThread().getName());
            return true;
        }).join();
        assertEquals(DatabaseManager.WORKER_THREAD_NAME, workerThreadName.get());

        // Trigger sequential rapid saves with interleaved mutations -> final persisted value must be newest (20.0)
        assertEquals(ResourceOperationResult.SUCCESS, resourceManager.consume(uuid, ResourceType.HP, 30.0)); // 70
        CompletableFuture<Boolean> f1 = resourceManager.savePlayerAsync(uuid);
        assertEquals(ResourceOperationResult.SUCCESS, resourceManager.consume(uuid, ResourceType.HP, 25.0)); // 45
        CompletableFuture<Boolean> f2 = resourceManager.savePlayerAsync(uuid);
        assertEquals(ResourceOperationResult.SUCCESS, resourceManager.consume(uuid, ResourceType.HP, 25.0)); // 20
        CompletableFuture<Boolean> f3 = resourceManager.savePlayerAsync(uuid);
        CompletableFuture.allOf(f1, f2, f3).join();

        assertEquals(20.0, TestDatabaseAccess.executeSync(databaseManager, conn -> resRepo.findByUuid(conn, uuid)).orElseThrow().currentHp(), 1e-6);
        assertFalse(resourceManager.isDirty(uuid));
    }

    @Test
    void concurrentPlayerSaveOperations() throws Exception {
        File dbFile = tempDir.resolve("concurrent_players.db").toFile();
        databaseManager = new DatabaseManager(dbFile, TEST_LOGGER);
        databaseManager.initialize();

        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        StatManager statManager = newStatManager();
        ResourceManager resourceManager = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT, databaseManager, resRepo, TEST_LOGGER);

        int playerCount = 10;
        List<UUID> uuids = new ArrayList<>();
        for (int i = 0; i < playerCount; i++) {
            UUID uuid = UUID.randomUUID();
            uuids.add(uuid);
            CharacterData data = CharacterData.createNew(uuid, "Player_" + i, Race.HUMAN, 1, 1000L + i);
            insertPlayer(charRepo, data);
            resourceManager.loadOrInitializeAsync(uuid, statManager.recalculate(data), true).join();
        }

        ExecutorService pool = Executors.newFixedThreadPool(playerCount);
        CountDownLatch ready = new CountDownLatch(playerCount);
        CountDownLatch start = new CountDownLatch(1);
        List<CompletableFuture<Void>> workers = new ArrayList<>();

        for (int i = 0; i < playerCount; i++) {
            final int idx = i;
            final UUID uuid = uuids.get(i);
            workers.add(CompletableFuture.runAsync(() -> {
                ready.countDown();
                try {
                    start.await(5, TimeUnit.SECONDS);
                } catch (InterruptedException ex) {
                    Thread.currentThread().interrupt();
                }
                resourceManager.consume(uuid, ResourceType.HP, 10.0 + idx);
                resourceManager.consume(uuid, ResourceType.MP, 5.0 + idx);
                resourceManager.consume(uuid, ResourceType.STA, 20.0 + idx);
                resourceManager.consume(uuid, ResourceType.POISE, 3.0 + idx);
            }, pool));
        }
        assertTrue(ready.await(5, TimeUnit.SECONDS));
        start.countDown();
        CompletableFuture.allOf(workers.toArray(CompletableFuture[]::new)).join();
        pool.shutdown();
        assertTrue(pool.awaitTermination(5, TimeUnit.SECONDS));

        // Batch flush all 10 dirty players, then shut down and verify each row
        assertEquals(playerCount, resourceManager.flushDirtyAsync().join());
        databaseManager.shutdownWithFlush(resourceManager::saveAllBlocking);

        databaseManager = new DatabaseManager(dbFile, TEST_LOGGER);
        databaseManager.initialize();
        ResourceRepository verifyRepo = new ResourceRepository();
        for (int i = 0; i < playerCount; i++) {
            UUID uuid = uuids.get(i);
            StoredResources stored = TestDatabaseAccess.executeSync(databaseManager, conn -> verifyRepo.findByUuid(conn, uuid)).orElseThrow();
            assertEquals(100.0 - (10.0 + i), stored.currentHp(), 1e-6);
            assertEquals(50.0 - (5.0 + i), stored.currentMp(), 1e-6);
            assertEquals(100.0 - (20.0 + i), stored.currentSta(), 1e-6);
            assertEquals(50.0 - (3.0 + i), stored.currentPoise(), 1e-6);
        }
    }

    @Test
    void migrationV1ToV2PreservesExistingMilestone1Records() throws SQLException {
        File dbFile = tempDir.resolve("upgrade_v1_to_v2.db").toFile();

        // 1. Seed a genuine Milestone 1 schema-v1-only SQLite database
        DatabaseManager v1Manager = new DatabaseManager(
                dbFile,
                List.of(new V1InitialSchemaMigration()),
                TEST_LOGGER
        );
        v1Manager.initialize();
        assertEquals(1, v1Manager.getAppliedSchemaVersion());

        CharacterRepository charRepo = new CharacterRepository();
        UUID adminUuid = UUID.fromString("40c73079-eb42-3445-9f3c-c31a5964a44a");
        UUID test1Uuid = UUID.fromString("4ce4a7ff-f9e7-32af-9c15-ad176dbecf5a");

        CharacterData admin = CharacterData.createNew(adminUuid, "Admin", Race.HIGH_ELF, 1, 1000L);
        admin.setPlayerClass(PlayerClass.ARCANIST);
        admin.setTutorialCompleted(true);
        CharacterData test1 = CharacterData.createNew(test1Uuid, "Test1", Race.DRAKARI, 1, 2000L);

        boolean insertedAdmin = TestDatabaseAccess.executeSync(v1Manager, conn -> charRepo.insert(conn, admin));
        boolean insertedTest1 = TestDatabaseAccess.executeSync(v1Manager, conn -> charRepo.insert(conn, test1));
        boolean updatedTut = TestDatabaseAccess.executeSync(v1Manager, conn -> charRepo.updateTutorialCompleted(conn, adminUuid, true));
        assertTrue(insertedAdmin);
        assertTrue(insertedTest1);
        assertTrue(updatedTut);
        v1Manager.shutdown();

        // 2. Reopen using default v1+v2 migrations (simulating server upgrade to Option A)
        databaseManager = new DatabaseManager(dbFile, TEST_LOGGER);
        databaseManager.initialize();
        assertEquals(2, databaseManager.getAppliedSchemaVersion());

        boolean hasCharResourcesTable = TestDatabaseAccess.executeSync(databaseManager, conn -> {
            try (PreparedStatement stmt = conn.prepareStatement(
                    "SELECT 1 FROM sqlite_master WHERE type='table' AND name='character_resources'");
                 ResultSet rs = stmt.executeQuery()) {
                return rs.next();
            }
        });
        assertTrue(hasCharResourcesTable, "Migration v2 must create character_resources table");

        // Verify Milestone 1 records and progression remained intact
        CharacterData reloadedAdmin = TestDatabaseAccess.executeSync(databaseManager, conn -> charRepo.findByUuid(conn, adminUuid)).orElseThrow();
        CharacterData reloadedTest1 = TestDatabaseAccess.executeSync(databaseManager, conn -> charRepo.findByUuid(conn, test1Uuid)).orElseThrow();
        assertEquals(Race.HIGH_ELF, reloadedAdmin.getRace());
        assertEquals(PlayerClass.ARCANIST, reloadedAdmin.getPlayerClass());
        assertTrue(reloadedAdmin.isTutorialCompleted());
        assertEquals(Race.DRAKARI, reloadedTest1.getRace());
        assertFalse(reloadedTest1.hasPlayerClass());
        assertFalse(reloadedTest1.isTutorialCompleted());

        // Verify resource persistence works immediately for upgraded M1 players
        StatManager statManager = newStatManager();
        ResourceManager resourceManager = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT, databaseManager, new ResourceRepository(), TEST_LOGGER);
        resourceManager.loadOrInitializeAsync(adminUuid, statManager.recalculate(reloadedAdmin), true).join();
        assertEquals(ResourceOperationResult.SUCCESS, resourceManager.consume(adminUuid, ResourceType.HP, 18.0));
        resourceManager.unloadAndSaveAsync(adminUuid).join();

        StoredResources adminRes = TestDatabaseAccess.executeSync(databaseManager, conn ->
                new ResourceRepository().findByUuid(conn, adminUuid)).orElseThrow();
        assertEquals(80.0, adminRes.currentHp(), 1e-6);
    }

    private void insertPlayer(CharacterRepository charRepo, CharacterData data) throws SQLException {
        boolean inserted = TestDatabaseAccess.executeSync(databaseManager, conn -> charRepo.insert(conn, data));
        assertTrue(inserted, "Expected player insert to succeed");
    }

    private static StatManager newStatManager() {
        return new StatManager(
                StatConfig.defaults(),
                RaceModifierRegistry.blueprintDefaults(),
                ClassModifierRegistry.blueprintDefaults()
        );
    }
}

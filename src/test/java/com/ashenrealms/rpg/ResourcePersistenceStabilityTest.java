package com.ashenrealms.rpg;

import com.ashenrealms.rpg.database.TestDatabaseAccess;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.character.CharacterManager;
import com.ashenrealms.rpg.character.ProgressionRuleConfig;
import com.ashenrealms.rpg.database.CharacterRepository;
import com.ashenrealms.rpg.database.DatabaseManager;
import com.ashenrealms.rpg.database.ResourceRepository;
import com.ashenrealms.rpg.database.ShutdownResult;
import com.ashenrealms.rpg.listeners.PlayerConnectionListener;
import com.ashenrealms.rpg.listeners.PlayerConnectionListener.JoinLoadResult;
import com.ashenrealms.rpg.listeners.PlayerConnectionListener.JoinOutcome;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.resources.CharacterResources;
import com.ashenrealms.rpg.resources.PendingRetryRecord;
import com.ashenrealms.rpg.resources.ResourceManager;
import com.ashenrealms.rpg.resources.ResourceMaxChangePolicy;
import com.ashenrealms.rpg.resources.ResourceOperationResult;
import com.ashenrealms.rpg.resources.ResourceRecoveryLog;
import com.ashenrealms.rpg.resources.ResourceType;
import com.ashenrealms.rpg.resources.RetryPolicy;
import com.ashenrealms.rpg.resources.StoredResources;
import com.ashenrealms.rpg.stats.CharacterStats;
import com.ashenrealms.rpg.stats.ClassModifierRegistry;
import com.ashenrealms.rpg.stats.RaceModifierRegistry;
import com.ashenrealms.rpg.stats.StatConfig;
import com.ashenrealms.rpg.stats.StatManager;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.io.File;
import java.nio.file.Files;
import java.nio.file.Path;
import java.sql.SQLException;
import java.sql.Statement;
import java.time.Clock;
import java.time.Instant;
import java.time.ZoneId;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicLong;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.logging.Logger;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * Deterministic concurrency, fault-injection, retry-backoff, and shutdown-safety tests
 * covering Findings D1, A1, A2, B1, and C1 against isolated temporary SQLite databases.
 */
class ResourcePersistenceStabilityTest {

    private static final Logger TEST_LOGGER = Logger.getLogger("StabilityPatchTest");

    private static final class MutableClock extends Clock {
        private final AtomicLong millis;

        MutableClock(long initialMillis) {
            this.millis = new AtomicLong(initialMillis);
        }

        void advanceMillis(long delta) {
            millis.addAndGet(delta);
        }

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
            return Instant.ofEpochMilli(millis.get());
        }
    }

    @TempDir
    Path tempDir;

    private DatabaseManager databaseManager;

    @AfterEach
    void tearDown() {
        if (databaseManager != null) {
            databaseManager.shutdown();
            databaseManager = null;
        }
        // Clear any leftover interrupt state on JUnit thread
        Thread.interrupted();
    }

    // ==================== D1: SHUTDOWN & DATABASE WORKER TESTS (8) ====================

    @Test
    void d1NormalShutdownFlushesDirtyResourcesAndReportsClean() throws SQLException {
        File dbFile = tempDir.resolve("d1_clean.db").toFile();
        Path recoveryPath = tempDir.resolve("d1_clean_recovery.log");
        databaseManager = new DatabaseManager(dbFile, TEST_LOGGER);
        databaseManager.initialize();

        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        ResourceRecoveryLog recoveryLog = new ResourceRecoveryLog(recoveryPath, TEST_LOGGER);
        StatManager statManager = newStatManager();
        ResourceManager resourceManager = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT,
                databaseManager,
                resRepo,
                TEST_LOGGER,
                Clock.systemUTC(),
                RetryPolicy.defaults(),
                recoveryLog
        );

        UUID uuid = UUID.randomUUID();
        CharacterData data = CharacterData.createNew(uuid, "CleanD1", Race.HUMAN, 1, 1000L);
        insertPlayer(charRepo, data);
        resourceManager.loadOrInitializeAsync(uuid, statManager.recalculate(data), true).join();
        assertEquals(ResourceOperationResult.SUCCESS, resourceManager.consume(uuid, ResourceType.HP, 24.0));

        ShutdownResult result = databaseManager.shutdownWithFlush(resourceManager::saveAllBlocking);
        assertTrue(result.isClean());
        assertTrue(result.workerTerminatedCleanly());
        assertFalse(result.interrupted());
        assertTrue(result.flushSucceeded());
        assertTrue(result.connectionClosedCleanly());
        assertFalse(Files.exists(recoveryPath));

        databaseManager = new DatabaseManager(dbFile, TEST_LOGGER);
        databaseManager.initialize();
        StoredResources persisted = TestDatabaseAccess.executeSync(databaseManager, conn -> resRepo.findByUuid(conn, uuid)).orElseThrow();
        assertEquals(76.0, persisted.currentHp(), 1e-6);
    }

    private void assertLiveWorkerShutdown(ShutdownResult result, AtomicInteger flushCalls, Path recoveryPath) {
        assertFalse(result.isClean());
        assertFalse(result.workerTerminatedCleanly());
        assertFalse(result.flushSucceeded());
        assertFalse(result.connectionClosedCleanly());
        assertEquals(0, flushCalls.get());
        assertTrue(Files.notExists(recoveryPath));
        assertEquals(DatabaseManager.ShutdownState.SHUTDOWN_INCOMPLETE, databaseManager.getShutdownState());
        assertTrue(databaseManager.isOwnershipHeld());
        assertTrue(databaseManager.isCloseRequested());
        assertFalse(databaseManager.isConnectionClosed());
    }

    private void releaseWorkerAndVerifyClose(CountDownLatch release, CompletableFuture<?> worker) throws Exception {
        release.countDown();
        worker.get(3, TimeUnit.SECONDS);
        assertEquals(DatabaseManager.ShutdownState.TERMINATED, databaseManager.getShutdownState());
        assertTrue(databaseManager.isConnectionClosed());
        assertFalse(databaseManager.isOwnershipHeld());
    }

    @Test
    void d1WorkerTimeoutReportsFailureAndExportsRecoverySnapshot() throws Exception {
        File dbFile = tempDir.resolve("d1_worker_timeout.db").toFile();
        Path recoveryPath = tempDir.resolve("d1_worker_timeout_recovery.log");
        databaseManager = new DatabaseManager(dbFile, TEST_LOGGER);
        databaseManager.initialize();

        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        ResourceRecoveryLog recoveryLog = new ResourceRecoveryLog(recoveryPath, TEST_LOGGER);
        StatManager statManager = newStatManager();
        ResourceManager resourceManager = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT,
                databaseManager,
                resRepo,
                TEST_LOGGER,
                Clock.systemUTC(),
                RetryPolicy.defaults(),
                recoveryLog
        );

        UUID uuid = UUID.randomUUID();
        CharacterData data = CharacterData.createNew(uuid, "TimeoutHero", Race.HUMAN, 1, 1000L);
        insertPlayer(charRepo, data);
        resourceManager.loadOrInitializeAsync(uuid, statManager.recalculate(data), true).join();
        assertEquals(ResourceOperationResult.SUCCESS, resourceManager.consume(uuid, ResourceType.HP, 33.0));

        CountDownLatch workerStarted = new CountDownLatch(1);
        CountDownLatch releaseWorker = new CountDownLatch(1);
        var worker = databaseManager.supplyAsync(conn -> {
            workerStarted.countDown();
            while (releaseWorker.getCount() > 0) {
                try {
                    if (releaseWorker.await(5, TimeUnit.SECONDS)) {
                        break;
                    }
                } catch (InterruptedException ignored) {
                    // Simulate native SQLite/JNI call ignoring interrupt
                }
            }
            return null;
        });

        assertTrue(workerStarted.await(3, TimeUnit.SECONDS));
        var flushCalls = new AtomicInteger();
        try {
            var result = databaseManager.shutdownWithFlush(() -> {
                flushCalls.incrementAndGet();
                return resourceManager.saveAllBlocking();
            }, 40L, 40L, 40L);
            assertLiveWorkerShutdown(result, flushCalls, recoveryPath);
        } finally {
            releaseWorkerAndVerifyClose(releaseWorker, worker);
        }
        assertTrue(resourceManager.isDirty(uuid), "Skipped shutdown flush must preserve the dirty snapshot");
    }

    @Test
    void d1InterruptedShutdownReportsFailureAndPreservesInterruptFlag() throws Exception {
        File dbFile = tempDir.resolve("d1_interrupt.db").toFile();
        Path recoveryPath = tempDir.resolve("d1_interrupt_recovery.log");
        databaseManager = new DatabaseManager(dbFile, TEST_LOGGER);
        databaseManager.initialize();

        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        ResourceRecoveryLog recoveryLog = new ResourceRecoveryLog(recoveryPath, TEST_LOGGER);
        StatManager statManager = newStatManager();
        ResourceManager resourceManager = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT,
                databaseManager,
                resRepo,
                TEST_LOGGER,
                Clock.systemUTC(),
                RetryPolicy.defaults(),
                recoveryLog
        );

        UUID uuid = UUID.randomUUID();
        CharacterData data = CharacterData.createNew(uuid, "InterruptHero", Race.HUMAN, 1, 1000L);
        insertPlayer(charRepo, data);
        resourceManager.loadOrInitializeAsync(uuid, statManager.recalculate(data), true).join();
        assertEquals(ResourceOperationResult.SUCCESS, resourceManager.consume(uuid, ResourceType.MP, 15.0));

        CountDownLatch workerStarted = new CountDownLatch(1);
        CountDownLatch releaseWorker = new CountDownLatch(1);
        var worker = databaseManager.supplyAsync(conn -> {
            workerStarted.countDown();
            while (releaseWorker.getCount() > 0) {
                try {
                    if (releaseWorker.await(5, TimeUnit.SECONDS)) {
                        break;
                    }
                } catch (InterruptedException ignored) {
                    // Simulate uninterruptible native operation while shutdown gets interrupted
                }
            }
            return null;
        });
        assertTrue(workerStarted.await(3, TimeUnit.SECONDS));

        var flushCalls = new AtomicInteger();
        var interruptedAfterReturn = new AtomicBoolean();
        var shutdown = new FutureTask<>(() -> {
            var result = databaseManager.shutdownWithFlush(() -> {
                flushCalls.incrementAndGet();
                return resourceManager.saveAllBlocking();
            }, 2000L, 40L, 40L);
            interruptedAfterReturn.set(Thread.currentThread().isInterrupted());
            return result;
        });
        Thread caller = new Thread(shutdown, "test-interrupt-caller");
        caller.start();
        try {
            long deadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(2);
            while (databaseManager.getShutdownState() != DatabaseManager.ShutdownState.DRAINING
                    && System.nanoTime() < deadline) {
                Thread.onSpinWait();
            }
            assertEquals(DatabaseManager.ShutdownState.DRAINING, databaseManager.getShutdownState());
            caller.interrupt();
            var result = shutdown.get(5, TimeUnit.SECONDS);
            assertTrue(result.interrupted());
            assertTrue(interruptedAfterReturn.get());
            assertLiveWorkerShutdown(result, flushCalls, recoveryPath);
        } finally {
            releaseWorkerAndVerifyClose(releaseWorker, worker);
        }
    }

    @Test
    void d1WorkerHoldingConnectionLockDoesNotBlockMainThreadIndefinitely() throws Exception {
        File dbFile = tempDir.resolve("d1_lock_blocked.db").toFile();
        Path recoveryPath = tempDir.resolve("d1_lock_blocked_recovery.log");
        databaseManager = new DatabaseManager(dbFile, TEST_LOGGER);
        databaseManager.initialize();

        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        ResourceRecoveryLog recoveryLog = new ResourceRecoveryLog(recoveryPath, TEST_LOGGER);
        StatManager statManager = newStatManager();
        ResourceManager resourceManager = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT,
                databaseManager,
                resRepo,
                TEST_LOGGER,
                Clock.systemUTC(),
                RetryPolicy.defaults(),
                recoveryLog
        );

        UUID uuid = UUID.randomUUID();
        CharacterData data = CharacterData.createNew(uuid, "LockedHero", Race.HUMAN, 1, 1000L);
        insertPlayer(charRepo, data);
        resourceManager.loadOrInitializeAsync(uuid, statManager.recalculate(data), true).join();
        assertEquals(ResourceOperationResult.SUCCESS, resourceManager.consume(uuid, ResourceType.STA, 42.0));

        CountDownLatch insideLock = new CountDownLatch(1);
        CountDownLatch releaseLock = new CountDownLatch(1);
        var worker = databaseManager.supplyAsync(conn -> {
            insideLock.countDown();
            while (releaseLock.getCount() > 0) {
                try {
                    if (releaseLock.await(5, TimeUnit.SECONDS)) {
                        break;
                    }
                } catch (InterruptedException ignored) {
                }
            }
            return null;
        });
        assertTrue(insideLock.await(3, TimeUnit.SECONDS));

        var flushCalls = new AtomicInteger();
        long start = System.nanoTime();
        try {
            var result = databaseManager.shutdownWithFlush(() -> {
                flushCalls.incrementAndGet();
                return resourceManager.saveAllBlocking();
            }, 40L, 40L, 50L);
            assertTrue(System.nanoTime() - start < TimeUnit.SECONDS.toNanos(2),
                    "Bounded shutdown must return quickly without blocking Main Thread");
            assertLiveWorkerShutdown(result, flushCalls, recoveryPath);
        } finally {
            releaseWorkerAndVerifyClose(releaseLock, worker);
        }
    }

    @Test
    void d1SaveAllBlockingSqlExceptionPreservesStateAndWritesRecoveryLog() throws SQLException, Exception {
        File dbFile = tempDir.resolve("d1_flush_fail.db").toFile();
        Path recoveryPath = tempDir.resolve("d1_flush_fail_recovery.log");
        databaseManager = new DatabaseManager(dbFile, TEST_LOGGER);
        databaseManager.initialize();

        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        ResourceRecoveryLog recoveryLog = new ResourceRecoveryLog(recoveryPath, TEST_LOGGER);
        StatManager statManager = newStatManager();
        ResourceManager resourceManager = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT,
                databaseManager,
                resRepo,
                TEST_LOGGER,
                Clock.systemUTC(),
                RetryPolicy.defaults(),
                recoveryLog
        );

        UUID uuid = UUID.randomUUID();
        CharacterData data = CharacterData.createNew(uuid, "SqlFailD1", Race.HUMAN, 1, 1000L);
        insertPlayer(charRepo, data);
        resourceManager.loadOrInitializeAsync(uuid, statManager.recalculate(data), true).join();
        assertEquals(ResourceOperationResult.SUCCESS, resourceManager.consume(uuid, ResourceType.HP, 29.0));

        TestDatabaseAccess.executeSync(databaseManager, conn -> {
            try (Statement stmt = conn.createStatement()) {
                stmt.execute("""
                        CREATE TRIGGER block_shutdown_update
                        BEFORE UPDATE ON character_resources
                        BEGIN
                            SELECT RAISE(ABORT, 'Disk full during shutdown');
                        END;
                        """);
            }
            return null;
        });

        ShutdownResult result = databaseManager.shutdownWithFlush(resourceManager::saveAllBlocking);
        assertFalse(result.isClean());
        assertFalse(result.flushSucceeded());
        assertTrue(result.connectionClosedCleanly());
        assertTrue(result.failureSummary().contains("flush failed"));
        assertTrue(resourceManager.isDirty(uuid), "Dirty state must stay preserved when shutdown flush fails");
        assertTrue(Files.exists(recoveryPath));

        String recoveryText = Files.readString(recoveryPath);
        assertTrue(recoveryText.contains("source=SHUTDOWN_FAILURE"));
        assertTrue(recoveryText.contains("uuid=" + uuid));
        assertTrue(recoveryText.contains("hp=71.0"));
        assertTrue(recoveryText.contains("Disk full during shutdown"));
    }

    @Test
    void d1ConnectionCloseFailureReportsNotClean() throws SQLException {
        File dbFile = tempDir.resolve("d1_close_fail.db").toFile();
        databaseManager = new DatabaseManager(dbFile, TEST_LOGGER);
        databaseManager.initialize();
        databaseManager.setConnectionCloseActionForTest(conn -> {
            conn.close();
            throw new SQLException("Simulated close failure");
        });

        ShutdownResult result = databaseManager.shutdownWithFlush(() -> true);
        assertFalse(result.isClean());
        assertFalse(result.connectionClosedCleanly());
        assertTrue(result.flushSucceeded());
        assertTrue(result.failureSummary().contains("Simulated close failure"));
    }

    @Test
    void d1ShutdownResultIsNeverCleanIfAnyMandatoryStepFails() {
        assertTrue(new ShutdownResult(true, false, true, true, "").isClean());
        assertFalse(new ShutdownResult(false, false, true, true, "worker").isClean());
        assertFalse(new ShutdownResult(true, true, true, true, "interrupt").isClean());
        assertFalse(new ShutdownResult(true, false, false, true, "flush").isClean());
        assertFalse(new ShutdownResult(true, false, true, false, "close").isClean());
    }

    @Test
    void d1RecoveryFileWriteFailureDoesNotMaskDatabaseErrorAndLeavesRecordSafe() throws Exception {
        File dbFile = tempDir.resolve("d1_recovery_err.db").toFile();
        Path dirAsRecoveryFile = Files.createDirectory(tempDir.resolve("dir_not_file"));
        databaseManager = new DatabaseManager(dbFile, TEST_LOGGER);
        databaseManager.initialize();

        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        ResourceRecoveryLog recoveryLog = new ResourceRecoveryLog(dirAsRecoveryFile, TEST_LOGGER);
        StatManager statManager = newStatManager();
        ResourceManager resourceManager = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT,
                databaseManager,
                resRepo,
                TEST_LOGGER,
                Clock.systemUTC(),
                RetryPolicy.defaults(),
                recoveryLog
        );

        UUID uuid = UUID.randomUUID();
        CharacterData data = CharacterData.createNew(uuid, "RecoverErr", Race.HUMAN, 1, 1000L);
        insertPlayer(charRepo, data);
        resourceManager.loadOrInitializeAsync(uuid, statManager.recalculate(data), true).join();
        resourceManager.consume(uuid, ResourceType.POISE, 15.0);

        TestDatabaseAccess.executeSync(databaseManager, conn -> {
            try (Statement stmt = conn.createStatement()) {
                stmt.execute("CREATE TRIGGER block_update BEFORE UPDATE ON character_resources BEGIN SELECT RAISE(ABORT, 'Primary DB fail'); END;");
            }
            return null;
        });

        // Must NOT throw secondary IOException when directory blocks recovery file write
        ShutdownResult result = databaseManager.shutdownWithFlush(resourceManager::saveAllBlocking);
        assertFalse(result.isClean());
        assertFalse(result.flushSucceeded());
        assertTrue(resourceManager.isDirty(uuid), "Snapshot remains retained in memory");
    }

    // ==================== A1: SESSION EPOCH TOCTOU TESTS (2) ====================

    @Test
    void a1LogoutDuringAsyncLoadLeavesZeroOrphanedEntries() throws Exception {
        File dbFile = tempDir.resolve("a1_orphan.db").toFile();
        databaseManager = new DatabaseManager(dbFile, TEST_LOGGER);
        databaseManager.initialize();

        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        StatManager statManager = newStatManager();
        ResourceManager resourceManager = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT, databaseManager, resRepo, TEST_LOGGER);

        UUID uuid = UUID.randomUUID();
        CharacterData data = CharacterData.createNew(uuid, "OrphanCheck", Race.HIGH_ELF, 1, 1000L);
        insertPlayer(charRepo, data);
        CharacterStats stats = statManager.recalculate(data);

        CountDownLatch atInstallBoundary = new CountDownLatch(1);
        CountDownLatch releaseInstall = new CountDownLatch(1);
        resourceManager.setBeforeInstallHookForTest(() -> {
            atInstallBoundary.countDown();
            try {
                assertTrue(releaseInstall.await(5, TimeUnit.SECONDS));
            } catch (InterruptedException ex) {
                Thread.currentThread().interrupt();
            }
        });

        CompletableFuture<CharacterResources> loadFuture = resourceManager.loadOrInitializeAsync(uuid, stats, true);
        assertTrue(atInstallBoundary.await(5, TimeUnit.SECONDS));

        // Player logs out right between epoch check / DB read and activeEntries.put()
        resourceManager.unloadAndSaveAsync(uuid);
        releaseInstall.countDown();

        assertNull(loadFuture.join(), "Stale load callback must abort and return null after logout");
        assertFalse(resourceManager.hasActiveEntry(uuid), "No orphaned ManagedEntry allowed after logout");
        assertTrue(resourceManager.getSnapshot(uuid).isEmpty());
    }

    @Test
    void a1RapidLogoutAndReloginPreservesNewestSessionAndBlocksOldCallback() throws Exception {
        File dbFile = tempDir.resolve("a1_relogin.db").toFile();
        databaseManager = new DatabaseManager(dbFile, TEST_LOGGER);
        databaseManager.initialize();

        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        StatManager statManager = newStatManager();
        ResourceManager resourceManager = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT, databaseManager, resRepo, TEST_LOGGER);

        UUID uuid = UUID.randomUUID();
        CharacterData data = CharacterData.createNew(uuid, "FastRelog", Race.HUMAN, 1, 1000L);
        insertPlayer(charRepo, data);
        TestDatabaseAccess.executeSync(databaseManager, conn -> {
            resRepo.upsert(conn, new StoredResources(uuid, 77.0, 40.0, 90.0, 45.0, 1000L));
            return null;
        });

        CharacterStats stats = statManager.recalculate(data);
        CountDownLatch load1Paused = new CountDownLatch(1);
        CountDownLatch releaseLoad1 = new CountDownLatch(1);
        resourceManager.setBeforeInstallHookForTest(() -> {
            load1Paused.countDown();
            try {
                assertTrue(releaseLoad1.await(5, TimeUnit.SECONDS));
            } catch (InterruptedException ex) {
                Thread.currentThread().interrupt();
            }
        });

        CompletableFuture<CharacterResources> load1 = resourceManager.loadOrInitializeAsync(uuid, stats, true);
        assertTrue(load1Paused.await(5, TimeUnit.SECONDS));

        // Clear hook so subsequent relogin proceeds normally once worker advances,
        // while Main Thread executes rapid quit -> relogin synchronously.
        resourceManager.setBeforeInstallHookForTest(null);
        CompletableFuture<Void> quit = resourceManager.unloadAndSaveAsync(uuid);
        CompletableFuture<CharacterResources> load2 = resourceManager.loadOrInitializeAsync(uuid, stats, true);

        releaseLoad1.countDown();
        CharacterResources res1 = load1.join();
        quit.join();
        CharacterResources res2 = load2.join();

        assertNull(res1, "Superseded Load #1 must NOT install or return active resources");
        assertNotNull(res2, "Newest session Load #2 must succeed");
        assertTrue(resourceManager.hasActiveEntry(uuid));
        assertEquals(77.0, resourceManager.getCurrent(uuid, ResourceType.HP), 1e-6);
    }

    // ==================== A2: PLAYER JOIN NO UNSAFE FALLBACK TESTS (5) ====================

    @Test
    void a2ExistingCharacterLoadsAndRestoresPersistedResources() throws SQLException {
        File dbFile = tempDir.resolve("a2_success.db").toFile();
        databaseManager = new DatabaseManager(dbFile, TEST_LOGGER);
        databaseManager.initialize();

        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        CharacterManager charMgr = new CharacterManager(
                databaseManager, charRepo, ProgressionRuleConfig.defaults(), TEST_LOGGER);
        StatManager statMgr = newStatManager();
        ResourceManager resMgr = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT, databaseManager, resRepo, TEST_LOGGER);

        UUID uuid = UUID.randomUUID();
        CharacterData data = CharacterData.createNew(uuid, "ValidJoin", Race.HUMAN, 1, 1000L);
        insertPlayer(charRepo, data);
        TestDatabaseAccess.executeSync(databaseManager, conn -> {
            resRepo.upsert(conn, new StoredResources(uuid, 62.0, 21.0, 88.0, 33.0, 1000L));
            return null;
        });

        PlayerConnectionListener listener = new PlayerConnectionListener(null, charMgr, null, statMgr, resMgr);
        JoinLoadResult result = listener.completeJoinAsync(uuid, "ValidJoin", () -> true).join();

        assertEquals(JoinOutcome.LOADED, result.outcome());
        assertEquals(62.0, resMgr.getCurrent(uuid, ResourceType.HP), 1e-6);
        assertEquals(21.0, resMgr.getCurrent(uuid, ResourceType.MP), 1e-6);
    }

    @Test
    void a2ExistingCharacterDbFailureBlocksFallbackAndDisallowsMutations() throws SQLException {
        File dbFile = tempDir.resolve("a2_db_fail.db").toFile();
        databaseManager = new DatabaseManager(dbFile, TEST_LOGGER);
        databaseManager.initialize();

        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        CharacterManager charMgr = new CharacterManager(
                databaseManager, charRepo, ProgressionRuleConfig.defaults(), TEST_LOGGER);
        StatManager statMgr = newStatManager();
        ResourceManager resMgr = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT, databaseManager, resRepo, TEST_LOGGER);

        UUID uuid = UUID.randomUUID();
        CharacterData data = CharacterData.createNew(uuid, "FailJoin", Race.HUMAN, 1, 1000L);
        insertPlayer(charRepo, data);

        // Simulate SQLite table failure during resource load
        TestDatabaseAccess.executeSync(databaseManager, conn -> {
            try (Statement stmt = conn.createStatement()) {
                stmt.execute("DROP TABLE character_resources");
            }
            return null;
        });

        PlayerConnectionListener listener = new PlayerConnectionListener(null, charMgr, null, statMgr, resMgr);
        JoinLoadResult result = listener.completeJoinAsync(uuid, "FailJoin", () -> true).join();

        assertEquals(JoinOutcome.LOAD_FAILED, result.outcome());
        assertNotNull(result.error());
        assertFalse(resMgr.hasActiveEntry(uuid), "Must NOT synthesize non-persisted full entry on failure");
        assertEquals(ResourceOperationResult.RESOURCE_NOT_FOUND, resMgr.consume(uuid, ResourceType.HP, 10.0));
        assertTrue(resMgr.getSnapshot(uuid).isEmpty());
    }

    @Test
    void a2SessionInvalidatedMidJoinLeavesNoActiveResourceSession() throws Exception {
        File dbFile = tempDir.resolve("a2_invalidated.db").toFile();
        databaseManager = new DatabaseManager(dbFile, TEST_LOGGER);
        databaseManager.initialize();

        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        CharacterManager charMgr = new CharacterManager(
                databaseManager, charRepo, ProgressionRuleConfig.defaults(), TEST_LOGGER);
        StatManager statMgr = newStatManager();
        ResourceManager resMgr = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT, databaseManager, resRepo, TEST_LOGGER);

        UUID uuid = UUID.randomUUID();
        CharacterData data = CharacterData.createNew(uuid, "FastQuitJoin", Race.HUMAN, 1, 1000L);
        insertPlayer(charRepo, data);

        AtomicBoolean stillOnline = new AtomicBoolean(true);
        CountDownLatch paused = new CountDownLatch(1);
        CountDownLatch release = new CountDownLatch(1);
        resMgr.setBeforeInstallHookForTest(() -> {
            paused.countDown();
            try {
                assertTrue(release.await(5, TimeUnit.SECONDS));
            } catch (InterruptedException ex) {
                Thread.currentThread().interrupt();
            }
        });

        PlayerConnectionListener listener = new PlayerConnectionListener(null, charMgr, null, statMgr, resMgr);
        CompletableFuture<JoinLoadResult> joinFuture = listener.completeJoinAsync(uuid, "FastQuitJoin", stillOnline::get);
        assertTrue(paused.await(5, TimeUnit.SECONDS));

        stillOnline.set(false);
        release.countDown();

        JoinLoadResult result = joinFuture.join();
        assertEquals(JoinOutcome.SESSION_INVALIDATED, result.outcome());
        assertFalse(resMgr.hasActiveEntry(uuid));
    }

    @Test
    void a2BrandNewPlayerWithoutRaceGetsNewPreRaceOutcomeWithoutTouchingDb() throws SQLException {
        File dbFile = tempDir.resolve("a2_new_player.db").toFile();
        databaseManager = new DatabaseManager(dbFile, TEST_LOGGER);
        databaseManager.initialize();

        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        CharacterManager charMgr = new CharacterManager(
                databaseManager, charRepo, ProgressionRuleConfig.defaults(), TEST_LOGGER);
        StatManager statMgr = newStatManager();
        ResourceManager resMgr = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT, databaseManager, resRepo, TEST_LOGGER);

        UUID uuid = UUID.randomUUID();
        PlayerConnectionListener listener = new PlayerConnectionListener(null, charMgr, null, statMgr, resMgr);
        JoinLoadResult result = listener.completeJoinAsync(uuid, "FreshHero", () -> true).join();

        assertEquals(JoinOutcome.NEW_PLAYER_PRE_RACE, result.outcome());
        assertNull(result.characterData());
        assertTrue(resMgr.hasActiveEntry(uuid));
        assertFalse(resMgr.isDirty(uuid));
        assertTrue(TestDatabaseAccess.executeSync(databaseManager, conn -> resRepo.findByUuid(conn, uuid)).isEmpty());
    }

    @Test
    void a2DatabaseRecoveryAllowsReconnectAfterPreviousJoinFailure() throws SQLException {
        File dbFile = tempDir.resolve("a2_recovery.db").toFile();
        databaseManager = new DatabaseManager(dbFile, TEST_LOGGER);
        databaseManager.initialize();

        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        CharacterManager charMgr = new CharacterManager(
                databaseManager, charRepo, ProgressionRuleConfig.defaults(), TEST_LOGGER);
        StatManager statMgr = newStatManager();
        ResourceManager resMgr = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT, databaseManager, resRepo, TEST_LOGGER);

        UUID uuid = UUID.randomUUID();
        CharacterData data = CharacterData.createNew(uuid, "RecoverJoin", Race.HUMAN, 1, 1000L);
        insertPlayer(charRepo, data);
        TestDatabaseAccess.executeSync(databaseManager, conn -> {
            resRepo.upsert(conn, new StoredResources(uuid, 65.0, 30.0, 80.0, 25.0, 1000L));
            try (Statement stmt = conn.createStatement()) {
                stmt.execute("ALTER TABLE character_resources RENAME TO character_resources_offline");
            }
            return null;
        });

        PlayerConnectionListener listener = new PlayerConnectionListener(null, charMgr, null, statMgr, resMgr);
        assertEquals(JoinOutcome.LOAD_FAILED, listener.completeJoinAsync(uuid, "RecoverJoin", () -> true).join().outcome());
        assertFalse(resMgr.hasActiveEntry(uuid));

        // Restore database availability and reconnect
        TestDatabaseAccess.executeSync(databaseManager, conn -> {
            try (Statement stmt = conn.createStatement()) {
                stmt.execute("ALTER TABLE character_resources_offline RENAME TO character_resources");
            }
            return null;
        });

        JoinLoadResult recovered = listener.completeJoinAsync(uuid, "RecoverJoin", () -> true).join();
        assertEquals(JoinOutcome.LOADED, recovered.outcome());
        assertEquals(65.0, resMgr.getCurrent(uuid, ResourceType.HP), 1e-6);
        assertEquals(30.0, resMgr.getCurrent(uuid, ResourceType.MP), 1e-6);
    }

    // ==================== B1: ATOMIC MUTATION & VERSION TESTS (3) ====================

    @Test
    void b1ConcurrentSnapshotCannotObserveNewResourceWithOldVersion() throws Exception {
        File dbFile = tempDir.resolve("b1_atomic.db").toFile();
        databaseManager = new DatabaseManager(dbFile, TEST_LOGGER);
        databaseManager.initialize();

        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        StatManager statManager = newStatManager();
        ResourceManager resourceManager = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT, databaseManager, resRepo, TEST_LOGGER);

        UUID uuid = UUID.randomUUID();
        CharacterData data = CharacterData.createNew(uuid, "AtomicHero", Race.HUMAN, 1, 1000L);
        insertPlayer(charRepo, data);
        resourceManager.loadOrInitializeAsync(uuid, statManager.recalculate(data), true).join();

        // Mark initial dirty baseline so captureDirtySnapshotVersionForTest returns baseline version if stale
        assertEquals(ResourceOperationResult.SUCCESS, resourceManager.consume(uuid, ResourceType.HP, 10.0)); // 90
        long versionAt90 = resourceManager.captureDirtySnapshotVersionForTest(uuid);
        assertTrue(versionAt90 > 0L);

        ExecutorService helperExec = Executors.newSingleThreadExecutor();
        CountDownLatch snapshotStarted = new CountDownLatch(1);
        CountDownLatch allowHookContinue = new CountDownLatch(1);
        AtomicLong snapshotVersionSeen = new AtomicLong(-1L);
        CompletableFuture<Void> concurrentSnapshot = new CompletableFuture<>();

        resourceManager.setBeforeVersionIncrementHookForTest(() -> {
            helperExec.submit(() -> {
                snapshotStarted.countDown();
                try {
                    long ver = resourceManager.captureDirtySnapshotVersionForTest(uuid);
                    snapshotVersionSeen.set(ver);
                    concurrentSnapshot.complete(null);
                } catch (Throwable ex) {
                    concurrentSnapshot.completeExceptionally(ex);
                }
            });
            try {
                assertTrue(snapshotStarted.await(3, TimeUnit.SECONDS));
                // Give snapshot thread a moment to contend on ManagedEntry lock while we hold it
                assertFalse(concurrentSnapshot.isDone(),
                        "snapshotIfDirty MUST block while mutation holds ManagedEntry lock");
                assertTrue(allowHookContinue.await(3, TimeUnit.SECONDS));
            } catch (InterruptedException ex) {
                Thread.currentThread().interrupt();
            }
        });

        // Release latch asynchronously once hook thread begins waiting on entry lock
        CompletableFuture.runAsync(() -> {
            try {
                assertTrue(snapshotStarted.await(3, TimeUnit.SECONDS));
                allowHookContinue.countDown();
            } catch (InterruptedException ignored) {
                allowHookContinue.countDown();
            }
        });

        assertEquals(ResourceOperationResult.SUCCESS, resourceManager.consume(uuid, ResourceType.HP, 20.0)); // 70
        resourceManager.setBeforeVersionIncrementHookForTest(null);
        concurrentSnapshot.get(3, TimeUnit.SECONDS);
        helperExec.shutdownNow();

        assertTrue(snapshotVersionSeen.get() > versionAt90,
                "Snapshot must NEVER observe new 70 HP paired with old versionAt90");
    }

    @Test
    void b1NewerMutationRemainsDirtyAfterOlderSnapshotCommits() throws Exception {
        File dbFile = tempDir.resolve("b1_dirty_retained.db").toFile();
        databaseManager = new DatabaseManager(dbFile, TEST_LOGGER);
        databaseManager.initialize();

        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        StatManager statManager = newStatManager();
        ResourceManager resourceManager = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT, databaseManager, resRepo, TEST_LOGGER);

        UUID uuid = UUID.randomUUID();
        CharacterData data = CharacterData.createNew(uuid, "DirtyRetain", Race.HUMAN, 1, 1000L);
        insertPlayer(charRepo, data);
        resourceManager.loadOrInitializeAsync(uuid, statManager.recalculate(data), true).join();

        assertEquals(ResourceOperationResult.SUCCESS, resourceManager.consume(uuid, ResourceType.HP, 10.0)); // 90

        // Pause dbWorker right AFTER snapshot is captured (before commit finishes), mutate to 60 on caller thread
        CountDownLatch workerBlocking = new CountDownLatch(1);
        CountDownLatch allowCommit = new CountDownLatch(1);
        databaseManager.supplyAsync(conn -> {
            workerBlocking.countDown();
            try {
                allowCommit.await(5, TimeUnit.SECONDS);
            } catch (InterruptedException ex) {
                Thread.currentThread().interrupt();
            }
            return null;
        });
        assertTrue(workerBlocking.await(3, TimeUnit.SECONDS));

        CompletableFuture<Integer> oldFlush = resourceManager.flushDirtyAsync(); // captures 90 HP behind blocking task
        assertEquals(ResourceOperationResult.SUCCESS, resourceManager.consume(uuid, ResourceType.HP, 30.0)); // 60 HP
        allowCommit.countDown();

        assertEquals(1, oldFlush.join());
        assertTrue(resourceManager.isDirty(uuid), "Newer 60 HP mutation MUST remain dirty after old 90 HP flush commits");

        assertEquals(1, resourceManager.flushDirtyAsync().join());
        assertFalse(resourceManager.isDirty(uuid));
        assertEquals(60.0, TestDatabaseAccess.executeSync(databaseManager, conn -> resRepo.findByUuid(conn, uuid)).orElseThrow().currentHp(), 1e-6);
    }

    @Test
    void b1FailedConsumeRestoreOrUnchangedSetMaxNeverAdvancesVersion() throws SQLException {
        File dbFile = tempDir.resolve("b1_noop_version.db").toFile();
        databaseManager = new DatabaseManager(dbFile, TEST_LOGGER);
        databaseManager.initialize();

        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        StatManager statManager = newStatManager();
        ResourceManager resourceManager = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT, databaseManager, resRepo, TEST_LOGGER);

        UUID uuid = UUID.randomUUID();
        CharacterData data = CharacterData.createNew(uuid, "NoopHero", Race.HUMAN, 1, 1000L);
        insertPlayer(charRepo, data);
        resourceManager.loadOrInitializeAsync(uuid, statManager.recalculate(data), true).join();
        assertFalse(resourceManager.isDirty(uuid));

        assertEquals(ResourceOperationResult.INVALID_AMOUNT, resourceManager.consume(uuid, ResourceType.HP, -5.0));
        assertEquals(ResourceOperationResult.INSUFFICIENT_RESOURCE, resourceManager.consume(uuid, ResourceType.HP, 999.0));
        assertEquals(ResourceOperationResult.ALREADY_FULL, resourceManager.restore(uuid, ResourceType.HP, 10.0));
        assertEquals(ResourceOperationResult.SUCCESS, resourceManager.setMax(uuid, ResourceType.HP, 150.0));

        assertFalse(resourceManager.isDirty(uuid), "No-op or max-increase mutations must NOT mark dirty");
        assertEquals(0, resourceManager.flushDirtyAsync().join());
    }

    // ==================== C1: RETRY BACKOFF & DEAD-LETTER TESTS (8) ====================

    @Test
    void c1DoesNotRetryBeforeNextRetryAt() throws SQLException {
        File dbFile = tempDir.resolve("c1_before_delay.db").toFile();
        Path recoveryPath = tempDir.resolve("c1_before_delay_recovery.log");
        databaseManager = new DatabaseManager(dbFile, TEST_LOGGER);
        databaseManager.initialize();

        MutableClock clock = new MutableClock(1_000_000L);
        RetryPolicy policy = new RetryPolicy(5_000L, 900_000L, 10);
        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        ResourceManager resourceManager = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT, databaseManager, resRepo, TEST_LOGGER,
                clock, policy, new ResourceRecoveryLog(recoveryPath, TEST_LOGGER));

        UUID uuid = UUID.randomUUID();
        CharacterData data = CharacterData.createNew(uuid, "BackoffHero", Race.HUMAN, 1, 1000L);
        insertPlayer(charRepo, data);
        resourceManager.loadOrInitializeAsync(uuid, statManagerCalc(data), true).join();

        installUpdateFailureTrigger("fail_once");
        resourceManager.consume(uuid, ResourceType.HP, 20.0); // 80
        resourceManager.unloadAndSaveAsync(uuid).join();

        PendingRetryRecord retry = resourceManager.getPendingRetry(uuid).orElseThrow();
        assertEquals(1, retry.attemptCount());
        assertEquals(1_005_000L, retry.nextRetryAt());

        // Drop trigger, advance clock only 4,999 ms -> MUST NOT retry before nextRetryAt!
        dropTrigger("fail_once");
        clock.advanceMillis(4_999L);
        assertEquals(0, resourceManager.flushDirtyAsync().join());
        assertTrue(resourceManager.hasPendingRetry(uuid));

        // Reach exact nextRetryAt (+1 ms -> 5,000 ms elapsed) -> retry succeeds!
        clock.advanceMillis(1L);
        assertEquals(1, resourceManager.flushDirtyAsync().join());
        assertFalse(resourceManager.hasPendingRetry(uuid));
    }

    @Test
    void c1ExponentialBackoffAndMaxDelayCap() throws SQLException {
        RetryPolicy policy = new RetryPolicy(5_000L, 25_000L, 10);
        assertEquals(5_000L, policy.computeBackoffMillis(1));
        assertEquals(10_000L, policy.computeBackoffMillis(2));
        assertEquals(20_000L, policy.computeBackoffMillis(3));
        assertEquals(25_000L, policy.computeBackoffMillis(4)); // capped at 25s
        assertEquals(25_000L, policy.computeBackoffMillis(5));

        File dbFile = tempDir.resolve("c1_exp_backoff.db").toFile();
        databaseManager = new DatabaseManager(dbFile, TEST_LOGGER);
        databaseManager.initialize();

        MutableClock clock = new MutableClock(10_000L);
        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        ResourceManager resourceManager = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT, databaseManager, resRepo, TEST_LOGGER,
                clock, policy, new ResourceRecoveryLog(tempDir.resolve("c1_exp_recovery.log"), TEST_LOGGER));

        UUID uuid = UUID.randomUUID();
        CharacterData data = CharacterData.createNew(uuid, "ExpHero", Race.HUMAN, 1, 1000L);
        insertPlayer(charRepo, data);
        resourceManager.loadOrInitializeAsync(uuid, statManagerCalc(data), true).join();
        installUpdateFailureTrigger("fail_exp");

        resourceManager.consume(uuid, ResourceType.HP, 10.0);
        resourceManager.unloadAndSaveAsync(uuid).join();
        assertEquals(10_000L + 5_000L, resourceManager.getPendingRetry(uuid).orElseThrow().nextRetryAt());

        clock.advanceMillis(5_000L);
        resourceManager.flushDirtyAsync().join();
        assertEquals(15_000L + 10_000L, resourceManager.getPendingRetry(uuid).orElseThrow().nextRetryAt());

        clock.advanceMillis(10_000L);
        resourceManager.flushDirtyAsync().join();
        assertEquals(25_000L + 20_000L, resourceManager.getPendingRetry(uuid).orElseThrow().nextRetryAt());

        clock.advanceMillis(20_000L);
        resourceManager.flushDirtyAsync().join();
        PendingRetryRecord capped = resourceManager.getPendingRetry(uuid).orElseThrow();
        assertEquals(4, capped.attemptCount());
        assertEquals(45_000L + 25_000L, capped.nextRetryAt());
    }

    @Test
    void c1StopsRetryingAfterMaxAttemptsAndExportsToDeadLetter() throws Exception {
        File dbFile = tempDir.resolve("c1_max_attempts.db").toFile();
        Path recoveryPath = tempDir.resolve("c1_deadletter.log");
        databaseManager = new DatabaseManager(dbFile, TEST_LOGGER);
        databaseManager.initialize();

        MutableClock clock = new MutableClock(5_000L);
        RetryPolicy policy = new RetryPolicy(5_000L, 60_000L, 3);
        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        ResourceManager resourceManager = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT, databaseManager, resRepo, TEST_LOGGER,
                clock, policy, new ResourceRecoveryLog(recoveryPath, TEST_LOGGER));

        UUID uuid = UUID.randomUUID();
        CharacterData data = CharacterData.createNew(uuid, "DeadLetter", Race.HUMAN, 1, 1000L);
        insertPlayer(charRepo, data);
        resourceManager.loadOrInitializeAsync(uuid, statManagerCalc(data), true).join();
        installUpdateFailureTrigger("fail_forever");

        resourceManager.consume(uuid, ResourceType.HP, 25.0);
        resourceManager.unloadAndSaveAsync(uuid).join();
        assertEquals(1, resourceManager.getPendingRetry(uuid).orElseThrow().attemptCount());

        clock.advanceMillis(5_000L);
        resourceManager.flushDirtyAsync().join();
        assertEquals(2, resourceManager.getPendingRetry(uuid).orElseThrow().attemptCount());

        clock.advanceMillis(10_000L);
        resourceManager.flushDirtyAsync().join();

        assertFalse(resourceManager.hasPendingRetry(uuid), "Pending retry must be evicted after hitting maxAttempts=3");
        assertTrue(Files.exists(recoveryPath));
        assertEquals(1, Files.readAllLines(recoveryPath).size());
    }

    @Test
    void c1RecoveryRecordContainsUuidResourcesVersionTimestampAttemptsAndReason() throws Exception {
        File dbFile = tempDir.resolve("c1_record_fields.db").toFile();
        Path recoveryPath = tempDir.resolve("c1_fields_recovery.log");
        databaseManager = new DatabaseManager(dbFile, TEST_LOGGER);
        databaseManager.initialize();

        MutableClock clock = new MutableClock(2_000L);
        RetryPolicy policy = new RetryPolicy(1_000L, 10_000L, 2);
        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        ResourceManager resourceManager = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT, databaseManager, resRepo, TEST_LOGGER,
                clock, policy, new ResourceRecoveryLog(recoveryPath, TEST_LOGGER));

        UUID uuid = UUID.randomUUID();
        CharacterData data = CharacterData.createNew(uuid, "FieldsHero", Race.HUMAN, 1, 1000L);
        insertPlayer(charRepo, data);
        resourceManager.loadOrInitializeAsync(uuid, statManagerCalc(data), true).join();
        installUpdateFailureTrigger("fail_fields");

        resourceManager.consume(uuid, ResourceType.HP, 12.0);    // 88
        resourceManager.consume(uuid, ResourceType.MP, 5.0);     // 45
        resourceManager.consume(uuid, ResourceType.STA, 20.0);   // 80
        resourceManager.consume(uuid, ResourceType.POISE, 7.0);  // 43
        resourceManager.unloadAndSaveAsync(uuid).join();

        clock.advanceMillis(1_000L);
        resourceManager.flushDirtyAsync().join();

        String line = Files.readString(recoveryPath);
        assertTrue(line.contains("source=PERIODIC_FLUSH_RETRY_EXHAUSTED"));
        assertTrue(line.contains("uuid=" + uuid));
        assertTrue(line.contains("hp=88.0"));
        assertTrue(line.contains("mp=45.0"));
        assertTrue(line.contains("sta=80.0"));
        assertTrue(line.contains("poise=43.0"));
        assertTrue(line.contains("version="));
        assertTrue(line.contains("updatedAt=2000"));
        assertTrue(line.contains("attempts=2"));
        assertTrue(line.contains("firstFailedAt=2000"));
        assertTrue(line.contains("reason="));
    }

    @Test
    void c1NewerSnapshotReplacesOlderPendingRetryRecord() throws SQLException {
        File dbFile = tempDir.resolve("c1_replace_newer.db").toFile();
        databaseManager = new DatabaseManager(dbFile, TEST_LOGGER);
        databaseManager.initialize();

        MutableClock clock = new MutableClock(50_000L);
        RetryPolicy policy = new RetryPolicy(5_000L, 60_000L, 10);
        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        ResourceManager resourceManager = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT, databaseManager, resRepo, TEST_LOGGER,
                clock, policy, new ResourceRecoveryLog(tempDir.resolve("c1_rep_recovery.log"), TEST_LOGGER));

        UUID uuid = UUID.randomUUID();
        CharacterData data = CharacterData.createNew(uuid, "SupersedeHero", Race.HUMAN, 1, 1000L);
        insertPlayer(charRepo, data);
        CharacterStats stats = statManagerCalc(data);
        resourceManager.loadOrInitializeAsync(uuid, stats, true).join();
        installUpdateFailureTrigger("fail_replace");

        // Fail #1 at 70 HP
        resourceManager.consume(uuid, ResourceType.HP, 30.0);
        resourceManager.unloadAndSaveAsync(uuid).join();
        PendingRetryRecord first = resourceManager.getPendingRetry(uuid).orElseThrow();
        assertEquals(70.0, first.stored().currentHp(), 1e-6);

        // Player rejoins while retry still pending, consumes 25 more HP -> 45 HP, logs out again
        resourceManager.loadOrInitializeAsync(uuid, stats, true).join();
        assertEquals(70.0, resourceManager.getCurrent(uuid, ResourceType.HP), 1e-6);
        resourceManager.consume(uuid, ResourceType.HP, 25.0);
        resourceManager.unloadAndSaveAsync(uuid).join();

        PendingRetryRecord second = resourceManager.getPendingRetry(uuid).orElseThrow();
        assertEquals(45.0, second.stored().currentHp(), 1e-6);
        assertTrue(second.version() > first.version());
    }

    @Test
    void c1SuccessfulRetryRemovesPendingRecord() throws SQLException {
        File dbFile = tempDir.resolve("c1_clear_success.db").toFile();
        databaseManager = new DatabaseManager(dbFile, TEST_LOGGER);
        databaseManager.initialize();

        MutableClock clock = new MutableClock(1_000L);
        RetryPolicy policy = new RetryPolicy(5_000L, 60_000L, 10);
        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        ResourceManager resourceManager = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT, databaseManager, resRepo, TEST_LOGGER,
                clock, policy, new ResourceRecoveryLog(tempDir.resolve("c1_clr_recovery.log"), TEST_LOGGER));

        UUID uuid = UUID.randomUUID();
        CharacterData data = CharacterData.createNew(uuid, "RecoverRetry", Race.HUMAN, 1, 1000L);
        insertPlayer(charRepo, data);
        resourceManager.loadOrInitializeAsync(uuid, statManagerCalc(data), true).join();
        installUpdateFailureTrigger("fail_recover");

        resourceManager.consume(uuid, ResourceType.MP, 17.0);
        resourceManager.unloadAndSaveAsync(uuid).join();
        assertTrue(resourceManager.hasPendingRetry(uuid));

        dropTrigger("fail_recover");
        clock.advanceMillis(5_000L);
        assertEquals(1, resourceManager.flushDirtyAsync().join());
        assertFalse(resourceManager.hasPendingRetry(uuid));
        assertEquals(33.0, TestDatabaseAccess.executeSync(databaseManager, conn -> resRepo.findByUuid(conn, uuid)).orElseThrow().currentMp(), 1e-6);
    }

    @Test
    void c1SingleFailingUuidNeverBlocksOtherPlayersInSameFlushBatch() throws SQLException {
        File dbFile = tempDir.resolve("c1_isolation.db").toFile();
        databaseManager = new DatabaseManager(dbFile, TEST_LOGGER);
        databaseManager.initialize();

        MutableClock clock = new MutableClock(10_000L);
        RetryPolicy policy = new RetryPolicy(5_000L, 60_000L, 10);
        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        StatManager statManager = newStatManager();
        ResourceManager resourceManager = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT, databaseManager, resRepo, TEST_LOGGER,
                clock, policy, new ResourceRecoveryLog(tempDir.resolve("c1_iso_recovery.log"), TEST_LOGGER));

        UUID failingUuid = UUID.randomUUID();
        UUID healthyUuid = UUID.randomUUID();
        CharacterData failingData = CharacterData.createNew(failingUuid, "BadPlayer", Race.HUMAN, 1, 1000L);
        CharacterData healthyData = CharacterData.createNew(healthyUuid, "GoodPlayer", Race.HUMAN, 1, 1000L);
        insertPlayer(charRepo, failingData);
        insertPlayer(charRepo, healthyData);

        resourceManager.loadOrInitializeAsync(failingUuid, statManager.recalculate(failingData), true).join();
        resourceManager.loadOrInitializeAsync(healthyUuid, statManager.recalculate(healthyData), true).join();

        // Block ONLY failingUuid in SQLite trigger
        TestDatabaseAccess.executeSync(databaseManager, conn -> {
            try (Statement stmt = conn.createStatement()) {
                stmt.execute("""
                        CREATE TRIGGER block_one_uuid
                        BEFORE UPDATE ON character_resources
                        WHEN NEW.uuid = '%s'
                        BEGIN
                            SELECT RAISE(ABORT, 'Single UUID failure');
                        END;
                        """.formatted(failingUuid.toString()));
            }
            return null;
        });

        resourceManager.consume(failingUuid, ResourceType.HP, 40.0); // 60 HP
        resourceManager.consume(healthyUuid, ResourceType.HP, 35.0); // 65 HP

        int written = resourceManager.flushDirtyAsync().join();
        assertEquals(1, written, "Healthy player must still succeed via per-UUID isolation");
        assertFalse(resourceManager.isDirty(healthyUuid));
        assertTrue(resourceManager.hasPendingRetry(failingUuid));

        StoredResources healthyPersisted = TestDatabaseAccess.executeSync(databaseManager, conn ->
                resRepo.findByUuid(conn, healthyUuid)).orElseThrow();
        assertEquals(65.0, healthyPersisted.currentHp(), 1e-6);
    }

    @Test
    void c1OnlineMutationSupersedesOlderOfflineRetryBackoffAndSavesImmediately() throws SQLException {
        File dbFile = tempDir.resolve("c1_online_supersede.db").toFile();
        databaseManager = new DatabaseManager(dbFile, TEST_LOGGER);
        databaseManager.initialize();

        MutableClock clock = new MutableClock(20_000L);
        RetryPolicy policy = new RetryPolicy(30_000L, 900_000L, 10);
        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        ResourceManager resourceManager = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT, databaseManager, resRepo, TEST_LOGGER,
                clock, policy, new ResourceRecoveryLog(tempDir.resolve("c1_sup_recovery.log"), TEST_LOGGER));

        UUID uuid = UUID.randomUUID();
        CharacterData data = CharacterData.createNew(uuid, "SupersedeOnline", Race.HUMAN, 1, 1000L);
        insertPlayer(charRepo, data);
        CharacterStats stats = statManagerCalc(data);
        resourceManager.loadOrInitializeAsync(uuid, stats, true).join();

        installUpdateFailureTrigger("fail_online_sup");
        resourceManager.consume(uuid, ResourceType.HP, 15.0); // 85
        resourceManager.unloadAndSaveAsync(uuid).join();
        assertEquals(20_000L + 30_000L, resourceManager.getPendingRetry(uuid).orElseThrow().nextRetryAt());

        // DB recovers and player relogs + mutates to 55 HP before 30s backoff expires
        dropTrigger("fail_online_sup");
        clock.advanceMillis(1_000L);
        resourceManager.loadOrInitializeAsync(uuid, stats, true).join();
        resourceManager.consume(uuid, ResourceType.HP, 30.0); // 55 HP (newer version!)

        // Newer online version must NOT be blocked by older backoff
        assertEquals(1, resourceManager.flushDirtyAsync().join());
        assertFalse(resourceManager.hasPendingRetry(uuid));
        assertEquals(55.0, TestDatabaseAccess.executeSync(databaseManager, conn -> resRepo.findByUuid(conn, uuid)).orElseThrow().currentHp(), 1e-6);
    }

    // ==================== HELPERS ====================

    private void insertPlayer(CharacterRepository charRepo, CharacterData data) throws SQLException {
        boolean inserted = TestDatabaseAccess.executeSync(databaseManager, conn -> charRepo.insert(conn, data));
        assertTrue(inserted);
    }

    private void installUpdateFailureTrigger(String triggerName) throws SQLException {
        TestDatabaseAccess.executeSync(databaseManager, conn -> {
            try (Statement stmt = conn.createStatement()) {
                stmt.execute("""
                        CREATE TRIGGER %s
                        BEFORE UPDATE ON character_resources
                        BEGIN
                            SELECT RAISE(ABORT, 'Simulated DB write error');
                        END;
                        """.formatted(triggerName));
            }
            return null;
        });
    }

    private void dropTrigger(String triggerName) throws SQLException {
        TestDatabaseAccess.executeSync(databaseManager, conn -> {
            try (Statement stmt = conn.createStatement()) {
                stmt.execute("DROP TRIGGER IF EXISTS " + triggerName);
            }
            return null;
        });
    }

    private static StatManager newStatManager() {
        return new StatManager(
                StatConfig.defaults(),
                RaceModifierRegistry.blueprintDefaults(),
                ClassModifierRegistry.blueprintDefaults()
        );
    }

    private static CharacterStats statManagerCalc(CharacterData data) {
        return newStatManager().recalculate(data);
    }
}

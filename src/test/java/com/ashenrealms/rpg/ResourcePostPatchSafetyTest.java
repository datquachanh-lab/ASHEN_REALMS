package com.ashenrealms.rpg;

import com.ashenrealms.rpg.database.TestDatabaseAccess;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.character.CharacterManager;
import com.ashenrealms.rpg.character.ProgressionRuleConfig;
import com.ashenrealms.rpg.database.CharacterRepository;
import com.ashenrealms.rpg.database.DatabaseManager;
import com.ashenrealms.rpg.database.DatabaseMigration;
import com.ashenrealms.rpg.database.ResourceRepository;
import com.ashenrealms.rpg.database.ShutdownResult;
import com.ashenrealms.rpg.database.V1InitialSchemaMigration;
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
import com.ashenrealms.rpg.stats.ClassModifierRegistry;
import com.ashenrealms.rpg.stats.RaceModifierRegistry;
import com.ashenrealms.rpg.stats.StatConfig;
import com.ashenrealms.rpg.stats.StatManager;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.io.BufferedReader;
import java.io.File;
import java.io.IOException;
import java.io.InputStreamReader;
import java.io.OutputStreamWriter;
import java.io.PrintWriter;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.channels.FileLock;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.sql.Connection;
import java.sql.SQLException;
import java.sql.Statement;
import java.time.Clock;
import java.time.Instant;
import java.time.ZoneId;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicLong;
import java.util.concurrent.atomic.AtomicReference;
import java.util.logging.Logger;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotSame;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * Deterministic post-patch safety remediation tests for D1 (deferred connection close,
 * JVM+OS DB ownership guard, CharacterManager shutdown timeout) and C1 (durability-before-eviction,
 * strict byte cap, CRC32 integrity, non-blocking map compute, and no infinite online retry loop).
 */
class ResourcePostPatchSafetyTest {

    private static final Logger TEST_LOGGER = Logger.getLogger("PostPatchSafetyTest");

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

    private final List<DatabaseManager> managedDatabases = new ArrayList<>();

    @AfterEach
    void tearDown() {
        for (DatabaseManager dm : managedDatabases) {
            if (dm != null) {
                dm.setConnectionCloseActionForTest(null);
                dm.shutdown();
            }
        }
        managedDatabases.clear();
        Thread.interrupted();
    }

    private DatabaseManager track(DatabaseManager dm) {
        managedDatabases.add(dm);
        return dm;
    }

    // ==================== D1: DEFERRED CLOSE & OWNERSHIP GUARD (5) ====================

    @Test
    void d1WorkerUnblockingAfterTimeoutClosesConnectionDeferred() throws Exception {
        File dbFile = tempDir.resolve("d1_deferred_close.db").toFile();
        DatabaseManager dm = track(new DatabaseManager(dbFile, TEST_LOGGER));
        dm.initialize();
        assertTrue(dm.isOwnershipHeld());
        assertFalse(dm.isConnectionClosed());

        CountDownLatch workerStarted = new CountDownLatch(1);
        CountDownLatch releaseWorker = new CountDownLatch(1);
        CountDownLatch deferredClosedLatch = new CountDownLatch(1);

        dm.setAfterDeferredCloseHookForTest(deferredClosedLatch::countDown);
        CompletableFuture<Void> task = dm.runAsync(conn -> {
            workerStarted.countDown();
            while (releaseWorker.getCount() > 0) {
                try {
                    if (releaseWorker.await(5, TimeUnit.SECONDS)) {
                        break;
                    }
                } catch (InterruptedException ignored) {
                    // Simulate native SQLite call ignoring Thread.interrupt
                }
            }
        });

        assertTrue(workerStarted.await(3, TimeUnit.SECONDS));

        long startMs = System.currentTimeMillis();
        ShutdownResult result;
        try {
            result = dm.shutdownWithFlush(() -> true, 40L, 40L, 40L);
            long elapsedMs = System.currentTimeMillis() - startMs;

            assertTrue(elapsedMs < 2000L, "Main thread shutdown must stay bounded");
            assertFalse(result.isClean());
            assertFalse(result.workerTerminatedCleanly());
            assertFalse(result.connectionClosedCleanly());
            assertTrue(dm.isCloseRequested());
            assertTrue(dm.isOwnershipHeld(), "Ownership must stay held until deferred close runs");
            assertFalse(dm.isConnectionClosed());
        } finally {
            releaseWorker.countDown();
        }

        task.join();
        assertTrue(deferredClosedLatch.await(3, TimeUnit.SECONDS),
                "Exiting worker must execute deferred connection close");
        assertTrue(dm.isConnectionClosed(), "Connection must be closed after worker exit");
        assertFalse(dm.isOwnershipHeld(), "Ownership must be released after deferred close");
    }

    @Test
    void d1SecondDatabaseManagerRejectedWhileOldWorkerStillHoldsDb() throws Exception {
        File dbFile = tempDir.resolve("d1_reject_dual_owner.db").toFile();
        DatabaseManager dm1 = track(new DatabaseManager(dbFile, TEST_LOGGER));
        dm1.initialize();

        CountDownLatch workerStarted = new CountDownLatch(1);
        CountDownLatch releaseWorker = new CountDownLatch(1);
        CountDownLatch deferredClosedLatch = new CountDownLatch(1);
        dm1.setAfterDeferredCloseHookForTest(deferredClosedLatch::countDown);

        CompletableFuture<Void> task = dm1.runAsync(conn -> {
            workerStarted.countDown();
            while (releaseWorker.getCount() > 0) {
                try {
                    if (releaseWorker.await(5, TimeUnit.SECONDS)) {
                        break;
                    }
                } catch (InterruptedException ignored) {
                }
            }
        });
        assertTrue(workerStarted.await(3, TimeUnit.SECONDS));

        try {
            ShutdownResult result = dm1.shutdownWithFlush(() -> true, 40L, 40L, 40L);
            assertFalse(result.isClean());
            assertTrue(dm1.isOwnershipHeld());

            // Simulate plugin /reload creating a second DatabaseManager pointing to same file (using relative/different File path form too)
            DatabaseManager dm2 = track(new DatabaseManager(dbFile.getCanonicalFile(), TEST_LOGGER));
            SQLException ex = assertThrows(SQLException.class, dm2::initialize);
            assertTrue(ex.getMessage().contains("already owned") || ex.getMessage().contains("already locked"),
                    "Expected clear DB ownership error, got: " + ex.getMessage());
            assertFalse(dm2.isInitialized());
            assertFalse(dm2.isOwnershipHeld());
        } finally {
            releaseWorker.countDown();
        }

        task.join();
        assertTrue(deferredClosedLatch.await(3, TimeUnit.SECONDS));
    }

    @Test
    void d1SecondDatabaseManagerAllowedAfterOldWorkerDeferredCloseCompletes() throws Exception {
        File dbFile = tempDir.resolve("d1_allow_after_deferred.db").toFile();
        DatabaseManager dm1 = track(new DatabaseManager(dbFile, TEST_LOGGER));
        dm1.initialize();

        CharacterRepository charRepo = new CharacterRepository();
        UUID uuid = UUID.randomUUID();
        TestDatabaseAccess.executeSync(dm1, conn -> charRepo.insert(conn, CharacterData.createNew(uuid, "Handover", Race.HUMAN, 1, 1000L)));

        CountDownLatch workerStarted = new CountDownLatch(1);
        CountDownLatch releaseWorker = new CountDownLatch(1);
        CountDownLatch deferredClosedLatch = new CountDownLatch(1);
        dm1.setAfterDeferredCloseHookForTest(deferredClosedLatch::countDown);

        CompletableFuture<Void> task = dm1.runAsync(conn -> {
            workerStarted.countDown();
            while (releaseWorker.getCount() > 0) {
                try {
                    if (releaseWorker.await(5, TimeUnit.SECONDS)) {
                        break;
                    }
                } catch (InterruptedException ignored) {
                }
            }
        });
        assertTrue(workerStarted.await(3, TimeUnit.SECONDS));

        ShutdownResult res = dm1.shutdownWithFlush(() -> true, 40L, 40L, 40L);
        assertFalse(res.connectionClosedCleanly());

        // Release old worker -> deferred close finishes cleanly and yields ownership
        releaseWorker.countDown();
        task.join();
        assertTrue(deferredClosedLatch.await(3, TimeUnit.SECONDS));
        assertTrue(dm1.isConnectionClosed());
        assertFalse(dm1.isOwnershipHeld());

        // New instance can now initialize and query the same database cleanly
        DatabaseManager dm2 = track(new DatabaseManager(dbFile, TEST_LOGGER));
        dm2.initialize();
        assertTrue(dm2.isOwnershipHeld());
        CharacterData loaded = TestDatabaseAccess.executeSync(dm2, conn -> charRepo.findByUuid(conn, uuid)).orElseThrow();
        assertEquals("Handover", loaded.getUsername());
    }

    @Test
    void d1CharacterManagerShutdownHonorsShutdownLockTimeout() throws Exception {
        // Part A: verify custom lockTimeoutMs passed to shutdownWithFlush flows into CharacterManager.saveAllBlocking()
        File dbFileA = tempDir.resolve("d1_charmgr_timeout_a.db").toFile();
        DatabaseManager dmA = track(new DatabaseManager(dbFileA, TEST_LOGGER));
        dmA.initialize();

        CharacterRepository charRepo = new CharacterRepository();
        CharacterManager charMgrA = new CharacterManager(dmA, charRepo, ProgressionRuleConfig.defaults(), TEST_LOGGER);
        UUID uuidA = UUID.randomUUID();
        TestDatabaseAccess.executeSync(dmA, conn -> charRepo.insert(conn, CharacterData.createNew(uuidA, "CharTimeA", Race.HUMAN, 1, 1000L)));
        charMgrA.loadPlayer(uuidA, "CharTimeA").join().orElseThrow();
        assertTrue(charMgrA.getCached(uuidA).isPresent());

        ShutdownResult resA = dmA.shutdownWithFlush(charMgrA::saveAllBlocking, 200L, 200L, 123L);
        assertTrue(resA.isClean());
        assertEquals(123L, dmA.getLastSyncTimeoutMillisForTest(),
                "CharacterManager.saveAllBlocking must honor DatabaseManager.getShutdownLockTimeoutMillis()");

        // Part B: a live worker retains ownership and the coordinator skips the character flush.
        File dbFileB = tempDir.resolve("d1_charmgr_timeout_b.db").toFile();
        DatabaseManager dmB = track(new DatabaseManager(dbFileB, TEST_LOGGER));
        dmB.initialize();

        CharacterManager charMgrB = new CharacterManager(dmB, charRepo, ProgressionRuleConfig.defaults(), TEST_LOGGER);
        UUID uuidB = UUID.randomUUID();
        TestDatabaseAccess.executeSync(dmB, conn -> charRepo.insert(conn, CharacterData.createNew(uuidB, "CharTimeB", Race.HUMAN, 1, 1000L)));
        charMgrB.loadPlayer(uuidB, "CharTimeB").join().orElseThrow();

        CountDownLatch workerStarted = new CountDownLatch(1);
        CountDownLatch releaseWorker = new CountDownLatch(1);
        CountDownLatch deferredClosed = new CountDownLatch(1);
        dmB.setAfterDeferredCloseHookForTest(deferredClosed::countDown);
        dmB.runAsync(conn -> {
            workerStarted.countDown();
            while (releaseWorker.getCount() > 0) {
                try {
                    if (releaseWorker.await(5, TimeUnit.SECONDS)) {
                        break;
                    }
                } catch (InterruptedException ignored) {
                }
            }
        });
        assertTrue(workerStarted.await(3, TimeUnit.SECONDS));

        var flushCalls = new AtomicInteger();
        try {
            ShutdownResult resB = dmB.shutdownWithFlush(() -> {
                flushCalls.incrementAndGet();
                return charMgrB.saveAllBlocking();
            }, 40L, 40L, 77L);
            assertFalse(resB.isClean());
            assertFalse(resB.workerTerminatedCleanly());
            assertFalse(resB.flushSucceeded());
            assertFalse(resB.connectionClosedCleanly());
            assertEquals(0, flushCalls.get());
            assertEquals(DatabaseManager.ShutdownState.SHUTDOWN_INCOMPLETE, dmB.getShutdownState());
            assertTrue(dmB.isOwnershipHeld());
            assertTrue(dmB.isCloseRequested());
            assertFalse(dmB.isConnectionClosed());
            assertTrue(Files.notExists(tempDir.resolve("character_recovery.log")));
        } finally {
            releaseWorker.countDown();
            assertTrue(deferredClosed.await(3, TimeUnit.SECONDS));
        }
        assertEquals(DatabaseManager.ShutdownState.TERMINATED, dmB.getShutdownState());
        assertTrue(dmB.isConnectionClosed());
        assertFalse(dmB.isOwnershipHeld());
        assertTrue(charMgrB.getCached(uuidB).isPresent(), "Skipped flush must preserve the cached character");
    }

    @Test
    void d1FailedConnectionCloseRetainsOwnershipGuard() throws Exception {
        Path dbFile = tempDir.resolve("d1_close_fail_ownership.db");
        Path output = tempDir.resolve("close-failure-child.log");
        Process child = new ProcessBuilder(
                Path.of(System.getProperty("java.home"), "bin", "java").toString(),
                "-cp", System.getProperty("surefire.test.class.path", System.getProperty("java.class.path")),
                FailedCloseScenario.class.getName(), dbFile.toString())
                .redirectErrorStream(true).redirectOutput(output.toFile()).start();
        try {
            assertTrue(child.waitFor(20, TimeUnit.SECONDS), "Close-failure child timed out");
            assertEquals(0, child.exitValue(), Files.readString(output));
        } finally {
            if (child.isAlive()) {
                child.destroyForcibly();
                assertTrue(child.waitFor(5, TimeUnit.SECONDS), "Child still holds the temporary database");
            }
        }
    }

    // The failed close intentionally retains real OS handles until this JVM exits.
    static final class FailedCloseScenario {
        public static void main(String[] args) throws SQLException {
            File dbFile = new File(args[0]);
            DatabaseManager first = new DatabaseManager(dbFile, TEST_LOGGER);
            first.initialize();
            first.setConnectionCloseActionForTest(conn -> { throw new SQLException("Simulated close refusal"); });

            ShutdownResult result = first.shutdownWithFlush(() -> true);
            assertFalse(result.isClean());
            assertFalse(result.connectionClosedCleanly());
            assertTrue(first.isOwnershipHeld(), "Ownership guard must stay held when connection.close() fails");
            assertSame(result, first.shutdown());
            DatabaseManager second = new DatabaseManager(dbFile, TEST_LOGGER);
            assertThrows(SQLException.class, second::initialize,
                    "Second DatabaseManager must be rejected while prior connection failed to close");
        }
    }

    // ==================== C1: RECOVERY LOG & DURABILITY REMEDIATION (8) ====================

    @Test
    void c1RecoveryLogRejectsRecordThatWouldExceedMaxBytes() throws Exception {
        Path recoveryPath = tempDir.resolve("c1_strict_cap.log");
        ResourceRecoveryLog measureLog = new ResourceRecoveryLog(recoveryPath, 10_000L, TEST_LOGGER);
        UUID uuid = UUID.randomUUID();
        StoredResources stored = new StoredResources(uuid, 70.0, 30.0, 80.0, 25.0, 1000L);

        assertTrue(measureLog.recordFailure("PERIODIC_FLUSH", stored, 1L, 10, 500L, "Initial DB failure"));
        List<String> lines = Files.readAllLines(recoveryPath);
        assertEquals(1, lines.size());
        assertTrue(ResourceRecoveryLog.verifyRecordLine(lines.get(0)));
        assertFalse(ResourceRecoveryLog.verifyRecordLine(lines.get(0).substring(0, lines.get(0).length() - 6)));

        long firstRecordBytes = Files.size(recoveryPath);
        // Set cap strictly smaller than 2 records: room for 10 bytes more, NOT a full second record
        long strictCap = firstRecordBytes + 10L;
        ResourceRecoveryLog cappedLog = new ResourceRecoveryLog(recoveryPath, strictCap, TEST_LOGGER);

        boolean secondAccepted = cappedLog.recordFailure("PERIODIC_FLUSH", stored, 2L, 10, 600L, "Second record");
        assertFalse(secondAccepted, "Record whose encoded bytes exceed remaining cap must be rejected");
        assertEquals(firstRecordBytes, Files.size(recoveryPath),
                "File size must never exceed maxFileBytes even by one record");
        assertTrue(cappedLog.isSizeCapWarned());
        assertEquals(1, Files.readAllLines(recoveryPath).size());
        assertTrue(ResourceRecoveryLog.verifyRecordLine(Files.readAllLines(recoveryPath).get(0)));
    }

    @Test
    void c1RecoveryLogExactCapDoesNotEvictPendingRetryRecord() throws Exception {
        File dbFile = tempDir.resolve("c1_cap_retains.db").toFile();
        Path recoveryPath = tempDir.resolve("c1_cap_exact.log");
        DatabaseManager dm = track(new DatabaseManager(dbFile, TEST_LOGGER));
        dm.initialize();

        // Pre-seed existing recovery file exactly at cap so any new write is rejected
        ResourceRecoveryLog prefill = new ResourceRecoveryLog(recoveryPath, 10_000L, TEST_LOGGER);
        assertTrue(prefill.recordFailure("PREFILL",
                new StoredResources(UUID.randomUUID(), 10.0, 10.0, 10.0, 10.0, 1L), 1L, 1, 1L, "Prefill"));
        long exactSize = Files.size(recoveryPath);

        MutableClock clock = new MutableClock(10_000L);
        RetryPolicy policy = new RetryPolicy(1_000L, 60_000L, 2);
        ResourceRecoveryLog cappedLog = new ResourceRecoveryLog(recoveryPath, exactSize, TEST_LOGGER);
        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        ResourceManager resMgr = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT, dm, resRepo, TEST_LOGGER, clock, policy, cappedLog);

        UUID uuid = UUID.randomUUID();
        CharacterData data = CharacterData.createNew(uuid, "CapKeep", Race.HUMAN, 1, 1000L);
        TestDatabaseAccess.executeSync(dm, conn -> charRepo.insert(conn, data));
        resMgr.loadOrInitializeAsync(uuid, newStatManager().recalculate(data), true).join();
        installUpdateFailureTrigger(dm, "fail_cap_retain");

        assertEquals(ResourceOperationResult.SUCCESS, resMgr.consume(uuid, ResourceType.HP, 40.0)); // 60 HP
        resMgr.unloadAndSaveAsync(uuid).join();

        clock.advanceMillis(1_000L);
        resMgr.flushDirtyAsync().join();

        assertTrue(resMgr.hasPendingRetry(uuid), "Pending snapshot must NEVER be evicted when recovery log is full");
        assertTrue(resMgr.isPendingRetryExhausted(uuid));
        assertEquals(0L, resMgr.getLastDeadLetteredVersion(uuid));
        PendingRetryRecord retained = resMgr.getPendingRetry(uuid).orElseThrow();
        assertEquals(60.0, retained.stored().currentHp(), 1e-6);
        assertEquals(exactSize, Files.size(recoveryPath));
    }

    @Test
    void c1RecoveryLogIoExceptionPreservesPendingRetryUntilRecovery() throws Exception {
        File dbFile = tempDir.resolve("c1_io_exception_keep.db").toFile();
        Path dirAsRecoveryFile = Files.createDirectory(tempDir.resolve("recovery_is_directory"));
        DatabaseManager dm = track(new DatabaseManager(dbFile, TEST_LOGGER));
        dm.initialize();

        MutableClock clock = new MutableClock(5_000L);
        RetryPolicy policy = new RetryPolicy(1_000L, 30_000L, 2);
        ResourceRecoveryLog failingLog = new ResourceRecoveryLog(dirAsRecoveryFile, TEST_LOGGER);
        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        ResourceManager resMgr = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT, dm, resRepo, TEST_LOGGER, clock, policy, failingLog);

        UUID uuid = UUID.randomUUID();
        CharacterData data = CharacterData.createNew(uuid, "IoKeep", Race.HUMAN, 1, 1000L);
        TestDatabaseAccess.executeSync(dm, conn -> charRepo.insert(conn, data));
        resMgr.loadOrInitializeAsync(uuid, newStatManager().recalculate(data), true).join();
        installUpdateFailureTrigger(dm, "fail_io_keep");

        assertEquals(ResourceOperationResult.SUCCESS, resMgr.consume(uuid, ResourceType.HP, 55.0)); // 45 HP
        resMgr.unloadAndSaveAsync(uuid).join();
        assertTrue(resMgr.hasPendingRetry(uuid));

        // Exhaust maxAttempts=2 while recovery file throws IOException
        clock.advanceMillis(1_000L);
        resMgr.flushDirtyAsync().join();
        assertTrue(resMgr.hasPendingRetry(uuid), "Snapshot must survive recovery file IOException");
        assertTrue(resMgr.isPendingRetryExhausted(uuid));
        assertEquals(45.0, resMgr.getPendingRetry(uuid).orElseThrow().stored().currentHp(), 1e-6);

        // Database recovers; after paused maxDelayMillis window, periodic flush persists 45.0 HP cleanly
        dropTrigger(dm, "fail_io_keep");
        clock.advanceMillis(30_000L);
        assertEquals(1, resMgr.flushDirtyAsync().join());
        assertFalse(resMgr.hasPendingRetry(uuid));
        assertEquals(45.0, TestDatabaseAccess.executeSync(dm, conn -> resRepo.findByUuid(conn, uuid)).orElseThrow().currentHp(), 1e-6);
    }

    @Test
    void c1UnloadRetryExhaustedDoesNotPerformFileIoInsideMapCompute() throws Exception {
        File dbFile = tempDir.resolve("c1_no_io_in_compute.db").toFile();
        Path recoveryPath = tempDir.resolve("c1_no_io_in_compute.log");
        DatabaseManager dm = track(new DatabaseManager(dbFile, TEST_LOGGER));
        dm.initialize();

        MutableClock clock = new MutableClock(10_000L);
        RetryPolicy policy = new RetryPolicy(1_000L, 60_000L, 1); // Exhaust immediately on 1st failure
        ResourceRecoveryLog recoveryLog = new ResourceRecoveryLog(recoveryPath, TEST_LOGGER);
        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        ResourceManager resMgr = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT, dm, resRepo, TEST_LOGGER, clock, policy, recoveryLog);

        UUID uuid = UUID.randomUUID();
        CharacterData data = CharacterData.createNew(uuid, "NoLockIo", Race.HUMAN, 1, 1000L);
        TestDatabaseAccess.executeSync(dm, conn -> charRepo.insert(conn, data));
        resMgr.loadOrInitializeAsync(uuid, newStatManager().recalculate(data), true).join();
        installUpdateFailureTrigger(dm, "fail_no_lock_io");

        CountDownLatch insideFileWrite = new CountDownLatch(1);
        CountDownLatch releaseFileWrite = new CountDownLatch(1);
        recoveryLog.setBeforeWriteHookForTest(() -> {
            insideFileWrite.countDown();
            try {
                assertTrue(releaseFileWrite.await(5, TimeUnit.SECONDS));
            } catch (InterruptedException ex) {
                Thread.currentThread().interrupt();
            }
        });

        assertEquals(ResourceOperationResult.SUCCESS, resMgr.consume(uuid, ResourceType.HP, 25.0)); // 75 HP
        CompletableFuture<Void> logoutFuture = resMgr.unloadAndSaveAsync(uuid);
        assertTrue(insideFileWrite.await(3, TimeUnit.SECONDS),
                "Logout failure must reach recoveryLog.recordFailure outside map lock");

        // While worker is blocked before disk I/O, another thread can access/remove/re-insert same UUID cleanly
        PendingRetryRecord midFlight = resMgr.getPendingRetry(uuid).orElse(null);
        assertEquals(75.0, midFlight.stored().currentHp(), 1e-6);

        releaseFileWrite.countDown();
        logoutFuture.join();

        assertFalse(resMgr.hasPendingRetry(uuid), "Pending record should evict once durable file write finishes");
        assertTrue(Files.exists(recoveryPath));
        assertEquals(1, Files.readAllLines(recoveryPath).size());
    }

    @Test
    void c1OnlinePlayerExhaustedVersionDoesNotLoopDeadLetterInfinitely() throws Exception {
        File dbFile = tempDir.resolve("c1_no_online_loop.db").toFile();
        Path recoveryPath = tempDir.resolve("c1_no_online_loop.log");
        DatabaseManager dm = track(new DatabaseManager(dbFile, TEST_LOGGER));
        dm.initialize();

        MutableClock clock = new MutableClock(1_000L);
        RetryPolicy policy = new RetryPolicy(1_000L, 10_000L, 3);
        AtomicInteger recordCalls = new AtomicInteger(0);
        ResourceRecoveryLog recoveryLog = new ResourceRecoveryLog(recoveryPath, TEST_LOGGER);
        recoveryLog.setBeforeWriteHookForTest(recordCalls::incrementAndGet);

        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        ResourceManager resMgr = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT, dm, resRepo, TEST_LOGGER, clock, policy, recoveryLog);

        UUID uuid = UUID.randomUUID();
        CharacterData data = CharacterData.createNew(uuid, "OnlineLoopCheck", Race.HUMAN, 1, 1000L);
        TestDatabaseAccess.executeSync(dm, conn -> charRepo.insert(conn, data));
        resMgr.loadOrInitializeAsync(uuid, newStatManager().recalculate(data), true).join();
        installUpdateFailureTrigger(dm, "fail_online_loop");

        // Online player consumes HP (version V1), fails 3 times while staying online
        assertEquals(ResourceOperationResult.SUCCESS, resMgr.consume(uuid, ResourceType.HP, 20.0)); // 80 HP
        resMgr.flushDirtyAsync().join(); // attempt 1
        clock.advanceMillis(1_000L);
        resMgr.flushDirtyAsync().join(); // attempt 2
        clock.advanceMillis(2_000L);
        resMgr.flushDirtyAsync().join(); // attempt 3 -> dead-lettered once!

        assertEquals(1, recordCalls.get());
        assertEquals(1, Files.readAllLines(recoveryPath).size());
        assertFalse(resMgr.hasPendingRetry(uuid));
        long v1 = resMgr.getLastDeadLetteredVersion(uuid);
        assertTrue(v1 > 0L);

        // Subsequent periodic flushes (even advancing clock far past maxDelayMillis) must NOT reset/loop V1
        for (int i = 0; i < 6; i++) {
            clock.advanceMillis(60_000L);
            assertEquals(0, resMgr.flushDirtyAsync().join());
        }
        assertEquals(1, recordCalls.get(), "Exact same version must NEVER be re-retried or dead-lettered twice");
        assertEquals(1, Files.readAllLines(recoveryPath).size());

        // New mutation creates V2 > V1 -> starts a fresh retry cycle and dead-letters V2 once
        assertEquals(ResourceOperationResult.SUCCESS, resMgr.consume(uuid, ResourceType.HP, 15.0)); // 65 HP
        resMgr.flushDirtyAsync().join(); // attempt 1 for V2
        clock.advanceMillis(1_000L);
        resMgr.flushDirtyAsync().join(); // attempt 2 for V2
        clock.advanceMillis(2_000L);
        resMgr.flushDirtyAsync().join(); // attempt 3 for V2 -> dead-lettered!

        assertEquals(2, recordCalls.get());
        assertEquals(2, Files.readAllLines(recoveryPath).size());
        assertTrue(resMgr.getLastDeadLetteredVersion(uuid) > v1);
    }

    @Test
    void c1RecoveryLogResetsCapWarningAfterFileCleared() throws Exception {
        Path recoveryPath = tempDir.resolve("c1_reset_cap_warn.log");
        StoredResources stored = new StoredResources(UUID.randomUUID(), 50.0, 20.0, 40.0, 15.0, 1000L);

        ResourceRecoveryLog measure = new ResourceRecoveryLog(recoveryPath, 10_000L, TEST_LOGGER);
        assertTrue(measure.recordFailure("TEST", stored, 1L, 1, 1L, "Record 1"));
        long oneRecordSize = Files.size(recoveryPath);

        // Large enough for 1 record (even with slightly longer reason), strictly smaller than 2 records.
        long singleRecordCap = oneRecordSize + 40L;
        ResourceRecoveryLog capped = new ResourceRecoveryLog(recoveryPath, singleRecordCap, TEST_LOGGER);
        assertFalse(capped.recordFailure("TEST", stored, 2L, 2, 1L, "Record 2 blocked"));
        assertTrue(capped.isSizeCapWarned());

        // Simulate admin archiving/cleaning the recovery file
        Files.writeString(recoveryPath, "");
        assertTrue(capped.recordFailure("TEST", stored, 3L, 3, 1L, "Record 3 after cleanup"));
        assertFalse(capped.isSizeCapWarned(), "Cap warning must reset once file drops below capacity");

        assertFalse(capped.recordFailure("TEST", stored, 4L, 4, 1L, "Record 4 hits cap again"));
        assertTrue(capped.isSizeCapWarned());
    }

    @Test
    void c1PlayerReconnectReceivesLatestPendingSnapshotWhenRecoveryLogFails() throws Exception {
        File dbFile = tempDir.resolve("c1_reconnect_pending.db").toFile();
        Path dirAsRecoveryFile = Files.createDirectory(tempDir.resolve("bad_recovery_dir"));
        DatabaseManager dm = track(new DatabaseManager(dbFile, TEST_LOGGER));
        dm.initialize();

        MutableClock clock = new MutableClock(10_000L);
        RetryPolicy policy = new RetryPolicy(1_000L, 60_000L, 2);
        ResourceRecoveryLog failingLog = new ResourceRecoveryLog(dirAsRecoveryFile, TEST_LOGGER);
        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        ResourceManager resMgr = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT, dm, resRepo, TEST_LOGGER, clock, policy, failingLog);

        UUID uuid = UUID.randomUUID();
        CharacterData data = CharacterData.createNew(uuid, "ReconnectLatest", Race.HUMAN, 1, 1000L);
        TestDatabaseAccess.executeSync(dm, conn -> charRepo.insert(conn, data));
        var stats = newStatManager().recalculate(data);
        resMgr.loadOrInitializeAsync(uuid, stats, true).join();
        installUpdateFailureTrigger(dm, "fail_reconnect_latest");

        // SQLite still holds initial 100.0 HP; player consumes 45.0 -> 55.0 HP and logs out
        assertEquals(ResourceOperationResult.SUCCESS, resMgr.consume(uuid, ResourceType.HP, 45.0));
        resMgr.unloadAndSaveAsync(uuid).join();
        clock.advanceMillis(1_000L);
        resMgr.flushDirtyAsync().join();

        assertTrue(resMgr.hasPendingRetry(uuid));
        assertTrue(resMgr.isPendingRetryExhausted(uuid));
        assertEquals(100.0, TestDatabaseAccess.executeSync(dm, conn -> resRepo.findByUuid(conn, uuid)).orElseThrow().currentHp(), 1e-6);

        // Player reconnects before restart: MUST get 55.0 HP from pending snapshot, NEVER stale 100.0 from SQLite!
        CharacterResources reconnected = resMgr.loadOrInitializeAsync(uuid, stats, true).join();
        assertEquals(55.0, reconnected.getCurrent(ResourceType.HP), 1e-6);
        assertTrue(resMgr.isDirty(uuid));
    }

    @Test
    void c1NewerSnapshotNotEvictedByOlderDeadLetterExport() throws Exception {
        File dbFile = tempDir.resolve("c1_newer_not_evicted.db").toFile();
        Path recoveryPath = tempDir.resolve("c1_newer_not_evicted.log");
        DatabaseManager dm = track(new DatabaseManager(dbFile, TEST_LOGGER));
        dm.initialize();

        MutableClock clock = new MutableClock(20_000L);
        RetryPolicy policy = new RetryPolicy(1_000L, 60_000L, 1); // Exhaust immediately so hook triggers on unload
        ResourceRecoveryLog recoveryLog = new ResourceRecoveryLog(recoveryPath, TEST_LOGGER);
        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        ResourceManager resMgr = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT, dm, resRepo, TEST_LOGGER, clock, policy, recoveryLog);

        UUID uuid = UUID.randomUUID();
        CharacterData data = CharacterData.createNew(uuid, "VersionRace", Race.HUMAN, 1, 1000L);
        TestDatabaseAccess.executeSync(dm, conn -> charRepo.insert(conn, data));
        var stats = newStatManager().recalculate(data);
        resMgr.loadOrInitializeAsync(uuid, stats, true).join();
        installUpdateFailureTrigger(dm, "fail_version_race");

        CountDownLatch v1ExportPaused = new CountDownLatch(1);
        CountDownLatch allowV1ExportFinish = new CountDownLatch(1);
        recoveryLog.setBeforeWriteHookForTest(() -> {
            v1ExportPaused.countDown();
            try {
                assertTrue(allowV1ExportFinish.await(5, TimeUnit.SECONDS));
            } catch (InterruptedException ex) {
                Thread.currentThread().interrupt();
            }
        });

        // Trigger periodic flush failure #1 at HP=70.0 (V1); worker pauses before writing recovery file
        assertEquals(ResourceOperationResult.SUCCESS, resMgr.consume(uuid, ResourceType.HP, 30.0));
        CompletableFuture<Integer> flush1 = resMgr.flushDirtyAsync();
        assertTrue(v1ExportPaused.await(3, TimeUnit.SECONDS));

        // While V1 is exporting on worker thread, online player takes more damage to HP=40.0 (V2 > V1) and logs out
        assertEquals(ResourceOperationResult.SUCCESS, resMgr.consume(uuid, ResourceType.HP, 30.0)); // 40 HP (V2)
        CountDownLatch v2ExportPaused = new CountDownLatch(1);
        CountDownLatch allowV2ExportFinish = new CountDownLatch(1);
        recoveryLog.setBeforeWriteHookForTest(() -> {
            v2ExportPaused.countDown();
            try {
                assertTrue(allowV2ExportFinish.await(5, TimeUnit.SECONDS));
            } catch (InterruptedException ex) {
                Thread.currentThread().interrupt();
            }
        });

        CompletableFuture<Void> unload2 = resMgr.unloadAndSaveAsync(uuid);
        PendingRetryRecord v2Placeholder = resMgr.getPendingRetry(uuid).orElseThrow();
        assertEquals(40.0, v2Placeholder.stored().currentHp(), 1e-6);

        // Allow V1 export to finish returning true -> MUST NOT evict V2!
        allowV1ExportFinish.countDown();
        flush1.join();
        assertTrue(v2ExportPaused.await(3, TimeUnit.SECONDS));

        assertTrue(Files.readString(recoveryPath).contains("hp=70.0"));
        assertTrue(resMgr.hasPendingRetry(uuid),
                "Completing older V1 export must NEVER evict newer V2 snapshot");
        assertEquals(40.0, resMgr.getPendingRetry(uuid).orElseThrow().stored().currentHp(), 1e-6);

        allowV2ExportFinish.countDown();
        unload2.join();
        assertTrue(Files.readString(recoveryPath).contains("hp=40.0"),
                "Newer V2 snapshot (40.0 HP) must also export cleanly");
        assertEquals(2, Files.readAllLines(recoveryPath).size());
    }

    // ==================== FINAL HARDENING: D1-F1 (3) ====================

    @Test
    void d1InitializeRuntimeExceptionReleasesOwnership() throws Exception {
        File dbFile = tempDir.resolve("d1f1_rte_cleanup.db").toFile();
        DatabaseMigration explodingMigration = new DatabaseMigration() {
            @Override
            public int getVersion() {
                return 2;
            }

            @Override
            public String getDescription() {
                return "RuntimeException migration";
            }

            @Override
            public void migrate(Connection connection) {
                throw new IllegalStateException("Unexpected migration runtime failure");
            }
        };

        DatabaseManager dm1 = track(new DatabaseManager(
                dbFile,
                List.of(new V1InitialSchemaMigration(), explodingMigration),
                TEST_LOGGER
        ));

        IllegalStateException thrown = assertThrows(IllegalStateException.class, dm1::initialize);
        assertEquals("Unexpected migration runtime failure", thrown.getMessage());
        assertFalse(dm1.isInitialized());
        assertFalse(dm1.isOwnershipHeld(), "RuntimeException during initialize() must release DB ownership");
        assertFalse(Files.exists(Path.of(dbFile.getAbsolutePath() + ".lock")),
                "OS lock file must be released after initialize RuntimeException");

        // Second DatabaseManager with valid migrations must initialize cleanly
        DatabaseManager dm2 = track(new DatabaseManager(dbFile, TEST_LOGGER));
        dm2.initialize();
        assertTrue(dm2.isInitialized());
        assertTrue(dm2.isOwnershipHeld());
        assertEquals(2, dm2.getAppliedSchemaVersion());
    }

    @Test
    void d1InitializeFailureDoesNotLeakConnectionOrFileLock() throws Exception {
        File dbFile = tempDir.resolve("d1f1_error_no_leak.db").toFile();
        Path lockPath = Path.of(dbFile.getAbsolutePath() + ".lock");
        AtomicBoolean closeCalled = new AtomicBoolean(false);
        DatabaseMigration fatalMigration = new DatabaseMigration() {
            @Override
            public int getVersion() {
                return 2;
            }

            @Override
            public String getDescription() {
                return "AssertionError during migration";
            }

            @Override
            public void migrate(Connection connection) {
                throw new AssertionError("Simulated fatal error in migration");
            }
        };

        DatabaseManager dm1 = track(new DatabaseManager(
                dbFile,
                List.of(new V1InitialSchemaMigration(), fatalMigration),
                TEST_LOGGER
        ));
        dm1.setConnectionCloseActionForTest(conn -> {
            closeCalled.set(true);
            conn.close();
        });

        AssertionError err = assertThrows(AssertionError.class, dm1::initialize);
        assertEquals("Simulated fatal error in migration", err.getMessage());
        assertTrue(closeCalled.get(), "Partially opened SQLite connection must be closed on failure");
        assertFalse(dm1.isOwnershipHeld());
        assertFalse(Files.exists(lockPath), "OS .lock file must be deleted/unlocked on failure");

        DatabaseManager dm2 = track(new DatabaseManager(dbFile, TEST_LOGGER));
        dm2.initialize();
        CharacterRepository repo = new CharacterRepository();
        UUID uuid = UUID.randomUUID();
        boolean inserted = TestDatabaseAccess.executeSync(dm2, 
                conn -> repo.insert(conn, CharacterData.createNew(uuid, "CleanOpen", Race.HUMAN, 1, 1000L)));
        assertTrue(inserted);
    }

    @Test
    void d1InitializeCleanupFailureRemainsFailClosed() throws Exception {
        File dbFile = tempDir.resolve("d1f1_cleanup_fail_closed.db").toFile();
        DatabaseMigration explodingMigration = new DatabaseMigration() {
            @Override
            public int getVersion() {
                return 2;
            }

            @Override
            public String getDescription() {
                return "RuntimeException with refused close";
            }

            @Override
            public void migrate(Connection connection) {
                throw new IllegalStateException("Original migration boom");
            }
        };

        DatabaseManager dm1 = track(new DatabaseManager(
                dbFile,
                List.of(new V1InitialSchemaMigration(), explodingMigration),
                TEST_LOGGER
        ));
        // Close throws WITHOUT actually closing underlying connection -> fail-closed must keep ownership!
        dm1.setConnectionCloseActionForTest(conn -> {
            throw new SQLException("Simulated close refusal during init cleanup");
        });

        IllegalStateException thrown = assertThrows(IllegalStateException.class, dm1::initialize);
        assertEquals("Original migration boom", thrown.getMessage());
        assertEquals(1, thrown.getSuppressed().length,
                "Cleanup SQLException must be attached as suppressed without masking original exception");
        assertTrue(thrown.getSuppressed()[0].getMessage().contains("Simulated close refusal"));
        assertFalse(dm1.isInitialized());
        assertTrue(dm1.isOwnershipHeld(),
                "Fail-closed: ownership must NOT be released while connection remains unclosed");

        DatabaseManager dm2 = track(new DatabaseManager(dbFile, TEST_LOGGER));
        SQLException secondEx = assertThrows(SQLException.class, dm2::initialize);
        assertTrue(secondEx.getMessage().contains("already owned") || secondEx.getMessage().contains("already locked"));
    }

    // ==================== FINAL HARDENING: D1-F2 (3) ====================

    @Test
    void d1DoubleInterruptedShutdownWhenIdleStillClosesConnection() throws Exception {
        File dbFile = tempDir.resolve("d1f2_double_interrupt_idle.db").toFile();
        DatabaseManager dm = track(new DatabaseManager(dbFile, TEST_LOGGER));
        dm.initialize();

        // Interrupt shutdown thread BEFORE shutdownWithFlush AND interrupt AGAIN during preCloseFlush while idle
        Thread shutdownThread = Thread.currentThread();
        shutdownThread.interrupt();
        ShutdownResult res = dm.shutdownWithFlush(() -> {
            // Drain/flush ran; interrupt thread a second time before close phase!
            shutdownThread.interrupt();
            return true;
        });

        assertTrue(res.interrupted(), "Result must record that shutdown thread was interrupted");
        assertTrue(res.connectionClosedCleanly(),
                "Idle worker must close SQLite connection cleanly via uninterruptible tryLock even under double interrupt");
        assertTrue(dm.isConnectionClosed());
        assertFalse(dm.isOwnershipHeld());
        assertTrue(Thread.interrupted(), "Interrupt status must remain preserved after shutdownWithFlush returns");

        // Another DatabaseManager can immediately open the same DB cleanly
        DatabaseManager dm2 = track(new DatabaseManager(dbFile, TEST_LOGGER));
        dm2.initialize();
        assertTrue(dm2.isInitialized());
    }

    @Test
    void d1InterruptedShutdownWithActiveWorkerUsesDeferredClose() throws Exception {
        File dbFile = tempDir.resolve("d1f2_interrupt_active_worker.db").toFile();
        DatabaseManager dm = track(new DatabaseManager(dbFile, TEST_LOGGER));
        dm.initialize();

        CountDownLatch workerStarted = new CountDownLatch(1);
        CountDownLatch releaseWorker = new CountDownLatch(1);
        CountDownLatch deferredClosed = new CountDownLatch(1);
        dm.setAfterDeferredCloseHookForTest(deferredClosed::countDown);

        CompletableFuture<Void> task = dm.runAsync(conn -> {
            workerStarted.countDown();
            while (releaseWorker.getCount() > 0) {
                try {
                    if (releaseWorker.await(5, TimeUnit.SECONDS)) {
                        break;
                    }
                } catch (InterruptedException ignored) {
                }
            }
        });
        assertTrue(workerStarted.await(3, TimeUnit.SECONDS));

        CountDownLatch shutdownFinished = new CountDownLatch(1);
        AtomicReference<ShutdownResult> resHolder = new AtomicReference<>();
        AtomicBoolean interruptPreserved = new AtomicBoolean(false);
        Thread caller = new Thread(() -> {
            // Interrupt BEFORE and let awaitTermination also catch interrupt while worker holds lock
            Thread.currentThread().interrupt();
            ShutdownResult res = dm.shutdownWithFlush(() -> true, 200L, 40L, 40L);
            resHolder.set(res);
            interruptPreserved.set(Thread.interrupted());
            shutdownFinished.countDown();
        }, "d1f2-interrupted-caller");
        caller.start();

        try {
            assertTrue(shutdownFinished.await(3, TimeUnit.SECONDS));
            ShutdownResult res = resHolder.get();
            assertTrue(res.interrupted());
            assertFalse(res.connectionClosedCleanly());
            assertTrue(interruptPreserved.get());
            assertTrue(dm.isCloseRequested());
            assertTrue(dm.isOwnershipHeld());
            assertFalse(dm.isConnectionClosed());
        } finally {
            releaseWorker.countDown();
        }

        task.join();
        assertTrue(deferredClosed.await(3, TimeUnit.SECONDS),
                "Exiting worker must execute deferred close after interrupted shutdown");
        assertTrue(dm.isConnectionClosed());
        assertFalse(dm.isOwnershipHeld());
    }

    @Test
    void d1InterruptedShutdownNeverReleasesOwnershipEarly() throws Exception {
        File dbFile = tempDir.resolve("d1f2_interrupt_ownership_order.db").toFile();
        DatabaseManager dm1 = track(new DatabaseManager(dbFile, TEST_LOGGER));
        dm1.initialize();

        CountDownLatch workerStarted = new CountDownLatch(1);
        CountDownLatch releaseWorker = new CountDownLatch(1);
        CountDownLatch deferredClosed = new CountDownLatch(1);
        dm1.setAfterDeferredCloseHookForTest(deferredClosed::countDown);

        CompletableFuture<Void> task = dm1.runAsync(conn -> {
            workerStarted.countDown();
            while (releaseWorker.getCount() > 0) {
                try {
                    if (releaseWorker.await(5, TimeUnit.SECONDS)) {
                        break;
                    }
                } catch (InterruptedException ignored) {
                }
            }
        });
        assertTrue(workerStarted.await(3, TimeUnit.SECONDS));

        try {
            Thread.currentThread().interrupt();
            ShutdownResult res = dm1.shutdownWithFlush(() -> true, 40L, 40L, 40L);
            assertTrue(res.interrupted());
            assertFalse(res.connectionClosedCleanly());
            assertTrue(Thread.interrupted(), "Interrupt status preserved on calling thread");

            // BEFORE worker finishes: second DatabaseManager MUST be rejected!
            DatabaseManager dmDuring = track(new DatabaseManager(dbFile, TEST_LOGGER));
            assertThrows(SQLException.class, dmDuring::initialize);
            assertTrue(dm1.isOwnershipHeld());
        } finally {
            releaseWorker.countDown();
        }

        task.join();
        assertTrue(deferredClosed.await(3, TimeUnit.SECONDS));
        assertFalse(dm1.isOwnershipHeld());

        // AFTER deferred close finishes: second DatabaseManager succeeds!
        DatabaseManager dmAfter = track(new DatabaseManager(dbFile, TEST_LOGGER));
        dmAfter.initialize();
        assertTrue(dmAfter.isOwnershipHeld());
    }

    // ==================== FINAL HARDENING: C1-F1 (4) ====================

    @Test
    void c1RollbackFailurePoisonsRecoveryLog() throws Exception {
        Path recoveryPath = tempDir.resolve("c1f1_poison.log");
        ResourceRecoveryLog log = new ResourceRecoveryLog(recoveryPath, TEST_LOGGER);
        StoredResources s1 = new StoredResources(UUID.randomUUID(), 85.0, 40.0, 90.0, 45.0, 1000L);
        assertTrue(log.recordFailure("INITIAL", s1, 1L, 10, 500L, "Valid prior record"));
        String originalLine = Files.readAllLines(recoveryPath).get(0);

        // Next write writes garbage bytes WITHOUT newline, throws IOException, AND truncate throws IOException!
        log.setWriteActionForTest((channel, currentSize, encoded) -> {
            channel.position(currentSize);
            channel.write(ByteBuffer.wrap("PARTIAL_UNFINISHED_RECORD".getBytes(StandardCharsets.UTF_8)));
            throw new IOException("Disk append failed mid-record");
        });
        log.setTruncateActionForTest((channel, targetSize) -> {
            throw new IOException("Disk truncate rollback also failed");
        });

        StoredResources s2 = new StoredResources(UUID.randomUUID(), 55.0, 20.0, 60.0, 25.0, 2000L);
        assertFalse(log.recordFailure("FAIL_BOTH", s2, 2L, 10, 1500L, "Double failure"));
        assertTrue(log.isPoisoned(), "Rollback failure after partial write must poison the recovery log");
        String reason = log.getPoisonReason();
        assertTrue(reason.contains("Disk append failed mid-record"), "Poison reason must include original append error");
        assertTrue(reason.contains("Disk truncate rollback also failed"), "Poison reason must include rollback error");

        // Prior valid record at line 0 must NOT be deleted or truncated
        List<String> lines = Files.readAllLines(recoveryPath);
        assertEquals(originalLine, lines.get(0));
        assertTrue(ResourceRecoveryLog.verifyRecordLine(lines.get(0)));
        assertFalse(ResourceRecoveryLog.verifyRecordLine(lines.get(1)));
    }

    @Test
    void c1PoisonedRecoveryLogRejectsSubsequentAppend() throws Exception {
        Path recoveryPath = tempDir.resolve("c1f1_poison_rejects.log");
        ResourceRecoveryLog log = new ResourceRecoveryLog(recoveryPath, TEST_LOGGER);
        StoredResources s1 = new StoredResources(UUID.randomUUID(), 80.0, 40.0, 80.0, 40.0, 1000L);
        assertTrue(log.recordFailure("SEED", s1, 1L, 1, 1L, "Valid record"));

        log.setWriteActionForTest((channel, currentSize, encoded) -> {
            channel.position(currentSize);
            channel.write(ByteBuffer.wrap("GARBAGE".getBytes(StandardCharsets.UTF_8)));
            throw new IOException("Append boom");
        });
        log.setTruncateActionForTest((channel, targetSize) -> {
            throw new IOException("Truncate boom");
        });
        assertFalse(log.recordFailure("POISON_TRIGGER", s1, 2L, 2, 1L, "Trigger poison"));
        assertTrue(log.isPoisoned());

        // Clear fault injectors (and even open a second instance on same canonical path!)
        log.setWriteActionForTest(null);
        log.setTruncateActionForTest(null);
        long poisonedFileSize = Files.size(recoveryPath);

        assertFalse(log.recordFailure("AFTER_CLEAR", s1, 3L, 3, 1L, "Must remain rejected while poisoned"));
        ResourceRecoveryLog secondInstance = new ResourceRecoveryLog(recoveryPath, TEST_LOGGER);
        assertTrue(secondInstance.isPoisoned());
        assertFalse(secondInstance.recordFailure("SECOND_INST", s1, 4L, 4, 1L, "Must also reject across instances"));
        assertEquals(poisonedFileSize, Files.size(recoveryPath),
                "No bytes may be appended onto a poisoned recovery log before safe repair/verification");
        assertFalse(secondInstance.verifyAndClearPoisonIfFileIntact(),
                "Verification must refuse to un-poison while file contains trailing partial corruption");
    }

    @Test
    void c1PoisonedLogNeverEvictsPendingSnapshot() throws Exception {
        File dbFile = tempDir.resolve("c1f1_poison_no_evict.db").toFile();
        Path recoveryPath = tempDir.resolve("c1f1_poison_no_evict.log");
        DatabaseManager dm = track(new DatabaseManager(dbFile, TEST_LOGGER));
        dm.initialize();

        ResourceRecoveryLog recoveryLog = new ResourceRecoveryLog(recoveryPath, TEST_LOGGER);
        recoveryLog.setWriteActionForTest((channel, currentSize, encoded) -> {
            channel.position(currentSize);
            channel.write(ByteBuffer.wrap("PARTIAL".getBytes(StandardCharsets.UTF_8)));
            throw new IOException("Append fail");
        });
        recoveryLog.setTruncateActionForTest((channel, targetSize) -> {
            throw new IOException("Rollback fail");
        });

        MutableClock clock = new MutableClock(10_000L);
        RetryPolicy policy = new RetryPolicy(1_000L, 60_000L, 2);
        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        ResourceManager resMgr = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT, dm, resRepo, TEST_LOGGER, clock, policy, recoveryLog);

        UUID uuid = UUID.randomUUID();
        CharacterData data = CharacterData.createNew(uuid, "PoisonRetain", Race.HUMAN, 1, 1000L);
        TestDatabaseAccess.executeSync(dm, conn -> charRepo.insert(conn, data));
        var stats = newStatManager().recalculate(data);
        resMgr.loadOrInitializeAsync(uuid, stats, true).join();
        installUpdateFailureTrigger(dm, "fail_poison_retain");

        assertEquals(ResourceOperationResult.SUCCESS, resMgr.consume(uuid, ResourceType.HP, 62.0)); // 38 HP
        resMgr.unloadAndSaveAsync(uuid).join();
        clock.advanceMillis(1_000L);
        resMgr.flushDirtyAsync().join(); // Triggers dead-letter attempt -> poisons log -> returns false

        assertTrue(recoveryLog.isPoisoned());
        assertTrue(resMgr.hasPendingRetry(uuid), "Poisoned recovery log must NEVER evict snapshot from pendingRetrySaves");
        assertTrue(resMgr.isPendingRetryExhausted(uuid));
        assertEquals(0L, resMgr.getLastDeadLetteredVersion(uuid));
        assertEquals(38.0, resMgr.getPendingRetry(uuid).orElseThrow().stored().currentHp(), 1e-6);

        // Reconnect must receive the pending 38.0 HP snapshot rather than stale 100.0 HP from SQLite
        CharacterResources reconnected = resMgr.loadOrInitializeAsync(uuid, stats, true).join();
        assertEquals(38.0, reconnected.getCurrent(ResourceType.HP), 1e-6);
    }

    @Test
    void c1RecoveryLogRemainsUsableAfterSuccessfulRollback() throws Exception {
        Path recoveryPath = tempDir.resolve("c1f1_clean_rollback.log");
        ResourceRecoveryLog log = new ResourceRecoveryLog(recoveryPath, TEST_LOGGER);

        StoredResources s1 = new StoredResources(UUID.randomUUID(), 90.0, 40.0, 80.0, 45.0, 1000L);
        assertTrue(log.recordFailure("SEED", s1, 1L, 1, 1L, "Valid #1"));
        long sizeAfterFirst = Files.size(recoveryPath);

        // Fail mid-write with real truncate rollback succeeding cleanly
        log.setWriteActionForTest((channel, currentSize, encoded) -> {
            channel.position(currentSize);
            channel.write(ByteBuffer.wrap("HALF_WRITTEN_LINE".getBytes(StandardCharsets.UTF_8)));
            throw new IOException("Transient mid-write I/O error");
        });

        StoredResources s2 = new StoredResources(UUID.randomUUID(), 50.0, 20.0, 40.0, 10.0, 2000L);
        assertFalse(log.recordFailure("TRANSIENT_FAIL", s2, 2L, 2, 1L, "Should roll back"));
        assertFalse(log.isPoisoned(), "Successful truncate rollback must NOT poison recovery log");
        assertEquals(sizeAfterFirst, Files.size(recoveryPath),
                "File size must revert cleanly to exact pre-append byte offset");

        // Restore real writer -> next record #3 appends cleanly without corrupting #1 or #3
        log.setWriteActionForTest(null);
        StoredResources s3 = new StoredResources(UUID.randomUUID(), 25.0, 10.0, 30.0, 5.0, 3000L);
        assertTrue(log.recordFailure("RECOVERED", s3, 3L, 3, 1L, "Valid #3"));

        List<String> lines = Files.readAllLines(recoveryPath);
        assertEquals(2, lines.size());
        assertTrue(ResourceRecoveryLog.verifyRecordLine(lines.get(0)));
        assertTrue(ResourceRecoveryLog.verifyRecordLine(lines.get(1)));
        assertTrue(lines.get(1).contains("uuid=" + s3.uuid()));
    }

    // ==================== FINAL HARDENING: C1-F2 (4) ====================

    @Test
    void c1TwoInstancesSameCanonicalPathSerializeWrites() throws Exception {
        Path p1 = tempDir.resolve("shared.log");
        Path subDir = Files.createDirectory(tempDir.resolve("sub"));
        Path p2 = subDir.resolve("..").resolve("shared.log");

        ResourceRecoveryLog log1 = new ResourceRecoveryLog(p1, TEST_LOGGER);
        ResourceRecoveryLog log2 = new ResourceRecoveryLog(p2, TEST_LOGGER);
        assertEquals(log1.getCanonicalPathKey(), log2.getCanonicalPathKey());
        assertSame(log1.getPathLockForTest(), log2.getPathLockForTest(),
                "Distinct instances targeting the same canonical path must share the exact same JVM ReentrantLock");

        CountDownLatch log1InsideWrite = new CountDownLatch(1);
        CountDownLatch allowLog1Finish = new CountDownLatch(1);
        AtomicBoolean log2EnteredWriteEarly = new AtomicBoolean(false);

        log1.setWriteActionForTest((channel, currentSize, encoded) -> {
            log1InsideWrite.countDown();
            try {
                assertTrue(allowLog1Finish.await(5, TimeUnit.SECONDS));
            } catch (InterruptedException ex) {
                Thread.currentThread().interrupt();
            }
            ResourceRecoveryLog.defaultWriteAndForce(channel, currentSize, encoded);
        });
        log2.setWriteActionForTest((channel, currentSize, encoded) -> {
            if (log1InsideWrite.getCount() == 0 && allowLog1Finish.getCount() > 0) {
                log2EnteredWriteEarly.set(true);
            }
            ResourceRecoveryLog.defaultWriteAndForce(channel, currentSize, encoded);
        });

        AtomicBoolean r1 = new AtomicBoolean(false);
        AtomicBoolean r2 = new AtomicBoolean(false);
        UUID u1 = UUID.randomUUID();
        UUID u2 = UUID.randomUUID();
        Thread t1 = new Thread(() -> r1.set(log1.recordFailure("INST1",
                new StoredResources(u1, 10.0, 10.0, 10.0, 10.0, 1L), 1L, 1, 1L, "From log1")), "rec-inst1");
        Thread t2 = new Thread(() -> r2.set(log2.recordFailure("INST2",
                new StoredResources(u2, 20.0, 20.0, 20.0, 20.0, 2L), 2L, 1, 1L, "From log2")), "rec-inst2");

        t1.start();
        assertTrue(log1InsideWrite.await(3, TimeUnit.SECONDS));

        t2.start();
        long deadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(3);
        while (!log1.getPathLockForTest().hasQueuedThread(t2) && System.nanoTime() < deadline) {
            Thread.onSpinWait();
        }
        assertTrue(log1.getPathLockForTest().hasQueuedThread(t2),
                "Second instance thread MUST queue behind first instance on shared pathLock");
        assertFalse(log2EnteredWriteEarly.get());

        allowLog1Finish.countDown();
        t1.join(5_000L);
        t2.join(5_000L);

        assertTrue(r1.get());
        assertTrue(r2.get());
        List<String> lines = Files.readAllLines(p1);
        assertEquals(2, lines.size());
        assertTrue(ResourceRecoveryLog.verifyRecordLine(lines.get(0)));
        assertTrue(ResourceRecoveryLog.verifyRecordLine(lines.get(1)));
    }

    @Test
    void c1TwoInstancesConcurrentAppendMaintainsValidRecords() throws Exception {
        Path p1 = tempDir.resolve("multi_inst_shared.log");
        Path p2 = tempDir.resolve("nested").resolve("..").resolve("multi_inst_shared.log");
        ResourceRecoveryLog log1 = new ResourceRecoveryLog(p1, TEST_LOGGER);
        ResourceRecoveryLog log2 = new ResourceRecoveryLog(p2, TEST_LOGGER);

        int threadCount = 8;
        int appendsPerThread = 10;
        ExecutorService pool = Executors.newFixedThreadPool(threadCount);
        CountDownLatch ready = new CountDownLatch(threadCount);
        CountDownLatch start = new CountDownLatch(1);
        Set<UUID> expectedUuids = ConcurrentHashMap.newKeySet();
        List<CompletableFuture<Void>> futures = new ArrayList<>();

        for (int t = 0; t < threadCount; t++) {
            final ResourceRecoveryLog target = (t % 2 == 0) ? log1 : log2;
            futures.add(CompletableFuture.runAsync(() -> {
                ready.countDown();
                try {
                    assertTrue(start.await(5, TimeUnit.SECONDS));
                } catch (InterruptedException ex) {
                    Thread.currentThread().interrupt();
                }
                for (int i = 0; i < appendsPerThread; i++) {
                    UUID uuid = UUID.randomUUID();
                    expectedUuids.add(uuid);
                    assertTrue(target.recordFailure("MULTI",
                            new StoredResources(uuid, 75.0, 25.0, 50.0, 12.5, 1000L + i),
                            i + 1L, 1, 500L, "Concurrent two-instance append"));
                }
            }, pool));
        }

        assertTrue(ready.await(5, TimeUnit.SECONDS));
        start.countDown();
        CompletableFuture.allOf(futures.toArray(CompletableFuture[]::new)).join();
        pool.shutdown();
        assertTrue(pool.awaitTermination(5, TimeUnit.SECONDS));

        List<String> lines = Files.readAllLines(p1);
        assertEquals(threadCount * appendsPerThread, lines.size());
        Set<UUID> observedUuids = new HashSet<>();
        for (String line : lines) {
            assertTrue(ResourceRecoveryLog.verifyRecordLine(line), "Invalid/corrupted line: " + line);
            for (UUID u : expectedUuids) {
                if (line.contains("uuid=" + u + " ")) {
                    observedUuids.add(u);
                    break;
                }
            }
        }
        assertEquals(expectedUuids, observedUuids, "Every concurrent record from both instances must exist intact");
    }

    @Test
    void c1TwoInstancesNeverRollbackEachOthersRecords() throws Exception {
        Path recoveryPath = tempDir.resolve("c1f2_no_cross_rollback.log");
        ResourceRecoveryLog log1 = new ResourceRecoveryLog(recoveryPath, TEST_LOGGER);
        ResourceRecoveryLog log2 = new ResourceRecoveryLog(recoveryPath, TEST_LOGGER);

        // Seed record from log2 first
        UUID uSeed = UUID.randomUUID();
        assertTrue(log2.recordFailure("SEED",
                new StoredResources(uSeed, 95.0, 45.0, 90.0, 40.0, 1000L), 1L, 1, 1L, "Seed record"));

        CountDownLatch log1MidWrite = new CountDownLatch(1);
        CountDownLatch releaseLog1ToFail = new CountDownLatch(1);
        log1.setWriteActionForTest((channel, currentSize, encoded) -> {
            channel.position(currentSize);
            channel.write(ByteBuffer.wrap("PARTIAL_FROM_LOG1".getBytes(StandardCharsets.UTF_8)));
            log1MidWrite.countDown();
            try {
                assertTrue(releaseLog1ToFail.await(5, TimeUnit.SECONDS));
            } catch (InterruptedException ex) {
                Thread.currentThread().interrupt();
            }
            throw new IOException("Log1 forced mid-write failure");
        });

        UUID uFail = UUID.randomUUID();
        UUID uSurvive = UUID.randomUUID();
        AtomicBoolean r1 = new AtomicBoolean(true);
        AtomicBoolean r2 = new AtomicBoolean(false);
        Thread t1 = new Thread(() -> r1.set(log1.recordFailure("LOG1_FAIL",
                new StoredResources(uFail, 10.0, 10.0, 10.0, 10.0, 2000L), 2L, 1, 1L, "Should roll back")), "t-log1-fail");
        Thread t2 = new Thread(() -> r2.set(log2.recordFailure("LOG2_OK",
                new StoredResources(uSurvive, 80.0, 30.0, 70.0, 35.0, 3000L), 3L, 1, 1L, "Must survive")), "t-log2-ok");

        t1.start();
        assertTrue(log1MidWrite.await(3, TimeUnit.SECONDS));

        // Start log2 while log1 has partial bytes on disk -> log2 MUST block on shared lock until log1 finishes rollback!
        t2.start();
        long deadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(3);
        while (!log1.getPathLockForTest().hasQueuedThread(t2) && System.nanoTime() < deadline) {
            Thread.onSpinWait();
        }
        assertTrue(log1.getPathLockForTest().hasQueuedThread(t2));

        releaseLog1ToFail.countDown();
        t1.join(5_000L);
        t2.join(5_000L);

        assertFalse(r1.get());
        assertTrue(r2.get());

        List<String> lines = Files.readAllLines(recoveryPath);
        assertEquals(2, lines.size(), "Only seeded record and log2 record should exist; log1 rolled back cleanly");
        assertTrue(ResourceRecoveryLog.verifyRecordLine(lines.get(0)));
        assertTrue(ResourceRecoveryLog.verifyRecordLine(lines.get(1)));
        assertTrue(lines.get(0).contains("uuid=" + uSeed));
        assertTrue(lines.get(1).contains("uuid=" + uSurvive));
    }

    @Test
    void c1DifferentPathsDoNotShareUnnecessaryLock() throws Exception {
        Path pathA = tempDir.resolve("path_a.log");
        Path pathB = tempDir.resolve("path_b.log");
        ResourceRecoveryLog logA = new ResourceRecoveryLog(pathA, TEST_LOGGER);
        ResourceRecoveryLog logB = new ResourceRecoveryLog(pathB, TEST_LOGGER);

        assertNotSame(logA.getPathLockForTest(), logB.getPathLockForTest(),
                "Distinct recovery file paths must use independent locks");

        CountDownLatch insideA = new CountDownLatch(1);
        CountDownLatch releaseA = new CountDownLatch(1);
        logA.setWriteActionForTest((channel, currentSize, encoded) -> {
            insideA.countDown();
            try {
                assertTrue(releaseA.await(5, TimeUnit.SECONDS));
            } catch (InterruptedException ex) {
                Thread.currentThread().interrupt();
            }
            ResourceRecoveryLog.defaultWriteAndForce(channel, currentSize, encoded);
        });

        AtomicBoolean resA = new AtomicBoolean(false);
        Thread threadA = new Thread(() -> resA.set(logA.recordFailure("A",
                new StoredResources(UUID.randomUUID(), 50.0, 20.0, 50.0, 20.0, 1L), 1L, 1, 1L, "Lock A")), "thread-a");
        threadA.start();
        assertTrue(insideA.await(3, TimeUnit.SECONDS));

        try {
            // While logA holds pathA's lock, logB must succeed immediately without blocking
            assertTrue(logB.recordFailure("B",
                    new StoredResources(UUID.randomUUID(), 60.0, 30.0, 60.0, 30.0, 2L), 1L, 1, 1L, "Independent B"));
        } finally {
            releaseA.countDown();
        }
        threadA.join(5_000L);
        assertTrue(resA.get());
        assertEquals(1, Files.readAllLines(pathA).size());
        assertEquals(1, Files.readAllLines(pathB).size());
    }

    // ==================== FINAL HARDENING: CONCURRENT REGRESSION + NULL LOG (2) ====================

    @Test
    void c1ConcurrentAppendMultipleThreadsMaintainsExactCapAndValidCrc() throws Exception {
        Path measurePath = tempDir.resolve("measure_single.log");
        ResourceRecoveryLog measureLog = new ResourceRecoveryLog(measurePath, 100_000L, TEST_LOGGER);
        assertTrue(measureLog.recordFailure("CONC_CAP",
                new StoredResources(UUID.randomUUID(), 88.0, 44.0, 77.0, 33.0, 1000L),
                1L, 10, 500L, "Concurrent cap test reason"));
        long oneLineBytes = Files.size(measurePath);

        long capBytes = oneLineBytes * 40L + 15L; // Strictly fits ~40 records, never 41
        Path sharedPath = tempDir.resolve("c1_concurrent_cap.log");
        ResourceRecoveryLog log = new ResourceRecoveryLog(sharedPath, capBytes, TEST_LOGGER);

        int threads = 12;
        int appendsPerThread = 10; // 120 total attempts > 40 capacity
        ExecutorService pool = Executors.newFixedThreadPool(threads);
        CountDownLatch ready = new CountDownLatch(threads);
        CountDownLatch start = new CountDownLatch(1);
        AtomicInteger acceptedCount = new AtomicInteger(0);
        AtomicInteger rejectedCount = new AtomicInteger(0);
        Set<UUID> acceptedUuids = ConcurrentHashMap.newKeySet();
        List<CompletableFuture<Void>> futures = new ArrayList<>();

        for (int t = 0; t < threads; t++) {
            futures.add(CompletableFuture.runAsync(() -> {
                ready.countDown();
                try {
                    assertTrue(start.await(5, TimeUnit.SECONDS));
                } catch (InterruptedException ex) {
                    Thread.currentThread().interrupt();
                }
                for (int i = 0; i < appendsPerThread; i++) {
                    UUID uuid = UUID.randomUUID();
                    boolean ok = log.recordFailure("CONC_CAP",
                            new StoredResources(uuid, 88.0, 44.0, 77.0, 33.0, 1000L),
                            1L, 10, 500L, "Concurrent cap test reason");
                    if (ok) {
                        acceptedCount.incrementAndGet();
                        acceptedUuids.add(uuid);
                    } else {
                        rejectedCount.incrementAndGet();
                    }
                }
            }, pool));
        }

        assertTrue(ready.await(5, TimeUnit.SECONDS));
        start.countDown();
        CompletableFuture.allOf(futures.toArray(CompletableFuture[]::new)).join();
        pool.shutdown();
        assertTrue(pool.awaitTermination(5, TimeUnit.SECONDS));

        assertEquals(threads * appendsPerThread, acceptedCount.get() + rejectedCount.get());
        assertTrue(acceptedCount.get() >= 38 && acceptedCount.get() <= 40,
                "Expected ~40 accepted records within cap, got: " + acceptedCount.get());
        assertTrue(rejectedCount.get() >= 80, "Excess appends past cap must cleanly reject");

        long actualSize = Files.size(sharedPath);
        assertTrue(actualSize <= capBytes,
                "File size " + actualSize + " must NEVER exceed strict cap " + capBytes);

        List<String> lines = Files.readAllLines(sharedPath);
        assertEquals(acceptedCount.get(), lines.size(), "Line count must match exact accepted append count");

        Set<UUID> observedUuids = new HashSet<>();
        for (String line : lines) {
            assertTrue(ResourceRecoveryLog.verifyRecordLine(line), "Corrupted or glued record: " + line);
            for (UUID u : acceptedUuids) {
                if (line.contains("uuid=" + u + " ")) {
                    assertTrue(observedUuids.add(u), "Duplicate UUID line found: " + u);
                    break;
                }
            }
        }
        assertEquals(acceptedUuids, observedUuids, "Every accepted snapshot must appear once with valid CRC");
    }

    @Test
    void c1NullRecoveryLogRetainsExhaustedSnapshot() throws Exception {
        File dbFile = tempDir.resolve("c1_null_recovery_retains.db").toFile();
        DatabaseManager dm = track(new DatabaseManager(dbFile, TEST_LOGGER));
        dm.initialize();

        MutableClock clock = new MutableClock(10_000L);
        RetryPolicy policy = new RetryPolicy(1_000L, 60_000L, 2);
        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        ResourceManager resMgr = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT, dm, resRepo, TEST_LOGGER, clock, policy, null);

        UUID uuid = UUID.randomUUID();
        CharacterData data = CharacterData.createNew(uuid, "NullLogHero", Race.HUMAN, 1, 1000L);
        TestDatabaseAccess.executeSync(dm, conn -> charRepo.insert(conn, data));
        var stats = newStatManager().recalculate(data);
        resMgr.loadOrInitializeAsync(uuid, stats, true).join();
        installUpdateFailureTrigger(dm, "fail_null_log");

        assertEquals(ResourceOperationResult.SUCCESS, resMgr.consume(uuid, ResourceType.HP, 37.0)); // 63 HP
        resMgr.unloadAndSaveAsync(uuid).join();
        clock.advanceMillis(1_000L);
        resMgr.flushDirtyAsync().join(); // Exhausts maxAttempts=2 with recoveryLog == null

        assertTrue(resMgr.hasPendingRetry(uuid), "Null recoveryLog must retain snapshot in pendingRetrySaves");
        assertTrue(resMgr.isPendingRetryExhausted(uuid));
        assertEquals(63.0, resMgr.getPendingRetry(uuid).orElseThrow().stored().currentHp(), 1e-6);

        CharacterResources reconnected = resMgr.loadOrInitializeAsync(uuid, stats, true).join();
        assertEquals(63.0, reconnected.getCurrent(ResourceType.HP), 1e-6);
    }

    // ==================== OS FILELOCK CONTENTION & FAIL-CLOSED (4) ====================

    @Test
    void c1SameJvmOverlappingFileLockExceptionFailsClosedWithoutCorruptingLock() throws Exception {
        File dbFile = tempDir.resolve("c1_overlap_lock.db").toFile();
        Path recoveryPath = tempDir.resolve("c1_overlap_lock.log");
        DatabaseManager dm = track(new DatabaseManager(dbFile, TEST_LOGGER));
        dm.initialize();

        // Seed 1 valid record first, then hold an external FileChannel + FileLock in the SAME JVM
        ResourceRecoveryLog seedLog = new ResourceRecoveryLog(recoveryPath, TEST_LOGGER);
        UUID uSeed = UUID.randomUUID();
        assertTrue(seedLog.recordFailure("SEED",
                new StoredResources(uSeed, 90.0, 40.0, 90.0, 40.0, 1000L), 1L, 1, 1L, "Initial valid record"));
        long sizeBeforeLock = Files.size(recoveryPath);

        MutableClock clock = new MutableClock(10_000L);
        RetryPolicy policy = new RetryPolicy(1_000L, 60_000L, 2);
        ResourceRecoveryLog targetLog = new ResourceRecoveryLog(recoveryPath, TEST_LOGGER);
        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        ResourceManager resMgr = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT, dm, resRepo, TEST_LOGGER, clock, policy, targetLog);

        UUID uPlayer = UUID.randomUUID();
        CharacterData data = CharacterData.createNew(uPlayer, "OverlapHero", Race.HUMAN, 1, 1000L);
        TestDatabaseAccess.executeSync(dm, conn -> charRepo.insert(conn, data));
        resMgr.loadOrInitializeAsync(uPlayer, newStatManager().recalculate(data), true).join();
        installUpdateFailureTrigger(dm, "fail_overlap_lock");

        assertEquals(ResourceOperationResult.SUCCESS, resMgr.consume(uPlayer, ResourceType.HP, 42.0)); // 58 HP
        resMgr.unloadAndSaveAsync(uPlayer).join();

        try (FileChannel externalChannel = FileChannel.open(
                recoveryPath, StandardOpenOption.CREATE, StandardOpenOption.WRITE);
             FileLock externalLock = externalChannel.lock()) {
            assertTrue(externalLock.isValid());

            // Exhaust retries while externalChannel holds OS FileLock -> OverlappingFileLockException in tryLock()
            clock.advanceMillis(1_000L);
            resMgr.flushDirtyAsync().join();

            assertTrue(externalLock.isValid(), "Contending FileChannel must NEVER invalidate external FileLock");
            assertFalse(targetLog.isPoisoned(), "Lock contention must NOT poison recovery log");
            assertTrue(resMgr.hasPendingRetry(uPlayer),
                    "OverlappingFileLockException must fail closed and retain snapshot in pendingRetrySaves");
            assertTrue(resMgr.isPendingRetryExhausted(uPlayer));
            assertEquals(0L, resMgr.getLastDeadLetteredVersion(uPlayer));
            assertEquals(58.0, resMgr.getPendingRetry(uPlayer).orElseThrow().stored().currentHp(), 1e-6);
        }

        // Verify external record remained intact & uncorrupted while lock was held
        List<String> linesDuringLock = Files.readAllLines(recoveryPath);
        assertEquals(1, linesDuringLock.size());
        assertTrue(ResourceRecoveryLog.verifyRecordLine(linesDuringLock.get(0)));
        assertTrue(linesDuringLock.get(0).contains("uuid=" + uSeed));
        assertEquals(sizeBeforeLock, Files.size(recoveryPath));

        // After external lock is released, recovery export succeeds cleanly on next flush cycle
        clock.advanceMillis(60_000L);
        resMgr.flushDirtyAsync().join();
        assertFalse(resMgr.hasPendingRetry(uPlayer));
        assertTrue(resMgr.getLastDeadLetteredVersion(uPlayer) > 0L);

        List<String> linesAfterRelease = Files.readAllLines(recoveryPath);
        assertEquals(2, linesAfterRelease.size());
        assertTrue(ResourceRecoveryLog.verifyRecordLine(linesAfterRelease.get(0)));
        assertTrue(ResourceRecoveryLog.verifyRecordLine(linesAfterRelease.get(1)));
        assertTrue(linesAfterRelease.get(1).contains("uuid=" + uPlayer));
        assertTrue(linesAfterRelease.get(1).contains("hp=58.0"));
    }

    @Test
    void c1CrossProcessTryLockNullPreventsAppendAndSucceedsAfterRelease() throws Exception {
        Path recoveryPath = tempDir.resolve("c1_cross_process.log");
        UUID seedUuid = UUID.randomUUID();
        UUID appendUuid = UUID.randomUUID();

        String javaBin = Path.of(System.getProperty("java.home"), "bin", "java").toString();
        String classpath = System.getProperty("java.class.path");

        Process procA = null;
        Process procB = null;
        try {
            procA = new ProcessBuilder(
                    javaBin, "-cp", classpath,
                    RecoveryLockHelperMain.class.getName(),
                    "HOLD_LOCK", recoveryPath.toAbsolutePath().toString(), seedUuid.toString()
            ).redirectError(ProcessBuilder.Redirect.DISCARD).start();

            BufferedReader outA = new BufferedReader(new InputStreamReader(procA.getInputStream(), StandardCharsets.UTF_8));
            PrintWriter inA = new PrintWriter(new OutputStreamWriter(procA.getOutputStream(), StandardCharsets.UTF_8), true);

            String lockLine = readLineWithTimeout(outA, 10, TimeUnit.SECONDS);
            assertEquals("LOCKED:true", lockLine, "Process A must acquire exclusive OS FileLock");

            long sizeWhileLocked = Files.size(recoveryPath);
            assertTrue(sizeWhileLocked > 0L);

            procB = new ProcessBuilder(
                    javaBin, "-cp", classpath,
                    RecoveryLockHelperMain.class.getName(),
                    "TRY_APPEND", recoveryPath.toAbsolutePath().toString(), appendUuid.toString()
            ).redirectError(ProcessBuilder.Redirect.DISCARD).start();

            BufferedReader outB = new BufferedReader(new InputStreamReader(procB.getInputStream(), StandardCharsets.UTF_8));
            PrintWriter inB = new PrintWriter(new OutputStreamWriter(procB.getOutputStream(), StandardCharsets.UTF_8), true);

            // Attempt #1 while Process A holds OS FileLock -> tryLock() returns null -> fails closed
            inB.println("ATTEMPT");
            String result1 = readLineWithTimeout(outB, 10, TimeUnit.SECONDS);
            assertEquals("RESULT:false:POISONED=false", result1,
                    "Process B must fail closed when Process A holds OS FileLock (tryLock() == null)");
            assertEquals(sizeWhileLocked, Files.size(recoveryPath),
                    "Process B must NOT append or truncate Process A's file while lock is held");

            // Tell Process A to release OS lock & exit cleanly
            inA.println("RELEASE");
            String releasedLine = readLineWithTimeout(outA, 10, TimeUnit.SECONDS);
            assertEquals("RELEASED", releasedLine);
            assertTrue(procA.waitFor(10, TimeUnit.SECONDS));
            assertEquals(0, procA.exitValue());

            // Attempt #2 after Process A releases -> Process B acquires lock & appends valid CRC record
            inB.println("ATTEMPT");
            String result2 = readLineWithTimeout(outB, 10, TimeUnit.SECONDS);
            assertEquals("RESULT:true:POISONED=false", result2,
                    "Process B must acquire OS FileLock and append cleanly after Process A releases");

            inB.println("EXIT");
            assertTrue(procB.waitFor(10, TimeUnit.SECONDS));
            assertEquals(0, procB.exitValue());

            List<String> lines = Files.readAllLines(recoveryPath);
            assertEquals(2, lines.size());
            assertTrue(ResourceRecoveryLog.verifyRecordLine(lines.get(0)));
            assertTrue(ResourceRecoveryLog.verifyRecordLine(lines.get(1)));
            assertTrue(lines.get(0).contains("uuid=" + seedUuid));
            assertTrue(lines.get(1).contains("uuid=" + appendUuid));
        } finally {
            if (procB != null && procB.isAlive()) {
                procB.destroyForcibly();
            }
            if (procA != null && procA.isAlive()) {
                procA.destroyForcibly();
            }
        }
    }

    @Test
    void c1TryLockIoExceptionFailsClosedWithoutPoisoningOrEvicting() throws Exception {
        File dbFile = tempDir.resolve("c1_trylock_ioex.db").toFile();
        Path recoveryPath = tempDir.resolve("c1_trylock_ioex.log");
        DatabaseManager dm = track(new DatabaseManager(dbFile, TEST_LOGGER));
        dm.initialize();

        MutableClock clock = new MutableClock(10_000L);
        RetryPolicy policy = new RetryPolicy(1_000L, 60_000L, 2);
        ResourceRecoveryLog log = new ResourceRecoveryLog(recoveryPath, TEST_LOGGER);
        log.setTryLockActionForTest(channel -> {
            throw new IOException("Simulated OS FileLock I/O failure");
        });

        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        ResourceManager resMgr = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT, dm, resRepo, TEST_LOGGER, clock, policy, log);

        UUID uuid = UUID.randomUUID();
        CharacterData data = CharacterData.createNew(uuid, "TryLockIo", Race.HUMAN, 1, 1000L);
        TestDatabaseAccess.executeSync(dm, conn -> charRepo.insert(conn, data));
        resMgr.loadOrInitializeAsync(uuid, newStatManager().recalculate(data), true).join();
        installUpdateFailureTrigger(dm, "fail_trylock_io");

        assertEquals(ResourceOperationResult.SUCCESS, resMgr.consume(uuid, ResourceType.HP, 31.0)); // 69 HP
        resMgr.unloadAndSaveAsync(uuid).join();
        clock.advanceMillis(1_000L);
        resMgr.flushDirtyAsync().join();

        assertFalse(log.isPoisoned(), "IOException during lock acquisition must NOT poison file");
        assertTrue(resMgr.hasPendingRetry(uuid));
        assertTrue(resMgr.isPendingRetryExhausted(uuid));
        assertEquals(69.0, resMgr.getPendingRetry(uuid).orElseThrow().stored().currentHp(), 1e-6);

        // Once lock I/O recovers, export succeeds on next retry window
        log.setTryLockActionForTest(null);
        clock.advanceMillis(60_000L);
        resMgr.flushDirtyAsync().join();
        assertFalse(resMgr.hasPendingRetry(uuid));
        assertEquals(1, Files.readAllLines(recoveryPath).size());
        assertTrue(ResourceRecoveryLog.verifyRecordLine(Files.readAllLines(recoveryPath).get(0)));
    }

    @Test
    void c1FileChannelOpenFailureFailsClosedWithoutPoisoning() throws Exception {
        File dbFile = tempDir.resolve("c1_open_fail.db").toFile();
        Path parentAsFile = Files.writeString(tempDir.resolve("not_a_dir"), "blocker");
        Path invalidRecoveryPath = parentAsFile.resolve("recovery.log");
        DatabaseManager dm = track(new DatabaseManager(dbFile, TEST_LOGGER));
        dm.initialize();

        MutableClock clock = new MutableClock(10_000L);
        RetryPolicy policy = new RetryPolicy(1_000L, 60_000L, 2);
        ResourceRecoveryLog log = new ResourceRecoveryLog(invalidRecoveryPath, TEST_LOGGER);
        CharacterRepository charRepo = new CharacterRepository();
        ResourceRepository resRepo = new ResourceRepository();
        ResourceManager resMgr = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT, dm, resRepo, TEST_LOGGER, clock, policy, log);

        UUID uuid = UUID.randomUUID();
        CharacterData data = CharacterData.createNew(uuid, "OpenFail", Race.HUMAN, 1, 1000L);
        TestDatabaseAccess.executeSync(dm, conn -> charRepo.insert(conn, data));
        resMgr.loadOrInitializeAsync(uuid, newStatManager().recalculate(data), true).join();
        installUpdateFailureTrigger(dm, "fail_open_channel");

        assertEquals(ResourceOperationResult.SUCCESS, resMgr.consume(uuid, ResourceType.HP, 19.0)); // 81 HP
        resMgr.unloadAndSaveAsync(uuid).join();
        clock.advanceMillis(1_000L);
        resMgr.flushDirtyAsync().join();

        assertFalse(log.isPoisoned());
        assertTrue(resMgr.hasPendingRetry(uuid));
        assertTrue(resMgr.isPendingRetryExhausted(uuid));
        assertEquals(81.0, resMgr.getPendingRetry(uuid).orElseThrow().stored().currentHp(), 1e-6);
    }

    // ==================== HELPERS ====================

    private static String readLineWithTimeout(BufferedReader reader, long timeout, TimeUnit unit) throws Exception {
        CompletableFuture<String> future = CompletableFuture.supplyAsync(() -> {
            try {
                return reader.readLine();
            } catch (IOException ex) {
                throw new RuntimeException(ex);
            }
        });
        return future.get(timeout, unit);
    }

    private static void installUpdateFailureTrigger(DatabaseManager dm, String triggerName) throws SQLException {
        TestDatabaseAccess.executeSync(dm, conn -> {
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

    private static void dropTrigger(DatabaseManager dm, String triggerName) throws SQLException {
        TestDatabaseAccess.executeSync(dm, conn -> {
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
}

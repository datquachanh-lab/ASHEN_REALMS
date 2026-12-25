package com.ashenrealms.rpg.character;

import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.database.CharacterRepository;
import com.ashenrealms.rpg.database.DatabaseManager;
import com.ashenrealms.rpg.database.ShutdownResult;
import com.ashenrealms.rpg.database.TestDatabaseAccess;
import com.ashenrealms.rpg.race.Race;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.nio.file.Files;
import java.nio.file.Path;
import java.sql.Statement;
import java.time.Clock;
import java.time.Instant;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.locks.LockSupport;
import java.util.logging.Logger;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * Pure-Java JUnit 5 verification suite for WP03-S2:
 * {@link CharacterManager#flushForShutdown()} batch wiring, Recovery v2 replay,
 * stale-session/epoch isolation, and shutdown budget cutoff (WP03-QA-05..08).
 */
class CharacterManagerBatchShutdownTest {

    private static final Instant FIXED_INSTANT = Instant.now().plusSeconds(10);
    private static final long FIXED_NOW = FIXED_INSTANT.toEpochMilli();
    private static final Clock FIXED_CLOCK = Clock.fixed(FIXED_INSTANT, ZoneOffset.UTC);

    @TempDir
    Path tempDir;

    // -------------------------------------------------------------------------
    // WP03-QA-05: flushForShutdown batch wiring (> 50 players) & unloadPlayer
    // -------------------------------------------------------------------------

    @Test
    void qa05_flushForShutdownUsesUpdateBatchAcrossMultipleChunksAndPreservesUnloadPlayer() throws Exception {
        Path dbPath = tempDir.resolve("qa05.db");
        Path recoveryDir = tempDir.resolve("qa05_recovery");
        Logger logger = Logger.getLogger("wp03-qa05");
        CharacterRepository repo = new CharacterRepository(FIXED_CLOCK);

        DatabaseManager db = new DatabaseManager(dbPath.toFile(), logger);
        db.initialize();
        CharacterManager manager = CharacterManager.open(
                db, repo, ProgressionRuleConfig.defaults(), logger, recoveryDir);

        int totalPlayers = 56; // 1 unloaded + 55 remaining (> DEFAULT_BATCH_CHUNK_SIZE=50 -> 2 chunks)
        List<UUID> uuids = new ArrayList<>(totalPlayers);
        for (int i = 0; i < totalPlayers; i++) {
            UUID uuid = UUID.nameUUIDFromBytes(("qa05-" + i).getBytes());
            uuids.add(uuid);
            String name = "Player" + i;
            assertTrue(manager.loadPlayer(uuid, name).get(5, TimeUnit.SECONDS).isEmpty());
            assertEquals(SelectionResult.SUCCESS,
                    manager.selectRace(uuid, name, Race.values()[i % Race.values().length]).get(5, TimeUnit.SECONDS));
            assertTrue(manager.setTutorialCompleted(uuid, true).get(5, TimeUnit.SECONDS));
            assertEquals(SelectionResult.SUCCESS,
                    manager.selectClass(uuid, PlayerClass.values()[i % PlayerClass.values().length]).get(5, TimeUnit.SECONDS));
            long epoch = manager.sessions().currentEpoch(uuid);
            assertEquals(XpResult.Status.COMMITTED,
                    manager.addXpAsync(uuid, 10L + i, epoch).get(5, TimeUnit.SECONDS).status());
        }

        // Unload player 0 via normal unloadPlayer path (single-row update)
        UUID unloadedUuid = uuids.get(0);
        manager.unloadPlayer(unloadedUuid).get(5, TimeUnit.SECONDS);
        assertTrue(manager.getCached(unloadedUuid).isEmpty());

        // Simulate offline DB edit to player 0; flushForShutdown must NOT touch unloaded player 0
        TestDatabaseAccess.executeSync(db, conn -> {
            try (Statement stmt = conn.createStatement()) {
                stmt.executeUpdate("UPDATE players SET gold = 7777 WHERE uuid = '" + unloadedUuid + "'");
            }
            return null;
        });

        ShutdownResult shutdownResult = db.shutdownWithRecoveryFlush(
                manager::flushForShutdown, 5000L, 2000L, 2000L);
        assertTrue(shutdownResult.isClean(), "Expected clean shutdown after multi-chunk batch flush");
        assertTrue(manager.getCached(uuids.get(1)).isEmpty());

        // Verify in fresh DB that player 0 kept gold=7777 and players 1..55 were flushed with FIXED_NOW
        DatabaseManager verifyDb = new DatabaseManager(dbPath.toFile(), logger);
        verifyDb.initialize();
        try {
            TestDatabaseAccess.executeSync(verifyDb, conn -> {
                CharacterData p0 = repo.findByUuid(conn, unloadedUuid).orElseThrow();
                assertEquals(7777L, p0.getGold());
                for (int i = 1; i < totalPlayers; i++) {
                    CharacterData p = repo.findByUuid(conn, uuids.get(i)).orElseThrow();
                    assertEquals(FIXED_NOW, p.getUpdatedAt(), "Missing batch updated_at for index " + i);
                    assertEquals(10L + i, p.getXp());
                }
                return null;
            });
        } finally {
            verifyDb.shutdown();
        }
    }

    // -------------------------------------------------------------------------
    // WP03-QA-06: Stale snapshot, death XP penalty & epoch isolation (Oracle #6/#7)
    // -------------------------------------------------------------------------

    @Test
    void qa06_staleSessionAndDeathPenaltyIsolationBeforeShutdown() throws Exception {
        Path dbPath = tempDir.resolve("qa06.db");
        Path recoveryDir = tempDir.resolve("qa06_recovery");
        Logger logger = Logger.getLogger("wp03-qa06");
        CharacterRepository repo = new CharacterRepository(FIXED_CLOCK);

        DatabaseManager db = new DatabaseManager(dbPath.toFile(), logger);
        db.initialize();
        CharacterManager manager = CharacterManager.open(
                db, repo, ProgressionRuleConfig.defaults(), logger, recoveryDir);

        UUID uuid = UUID.nameUUIDFromBytes("qa06-player".getBytes());
        assertTrue(manager.loadPlayer(uuid, "OracleTester").get(5, TimeUnit.SECONDS).isEmpty());
        assertEquals(SelectionResult.SUCCESS,
                manager.selectRace(uuid, "OracleTester", Race.HUMAN).get(5, TimeUnit.SECONDS));

        long epoch1 = manager.sessions().currentEpoch(uuid);
        assertEquals(XpResult.Status.COMMITTED,
                manager.addXpAsync(uuid, 200L, epoch1).get(5, TimeUnit.SECONDS).status());
        XpResult deathRes = manager.applyDeathXpPenaltyAsync(uuid, epoch1, 9001L).get(5, TimeUnit.SECONDS);
        assertEquals(XpResult.Status.COMMITTED, deathRes.status());
        long xpAfterDeath = deathRes.afterXp();

        // Disconnect & reconnect -> epoch2
        manager.unloadPlayer(uuid, epoch1).get(5, TimeUnit.SECONDS);
        assertTrue(manager.loadPlayer(uuid, "OracleTester").get(5, TimeUnit.SECONDS).isPresent());
        long epoch2 = manager.sessions().currentEpoch(uuid);
        assertTrue(epoch2 > epoch1);

        assertEquals(XpResult.Status.COMMITTED,
                manager.addXpAsync(uuid, 50L, epoch2).get(5, TimeUnit.SECONDS).status());
        // Stale epoch1 write must be rejected
        assertEquals(XpResult.Status.STALE_SESSION,
                manager.addXpAsync(uuid, 9999L, epoch1).get(5, TimeUnit.SECONDS).status());

        ShutdownResult shutdownResult = db.shutdownWithRecoveryFlush(
                manager::flushForShutdown, 5000L, 2000L, 2000L);
        assertTrue(shutdownResult.isClean());

        DatabaseManager verifyDb = new DatabaseManager(dbPath.toFile(), logger);
        verifyDb.initialize();
        try {
            TestDatabaseAccess.executeSync(verifyDb, conn -> {
                CharacterData persisted = repo.findByUuid(conn, uuid).orElseThrow();
                assertEquals(xpAfterDeath + 50L, persisted.getXp());
                assertEquals(FIXED_NOW, persisted.getUpdatedAt());
                return null;
            });
        } finally {
            verifyDb.shutdown();
        }
    }

    // -------------------------------------------------------------------------
    // WP03-QA-07: Mid-chunk error recovery replay & shutdown budget cutoff
    // -------------------------------------------------------------------------

    @Test
    void qa07_midChunkTriggerExportsOnlyFailedRowAndReplaysCleanly() throws Exception {
        Path dbPath = tempDir.resolve("qa07_trigger.db");
        Path recoveryDir = tempDir.resolve("qa07_trigger_recovery");
        Logger logger = Logger.getLogger("wp03-qa07-trigger");
        CharacterRepository repo = new CharacterRepository(FIXED_CLOCK);

        DatabaseManager db = new DatabaseManager(dbPath.toFile(), logger);
        db.initialize();
        CharacterManager manager = CharacterManager.open(
                db, repo, ProgressionRuleConfig.defaults(), logger, recoveryDir);

        int count = 55; // chunk 1 = 50, chunk 2 = 5
        List<UUID> uuids = new ArrayList<>(count);
        for (int i = 0; i < count; i++) {
            UUID uuid = UUID.nameUUIDFromBytes(("qa07-trg-" + i).getBytes());
            uuids.add(uuid);
            assertTrue(manager.loadPlayer(uuid, "Trg" + i).get(5, TimeUnit.SECONDS).isEmpty());
            assertEquals(SelectionResult.SUCCESS,
                    manager.selectRace(uuid, "Trg" + i, Race.HUMAN).get(5, TimeUnit.SECONDS));
            long epoch = manager.sessions().currentEpoch(uuid);
            assertEquals(XpResult.Status.COMMITTED,
                    manager.addXpAsync(uuid, 300L + i, epoch).get(5, TimeUnit.SECONDS).status());
        }

        // Deterministic sorted UUID order: pick the highest UUID so it lands in chunk 2
        List<UUID> sorted = uuids.stream().sorted().toList();
        UUID blockedUuid = sorted.get(52);

        TestDatabaseAccess.executeSync(db, conn -> {
            try (Statement stmt = conn.createStatement()) {
                stmt.execute("""
                        CREATE TRIGGER trg_block_chunk2_player
                        BEFORE UPDATE ON players
                        WHEN NEW.uuid = '%s'
                        BEGIN
                            SELECT RAISE(ABORT, 'qa07_chunk2_abort');
                        END;
                        """.formatted(blockedUuid));
            }
            return null;
        });

        ShutdownResult shutdownResult = db.shutdownWithRecoveryFlush(
                manager::flushForShutdown, 5000L, 2000L, 2000L);
        assertFalse(shutdownResult.isClean());
        assertTrue(shutdownResult.recoveryExportSucceeded());

        // Drop trigger, re-open -> recovery log replays the single failed player
        DatabaseManager reopenDb = new DatabaseManager(dbPath.toFile(), logger);
        reopenDb.initialize();
        try {
            TestDatabaseAccess.executeSync(reopenDb, conn -> {
                try (Statement stmt = conn.createStatement()) {
                    stmt.execute("DROP TRIGGER IF EXISTS trg_block_chunk2_player");
                }
                // Before replay: blocked row has old updated_at != FIXED_NOW
                assertFalse(repo.findByUuid(conn, blockedUuid).orElseThrow().getUpdatedAt() == FIXED_NOW);
                return null;
            });

            CharacterManager reopened = CharacterManager.open(
                    reopenDb, repo, ProgressionRuleConfig.defaults(), logger, recoveryDir);
            TestDatabaseAccess.executeSync(reopenDb, conn -> {
                CharacterData replayed = repo.findByUuid(conn, blockedUuid).orElseThrow();
                assertEquals(FIXED_NOW, replayed.getUpdatedAt());
                return null;
            });
            assertTrue(reopenDb.shutdownWithRecoveryFlush(
                    reopened::flushForShutdown, 5000L, 2000L, 2000L).isClean());
        } finally {
            reopenDb.shutdown();
        }
    }

    @Test
    void qa07_budgetCutoffExportsRemainingChunksWithoutDataLoss() throws Exception {
        Path dbPath = tempDir.resolve("qa07_budget.db");
        Path recoveryDir = tempDir.resolve("qa07_budget_recovery");
        Logger logger = Logger.getLogger("wp03-qa07-budget");
        CharacterRepository repo = new CharacterRepository(FIXED_CLOCK);

        DatabaseManager db = new DatabaseManager(dbPath.toFile(), logger);
        db.initialize();
        CharacterManager manager = CharacterManager.open(
                db, repo, ProgressionRuleConfig.defaults(), logger, recoveryDir);

        int count = 55; // chunk 1 = 50, chunk 2 = 5
        List<UUID> uuids = new ArrayList<>(count);
        for (int i = 0; i < count; i++) {
            UUID uuid = UUID.nameUUIDFromBytes(("qa07-bud-" + i).getBytes());
            uuids.add(uuid);
            assertTrue(manager.loadPlayer(uuid, "Bud" + i).get(5, TimeUnit.SECONDS).isEmpty());
            assertEquals(SelectionResult.SUCCESS,
                    manager.selectRace(uuid, "Bud" + i, Race.HUMAN).get(5, TimeUnit.SECONDS));
            long epoch = manager.sessions().currentEpoch(uuid);
            assertEquals(XpResult.Status.COMMITTED,
                    manager.addXpAsync(uuid, 400L + i, epoch).get(5, TimeUnit.SECONDS).status());
        }

        // Stop before chunk 2 (call 1 = false -> chunk 1 commits; call 2 = true -> chunk 2 exported)
        AtomicInteger chunkChecks = new AtomicInteger(0);
        manager.setShutdownStopHookForTest(() -> chunkChecks.incrementAndGet() >= 2);

        ShutdownResult shutdownResult = db.shutdownWithRecoveryFlush(
                manager::flushForShutdown, 5000L, 2000L, 2000L);
        assertFalse(shutdownResult.isClean());
        assertTrue(shutdownResult.recoveryExportSucceeded());
        assertEquals(2, chunkChecks.get());

        // Reopen & replay -> all 55 players must have FIXED_NOW after recovery replay
        DatabaseManager reopenDb = new DatabaseManager(dbPath.toFile(), logger);
        reopenDb.initialize();
        try {
            CharacterManager reopened = CharacterManager.open(
                    reopenDb, repo, ProgressionRuleConfig.defaults(), logger, recoveryDir);
            TestDatabaseAccess.executeSync(reopenDb, conn -> {
                for (UUID uuid : uuids) {
                    assertEquals(FIXED_NOW, repo.findByUuid(conn, uuid).orElseThrow().getUpdatedAt());
                }
                return null;
            });
            assertTrue(reopenDb.shutdownWithRecoveryFlush(
                    reopened::flushForShutdown, 5000L, 2000L, 2000L).isClean());
        } finally {
            reopenDb.shutdown();
        }
    }

    // -------------------------------------------------------------------------
    // WP03-QA-08: Worker timeout (SHUTDOWN_INCOMPLETE) deferred-close guard
    // -------------------------------------------------------------------------

    @Test
    void qa08_workerTimeoutSkipsFinalPersistenceAndPreservesFailClosed() throws Exception {
        Path qa08Dir = Files.createTempDirectory("wp03_qa08_");
        Path dbPath = qa08Dir.resolve("qa08_timeout.db");
        Path recoveryDir = qa08Dir.resolve("qa08_timeout_recovery");
        Logger logger = Logger.getLogger("wp03-qa08");
        CharacterRepository repo = new CharacterRepository(FIXED_CLOCK);

        DatabaseManager db = new DatabaseManager(dbPath.toFile(), logger);
        db.initialize();
        CharacterManager manager = CharacterManager.open(
                db, repo, ProgressionRuleConfig.defaults(), logger, recoveryDir);

        CountDownLatch workerEntered = new CountDownLatch(1);
        AtomicBoolean releaseWorker = new AtomicBoolean(false);
        db.runAsync(conn -> {
            workerEntered.countDown();
            while (!releaseWorker.get()) {
                LockSupport.parkNanos(500_000L);
            }
        });
        assertTrue(workerEntered.await(5, TimeUnit.SECONDS));

        AtomicInteger flushCalled = new AtomicInteger(0);
        ShutdownResult result = db.shutdownWithRecoveryFlush(() -> {
            flushCalled.incrementAndGet();
            return manager.flushForShutdown();
        }, 50L, 50L, 200L);

        releaseWorker.set(true);
        try {
            assertFalse(result.isClean());
            assertEquals(0, flushCalled.get(), "FINAL_PERSISTENCE must not run on SHUTDOWN_INCOMPLETE");
        } finally {
            db.shutdown();
        }
    }
}

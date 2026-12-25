package com.ashenrealms.rpg;

import com.ashenrealms.rpg.database.TestDatabaseAccess;

import com.ashenrealms.rpg.character.BasicStats;
import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.character.CharacterManager;
import com.ashenrealms.rpg.character.ProgressionRuleConfig;
import com.ashenrealms.rpg.character.SelectionResult;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.database.CharacterRepository;
import com.ashenrealms.rpg.database.DatabaseManager;
import com.ashenrealms.rpg.race.Race;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.io.File;
import java.nio.file.Path;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.atomic.AtomicReference;
import java.util.logging.Logger;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * End-to-end Milestone 1 progression, concurrency, and async lifecycle tests.
 */
class CharacterManagerProgressionTest {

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
    void fullMilestone1LifecycleAndAsyncWorkerThread() throws SQLException {
        File dbFile = tempDir.resolve("ashen_realms.db").toFile();
        databaseManager = new DatabaseManager(dbFile, Logger.getLogger("TestMgr"));
        databaseManager.initialize();

        CharacterManager manager = new CharacterManager(
                databaseManager,
                new CharacterRepository(),
                ProgressionRuleConfig.defaults(),
                Logger.getLogger("TestMgr")
        );

        UUID uuid = UUID.randomUUID();
        String callerThread = Thread.currentThread().getName();
        AtomicReference<String> workerThread = new AtomicReference<>();

        // 1. Verify DB operations run on dedicated worker thread, never on caller/main thread
        databaseManager.supplyAsync(conn -> {
            workerThread.set(Thread.currentThread().getName());
            return true;
        }).join();
        assertEquals(DatabaseManager.WORKER_THREAD_NAME, workerThread.get());
        assertFalse(callerThread.equals(workerThread.get()));

        // 2. New player load returns empty (prompts Race Selection)
        Optional<CharacterData> initialLoad = manager.loadPlayer(uuid, "Traveler").join();
        assertTrue(initialLoad.isEmpty(), "Brand-new player must not have existing character");

        // 3. Invalid race rejected
        assertEquals(SelectionResult.INVALID_SELECTION, manager.selectRace(uuid, "Traveler", null).join());

        // 4. Valid race selection succeeds
        assertEquals(SelectionResult.SUCCESS, manager.selectRace(uuid, "Traveler", Race.DWARF).join());

        // 5. Re-selecting race is blocked
        assertEquals(SelectionResult.ALREADY_SELECTED, manager.selectRace(uuid, "Traveler", Race.HUMAN).join());

        // 6. Class selection blocked until Floor 1 tutorial is completed
        assertEquals(SelectionResult.TUTORIAL_NOT_COMPLETED, manager.selectClass(uuid, PlayerClass.VANGUARD).join());

        // 7. Complete Floor 1 tutorial -> Class selection succeeds
        assertTrue(manager.setTutorialCompleted(uuid, true).join());
        assertEquals(SelectionResult.SUCCESS, manager.selectClass(uuid, PlayerClass.VANGUARD).join());

        // 8. Re-selecting class is blocked
        assertEquals(SelectionResult.ALREADY_SELECTED, manager.selectClass(uuid, PlayerClass.WARDEN).join());

        // 9. Disconnect -> unload from cache
        manager.unloadPlayer(uuid).join();
        assertTrue(manager.getCached(uuid).isEmpty());

        // 10. Reconnect (even with renamed username) -> loaded by UUID, Race & Class preserved
        Optional<CharacterData> reconnected = manager.loadPlayer(uuid, "TravelerRenamed").join();
        assertTrue(reconnected.isPresent(), "Returning player must not be prompted to recreate character");
        assertEquals("TravelerRenamed", reconnected.get().getUsername());
        assertEquals(Race.DWARF, reconnected.get().getRace());
        assertEquals(PlayerClass.VANGUARD, reconnected.get().getPlayerClass());
    }

    @Test
    void basicStatsApplyRacialPassivesAccurately() {
        ProgressionRuleConfig cfg = ProgressionRuleConfig.defaults();
        CharacterData highElf = CharacterData.createNew(UUID.randomUUID(), "Elf", Race.HIGH_ELF, 1, 1L);
        BasicStats elfStats = BasicStats.compute(highElf, cfg);
        // +5% Max MP (50 -> 53), -2% Max HP (100 -> 98)
        assertEquals(98, elfStats.maxHp());
        assertEquals(53, elfStats.maxMp());

        CharacterData dwarf = CharacterData.createNew(UUID.randomUUID(), "Dwarf", Race.DWARF, 1, 1L);
        BasicStats dwarfStats = BasicStats.compute(dwarf, cfg);
        // +5% DEF (10 -> 11)
        assertEquals(11, dwarfStats.def());
    }

    @Test
    void concurrentTwoPlayersAndRapidSpamClicksMaintainStrictIntegrity() throws SQLException {
        // Covers TEST 13 (2 players simultaneously) & TEST 14 (rapid repeated clicks)
        File dbFile = tempDir.resolve("concurrency.db").toFile();
        databaseManager = new DatabaseManager(dbFile, Logger.getLogger("TestConcurrency"));
        databaseManager.initialize();

        CharacterManager manager = new CharacterManager(
                databaseManager,
                new CharacterRepository(),
                ProgressionRuleConfig.defaults(),
                Logger.getLogger("TestConcurrency")
        );

        UUID playerA = UUID.randomUUID();
        UUID playerB = UUID.randomUUID();

        CompletableFuture<Optional<CharacterData>> loadA = manager.loadPlayer(playerA, "PlayerA");
        CompletableFuture<Optional<CharacterData>> loadB = manager.loadPlayer(playerB, "PlayerB");
        CompletableFuture.allOf(loadA, loadB).join();

        // Simulate 10 rapid spam clicks for PlayerA + simultaneous creation for PlayerB
        List<CompletableFuture<SelectionResult>> spamCalls = new ArrayList<>();
        for (int i = 0; i < 10; i++) {
            Race targetRace = (i % 2 == 0) ? Race.DRAKARI : Race.UMBRAKIN;
            spamCalls.add(manager.selectRace(playerA, "PlayerA", targetRace));
        }
        CompletableFuture<SelectionResult> pickB = manager.selectRace(playerB, "PlayerB", Race.SERAPHIM);

        CompletableFuture.allOf(spamCalls.toArray(new CompletableFuture[0])).join();
        assertEquals(SelectionResult.SUCCESS, pickB.join());

        long successCountA = spamCalls.stream().map(CompletableFuture::join).filter(SelectionResult::isSuccess).count();
        long alreadyCountA = spamCalls.stream().map(CompletableFuture::join)
                .filter(r -> r == SelectionResult.ALREADY_SELECTED).count();
        assertEquals(1, successCountA, "Rapid clicks must commit exactly once");
        assertEquals(9, alreadyCountA, "Subsequent rapid clicks must be rejected as ALREADY_SELECTED");

        int rowCount = TestDatabaseAccess.executeSync(databaseManager, conn -> {
            try (PreparedStatement stmt = conn.prepareStatement("SELECT COUNT(*) FROM players");
                 ResultSet rs = stmt.executeQuery()) {
                return rs.next() ? rs.getInt(1) : 0;
            }
        });
        assertEquals(2, rowCount, "Exactly 2 distinct UUID rows must exist in SQLite");
    }

    @Test
    void disconnectMidAsyncWriteAndShutdownFlushDoNotLoseData() throws SQLException {
        // Covers Disconnect-Mid-Write Race & TEST 16 (shutdown drains pending writes before closing)
        File dbFile = tempDir.resolve("shutdown_flush.db").toFile();
        databaseManager = new DatabaseManager(dbFile, Logger.getLogger("TestShutdownFlush"));
        databaseManager.initialize();

        CharacterRepository repo = new CharacterRepository();
        CharacterManager manager = new CharacterManager(
                databaseManager,
                repo,
                ProgressionRuleConfig.defaults(),
                Logger.getLogger("TestShutdownFlush")
        );

        UUID uuid = UUID.randomUUID();
        manager.loadPlayer(uuid, "QuickQuitter").join();
        assertEquals(SelectionResult.SUCCESS, manager.selectRace(uuid, "QuickQuitter", Race.BEASTFOLK).join());
        assertTrue(manager.setTutorialCompleted(uuid, true).join());

        // Queue class selection AND immediately disconnect + shutdown without manually .join()ing first
        CompletableFuture<SelectionResult> classFuture = manager.selectClass(uuid, PlayerClass.RANGER);
        manager.unloadPlayer(uuid);
        databaseManager.shutdownWithFlush(manager::saveAllBlocking);

        assertEquals(SelectionResult.SUCCESS, classFuture.join());
        assertTrue(manager.getCached(uuid).isEmpty(), "Offline player must not remain cached after unload");

        // Reopen database and verify Class was NOT lost or overwritten by stale cache snapshot
        databaseManager = new DatabaseManager(dbFile, Logger.getLogger("TestShutdownFlush"));
        databaseManager.initialize();
        Optional<CharacterData> persisted = TestDatabaseAccess.executeSync(databaseManager, conn -> repo.findByUuid(conn, uuid));
        assertTrue(persisted.isPresent());
        assertEquals(Race.BEASTFOLK, persisted.get().getRace());
        assertEquals(PlayerClass.RANGER, persisted.get().getPlayerClass());
    }

    @Test
    void tutorialCompletionReplacesCachedSnapshotWithoutMutatingReaders() throws SQLException {
        File dbFile = tempDir.resolve("tutorial_copy_on_write.db").toFile();
        databaseManager = new DatabaseManager(dbFile, Logger.getLogger("TestTutorialCopyOnWrite"));
        databaseManager.initialize();
        CharacterManager manager = new CharacterManager(
                databaseManager,
                new CharacterRepository(),
                ProgressionRuleConfig.defaults(),
                Logger.getLogger("TestTutorialCopyOnWrite")
        );

        UUID uuid = UUID.randomUUID();
        manager.loadPlayer(uuid, "CopyOnWrite").join();
        assertEquals(SelectionResult.SUCCESS,
                manager.selectRace(uuid, "CopyOnWrite", Race.HUMAN).join());
        CharacterData oldSnapshot = manager.getCached(uuid).orElseThrow();

        assertTrue(manager.setTutorialCompleted(uuid, true).join());

        CharacterData newSnapshot = manager.getCached(uuid).orElseThrow();
        assertFalse(oldSnapshot.isTutorialCompleted(), "Previously returned snapshots must remain unchanged");
        assertTrue(newSnapshot.isTutorialCompleted());
        assertTrue(newSnapshot.getUpdatedAt() >= oldSnapshot.getUpdatedAt());
    }

    @Test
    void adminSetClassRespectsRaceInvariant() throws SQLException {
        File dbFile = tempDir.resolve("admin_invariant.db").toFile();
        databaseManager = new DatabaseManager(dbFile, Logger.getLogger("TestAdminInvariant"));
        databaseManager.initialize();

        CharacterManager manager = new CharacterManager(
                databaseManager,
                new CharacterRepository(),
                ProgressionRuleConfig.defaults(),
                Logger.getLogger("TestAdminInvariant")
        );

        UUID uuid = UUID.randomUUID();
        // Cannot set class if character does not exist / has no race
        assertFalse(manager.adminSetClass(uuid, PlayerClass.ARCANIST).join());

        // After setting race, setting class succeeds
        assertTrue(manager.adminSetRace(uuid, "Mage", Race.HIGH_ELF).join());
        assertTrue(manager.adminSetClass(uuid, PlayerClass.ARCANIST).join());
    }
}

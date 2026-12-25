package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.character.CharacterManager;
import com.ashenrealms.rpg.character.ProgressionRuleConfig;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.database.CharacterRepository;
import com.ashenrealms.rpg.database.DatabaseManager;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.stats.ClassModifierRegistry;
import com.ashenrealms.rpg.stats.RaceModifierRegistry;
import com.ashenrealms.rpg.stats.StatConfig;
import com.ashenrealms.rpg.stats.StatManager;
import com.ashenrealms.rpg.stats.StatType;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.io.File;
import java.nio.file.Path;
import java.sql.SQLException;
import java.util.UUID;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicLong;
import java.util.concurrent.atomic.AtomicReference;
import java.util.logging.Logger;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

class PlayerConnectionListenerHardeningTest {

    @TempDir
    Path tempDir;

    private DatabaseManager databaseManager;

    @AfterEach
    void tearDown() {
        if (databaseManager != null) {
            databaseManager.shutdown();
        }
    }

    @Test
    void joinSessionCheckRunsOnDatabaseWorker() throws Exception {
        CharacterManager characters = newCharacterManager("join_thread.db");
        StatManager stats = newStatManager();
        PlayerConnectionListener listener = new PlayerConnectionListener(null, characters, null, stats, null);
        UUID uuid = UUID.randomUUID();
        AtomicReference<String> callbackThread = new AtomicReference<>();
        CountDownLatch workerBlocked = new CountDownLatch(1);
        CountDownLatch releaseWorker = new CountDownLatch(1);
        databaseManager.runAsync(conn -> {
            workerBlocked.countDown();
            await(releaseWorker);
        });
        assertTrue(workerBlocked.await(2, TimeUnit.SECONDS));

        var join = listener.completeJoinAsync(
                uuid, "ThreadedJoin", () -> {
                    callbackThread.set(Thread.currentThread().getName());
                    return true;
                });
        releaseWorker.countDown();
        PlayerConnectionListener.JoinLoadResult result = join.join();

        assertEquals(PlayerConnectionListener.JoinOutcome.NEW_PLAYER_PRE_RACE, result.outcome());
        assertNotNull(callbackThread.get());
        assertTrue(callbackThread.get().startsWith("ashen-db-worker"));
        assertTrue(stats.getStats(uuid).isPresent());
    }

    @Test
    void staleJoinInvalidationPreservesStatsForRapidReconnect() throws Exception {
        CharacterManager characters = newCharacterManager("join_epoch.db");
        StatManager stats = newStatManager();
        PlayerConnectionListener listener = new PlayerConnectionListener(null, characters, null, stats, null);
        UUID uuid = UUID.randomUUID();
        assertTrue(characters.loadPlayer(uuid, "RapidJoin").join().isEmpty());
        assertTrue(characters.selectRace(uuid, "RapidJoin", Race.HUMAN).join().isSuccess());

        CountDownLatch oldJoinReachedSessionCheck = new CountDownLatch(1);
        CountDownLatch releaseOldJoin = new CountDownLatch(1);
        AtomicLong currentEpoch = new AtomicLong(1L);
        CountDownLatch workerBlocked = new CountDownLatch(1);
        CountDownLatch releaseWorker = new CountDownLatch(1);
        databaseManager.runAsync(conn -> {
            workerBlocked.countDown();
            await(releaseWorker);
        });
        assertTrue(workerBlocked.await(2, TimeUnit.SECONDS));
        var oldJoin = listener.completeJoinAsync(uuid, "RapidJoin", 1L, () -> {
            oldJoinReachedSessionCheck.countDown();
            try {
                if (!releaseOldJoin.await(2, TimeUnit.SECONDS)) {
                    throw new IllegalStateException("Timed out waiting for reconnect simulation");
                }
            } catch (InterruptedException ex) {
                Thread.currentThread().interrupt();
                throw new IllegalStateException("Interrupted during reconnect simulation", ex);
            }
            return currentEpoch.get() == 1L;
        });
        releaseWorker.countDown();

        assertTrue(oldJoinReachedSessionCheck.await(2, TimeUnit.SECONDS));
        currentEpoch.set(2L); // quit
        characters.unloadPlayer(uuid); // clears the old online-session flag synchronously
        currentEpoch.set(3L); // rapid reconnect
        characters.loadPlayer(uuid, "RapidJoin");

        CharacterData currentData = CharacterData.createNew(uuid, "RapidJoin", Race.HUMAN, 1, 2L);
        currentData.setPlayerClass(PlayerClass.VANGUARD);
        var currentStats = stats.recalculate(currentData, 3L);
        releaseOldJoin.countDown();

        assertEquals(PlayerConnectionListener.JoinOutcome.SESSION_INVALIDATED, oldJoin.join().outcome());
        var stored = stats.getStats(uuid).orElse(null);
        assertNotNull(stored);
        assertEquals(currentStats.getFinal(StatType.STR), stored.getFinal(StatType.STR), 1e-9);
    }

    private CharacterManager newCharacterManager(String name) throws SQLException {
        databaseManager = new DatabaseManager(new File(tempDir.resolve(name).toString()), Logger.getLogger(name));
        databaseManager.initialize();
        return new CharacterManager(databaseManager, new CharacterRepository(),
                ProgressionRuleConfig.defaults(), Logger.getLogger(name));
    }

    private static StatManager newStatManager() {
        return new StatManager(StatConfig.defaults(), RaceModifierRegistry.blueprintDefaults(),
                ClassModifierRegistry.blueprintDefaults());
    }

    private static void await(CountDownLatch latch) throws SQLException {
        try {
            if (!latch.await(2, TimeUnit.SECONDS)) {
                throw new SQLException("Timed out while coordinating test worker");
            }
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
            throw new SQLException("Interrupted while coordinating test worker", ex);
        }
    }
}

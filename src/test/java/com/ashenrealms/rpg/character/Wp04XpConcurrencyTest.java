package com.ashenrealms.rpg.character;

import com.ashenrealms.rpg.database.DatabaseManager;
import org.junit.jupiter.api.Test;

import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicReference;

import static com.ashenrealms.rpg.character.CharacterManager.XpPhase.*;
import static com.ashenrealms.rpg.character.XpResult.Status.*;
import static org.junit.jupiter.api.Assertions.*;

class Wp04XpConcurrencyTest extends Wp04XpFixture {
    private volatile CharacterManager.XpPhase pause;
    private final CountDownLatch reached = new CountDownLatch(1);
    private final CountDownLatch resume = new CountDownLatch(1);

    @Override void checkpoint(CharacterManager.XpPhase phase) {
        if (phase == pause) {
            reached.countDown();
            try {
                if (!resume.await(8, TimeUnit.SECONDS)) throw new IllegalStateException("worker gate timed out");
            } catch (InterruptedException ex) {
                Thread.currentThread().interrupt();
                throw new IllegalStateException(ex);
            }
        }
    }

    @Test void gainQuitRejoinBeforeCommit() throws Exception { reconnectRace(BEFORE_UPDATE, false); }
    @Test void gainQuitRejoinBeforePublish() throws Exception { reconnectRace(BEFORE_PUBLISH, false); }
    @Test void penaltyQuitRejoinBeforeCommit() throws Exception { reconnectRace(BEFORE_UPDATE, true); }
    @Test void penaltyQuitRejoinBeforePublish() throws Exception { reconnectRace(BEFORE_PUBLISH, true); }

    private void reconnectRace(CharacterManager.XpPhase phase, boolean penalty) throws Exception {
        seed(1, 15);
        sql("CREATE TABLE xp_writes (value INTEGER)");
        sql("CREATE TRIGGER audit AFTER UPDATE ON players WHEN NEW.xp != OLD.xp OR NEW.level != OLD.level "
                + "BEGIN INSERT INTO xp_writes VALUES (NEW.xp); END");
        pause = phase;
        var change = penalty ? chars.applyDeathXpPenaltyAsync(id, epoch, 42) : chars.addXpAsync(id, 100, epoch);
        long expected = penalty ? 14 : 15;
        int level = penalty ? 1 : 2;
        try {
            assertTrue(reached.await(5, TimeUnit.SECONDS));
            assertFields(reopened(), phase == BEFORE_UPDATE ? 1 : level, phase == BEFORE_UPDATE ? 15 : expected);
            assertFields(cached(), 1, 15);
            if (penalty) assertEquals(DUPLICATE_DEATH_ID, chars.applyDeathXpPenaltyAsync(id, epoch, 42).join().status());
            var quit = chars.unloadPlayer(id, epoch);
            var join = chars.loadPlayer(id, "Hero");
            long next = chars.sessions().currentEpoch(id);
            assertTrue(next > epoch);
            assertFalse(chars.sessions().endSession(id, epoch));
            assertEquals(STALE_SESSION, chars.addXpAsync(id, 1000, epoch).join().status());
            resume.countDown();
            var result = change.get(5, TimeUnit.SECONDS);
            assertEquals(STALE_SESSION_COMMITTED, result.status());
            assertTrue(result.committed());
            assertFalse(result.publishedToCache());
            quit.join();
            assertFields(join.join().orElseThrow(), level, expected);
            var count = db.supplyAsync(conn -> {
                try (var stmt = conn.createStatement(); var rs = stmt.executeQuery("SELECT COUNT(*) FROM xp_writes")) {
                    return rs.getInt(1);
                }
            }).join();
            assertEquals(1, count.intValue());
            assertTrue(chars.sessions().isCurrent(id, next));
            assertFields(cached(), level, expected);
            assertFields(reopened(), level, expected);
            assertTrue(stats.getStats(id).isEmpty());
        } finally {
            resume.countDown();
        }
    }

    @Test void offlineUnloadCannotOverwriteAcceptedGain() throws Exception {
        seed(1, 15);
        pause = BEFORE_UPDATE;
        var gain = chars.addXpAsync(id, 10, epoch);
        try {
            assertTrue(reached.await(5, TimeUnit.SECONDS));
            var unload = chars.unloadPlayer(id, epoch);
            resume.countDown();
            assertEquals(STALE_SESSION_COMMITTED, gain.join().status());
            unload.join();
            assertTrue(chars.getCached(id).isEmpty());
            assertFields(reopened(), 1, 25);
        } finally {
            resume.countDown();
        }
    }

    @Test void replacementWithPriorSnapshotRefreshesFromCommittedRow() throws Exception {
        seed(1, 15);
        pause = BEFORE_PUBLISH;
        var gain = chars.addXpAsync(id, 100, epoch);
        try {
            assertTrue(reached.await(5, TimeUnit.SECONDS));
            chars.unloadPlayer(id, epoch);
            long replacement = chars.sessions().beginSession(id).sessionEpoch();
            var prior = cached();
            assertFields(prior, 1, 15);
            resume.countDown();
            assertEquals(STALE_SESSION_COMMITTED, gain.join().status());
            db.runAsync(conn -> {}).join(); // barrier behind the refresh enqueued for replacement
            assertTrue(chars.sessions().isCurrent(id, replacement));
            assertFields(prior, 1, 15);
            assertFields(cached(), 2, 15);
            assertFields(reopened(), 2, 15);
        } finally {
            resume.countDown();
        }
    }

    @Test void consecutiveAcceptedGainsReadLatestRow() throws Exception {
        seed(1, 0);
        var first = chars.addXpAsync(id, 75, epoch);
        var second = chars.addXpAsync(id, 50, epoch);
        assertEquals(75, first.join().afterXp());
        assertEquals(75, second.join().beforeXp());
        assertFields(cached(), 2, 25);
        assertFields(reopened(), 2, 25);
    }

    @Test void workerNotifiesAndMainDispatcherRejectsOfflineAndNewEpoch() {
        seed(1, 0);
        var online = new AtomicBoolean(true);
        var uiCalls = new AtomicInteger();
        var dispatched = new AtomicReference<Runnable>();
        var caller = new AtomicReference<String>();
        Thread main = Thread.currentThread();
        stats.registerListener((uuid, previous, current) -> {
            caller.set(Thread.currentThread().getName());
            long token = epoch;
            dispatched.set(() -> {
                assertSame(main, Thread.currentThread());
                if (online.get() && chars.sessions().isCurrent(uuid, token)) uiCalls.incrementAndGet();
            });
        });
        assertTrue(chars.addXpAsync(id, 100, epoch).join().publishedToCache());
        assertEquals(DatabaseManager.WORKER_THREAD_NAME, caller.get());
        online.set(false);
        chars.unloadPlayer(id, epoch).join();
        dispatched.get().run();
        online.set(true);
        chars.loadPlayer(id, "Hero").join();
        dispatched.get().run();
        assertEquals(0, uiCalls.get());
    }
}

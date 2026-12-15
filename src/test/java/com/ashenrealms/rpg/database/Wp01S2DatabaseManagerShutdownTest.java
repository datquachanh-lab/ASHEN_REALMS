package com.ashenrealms.rpg.database;

import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.Timeout;
import org.junit.jupiter.api.io.TempDir;
import org.sqlite.SQLiteConnection;

import java.io.IOException;
import java.nio.channels.FileChannel;
import java.nio.channels.OverlappingFileLockException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.sql.Connection;
import java.sql.SQLException;
import java.sql.Statement;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Properties;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;
import java.util.logging.*;

import static com.ashenrealms.rpg.database.DatabaseManager.ShutdownState.*;
import static java.nio.file.StandardOpenOption.WRITE;
import static java.util.concurrent.TimeUnit.SECONDS;
import static org.junit.jupiter.api.Assertions.*;

@Timeout(30)
class Wp01S2DatabaseManagerShutdownTest {
    @TempDir Path temp;
    private final List<DatabaseManager> managers = new ArrayList<>();
    private final List<LogRecord> records = new CopyOnWriteArrayList<>();
    private final Logger logger = Logger.getAnonymousLogger();

    Wp01S2DatabaseManagerShutdownTest() {
        logger.setUseParentHandlers(false);
        logger.setLevel(Level.ALL);
        logger.addHandler(new Handler() {
            public void publish(LogRecord record) { records.add(record); }
            public void flush() {}
            public void close() {}
        });
    }

    @AfterEach
    void shutdownManagers() {
        managers.forEach(DatabaseManager::shutdown);
    }

    private DatabaseManager open(String file) throws SQLException {
        DatabaseManager db = new DatabaseManager(temp.resolve(file).toFile(), logger);
        db.initialize();
        managers.add(db);
        return db;
    }

    private static void await(CountDownLatch latch) {
        try {
            assertTrue(latch.await(10, SECONDS), "Timed out awaiting test handoff");
        } catch (InterruptedException e) {
            throw new AssertionError(e);
        }
    }

    private static void awaitState(DatabaseManager db, DatabaseManager.ShutdownState expected) throws Exception {
        long limit = System.nanoTime() + SECONDS.toNanos(5);
        while (db.getShutdownState() != expected && System.nanoTime() < limit) Thread.sleep(1);
        assertEquals(expected, db.getShutdownState());
    }

    private void checkTimeout(Connection c, int expected) throws SQLException {
        assertEquals(expected, c.unwrap(SQLiteConnection.class).getBusyTimeout());
        try (Statement stmt = c.createStatement(); var rows = stmt.executeQuery("PRAGMA busy_timeout")) {
            assertTrue(rows.next());
            assertEquals(expected, rows.getInt(1));
        }
    }

    private void checkRestoredOnClose(DatabaseManager db) {
        db.setConnectionCloseActionForTest(c -> {
            assertEquals(CLOSING, db.getShutdownState());
            checkTimeout(c, 5000);
            c.close();
        });
    }

    @Test
    void t01CleanShutdownAndReopen() throws Exception {
        DatabaseManager db = open("clean.db");
        assertEquals(RUNNING, db.getShutdownState());
        checkRestoredOnClose(db);
        assertTrue(db.shutdownWithFlush(() -> {
            assertEquals(FINAL_PERSISTENCE, db.getShutdownState());
            try {
                return db.executeSyncWithTimeout(c -> {
                    try (Statement s = c.createStatement()) {
                        s.execute("CREATE TABLE final_probe AS SELECT 42 AS n");
                        return true;
                    }
                }, 200);
            } catch (SQLException ex) { throw new AssertionError(ex); }
        }).isClean());
        assertEquals(List.of("QUIESCING","DRAINING","FINAL_PERSISTENCE","CLOSING","TERMINATED"),
                records.stream().map(LogRecord::getMessage).filter(s -> s.startsWith("SQLite shutdown state "))
                        .map(s -> s.substring("SQLite shutdown state ".length())).toList());
        assertEquals(42, (int) open("clean.db").supplyAsync(c -> {
            try (var s = c.createStatement(); var rows = s.executeQuery("SELECT n FROM final_probe")) {
                assertTrue(rows.next());
                return rows.getInt(1);
            }
        }).join());
    }

    private static void assertRefused(CompletableFuture<?> future) {
        assertTrue(future.isCompletedExceptionally());
        var cause = assertThrows(CompletionException.class, future::join).getCause();
        assertEquals(IllegalStateException.class, cause.getClass());
        assertEquals("DatabaseManager is shutting down", cause.getMessage());
    }

    @Test
    void t02DrainTenRejectEleventh() throws Exception {
        DatabaseManager db = open("drain.db");
        var release = new CountDownLatch(1);
        var count = new AtomicInteger();
        var futures = new ArrayList<CompletableFuture<Void>>();
        for (int i = 0; i < 10; i++) futures.add(db.runAsync(c -> { await(release); count.incrementAndGet(); }));
        var shutdown = CompletableFuture.supplyAsync(() -> db.shutdownWithFlush(() -> count.get() == 10));
        try {
            awaitState(db, DRAINING);
            assertRefused(db.supplyAsync(c -> 11));
        } finally {
            release.countDown();
        }
        assertTrue(shutdown.get(5, SECONDS).isClean());
        futures.forEach(CompletableFuture::join);
    }

    private CompletableFuture<Void> holdWorker(DatabaseManager db, CountDownLatch release) {
        var started = new CountDownLatch(1);
        var work = db.runAsync(c -> {
            started.countDown();
            for (;;) {
                try {
                    assertTrue(release.await(10, SECONDS));
                    return;
                } catch (InterruptedException ignored) { /* model an uninterruptible SQLite call */ }
            }
        });
        await(started);
        return work;
    }

    private void assertOwned(DatabaseManager db, String file) throws Exception {
        assertTrue(db.isOwnershipHeld());
        DatabaseManager second = new DatabaseManager(temp.resolve(file).toFile(), logger);
        try {
            assertTrue(assertThrows(SQLException.class, second::initialize).getMessage().contains("already owned"));
        } finally { second.shutdown(); }
        try (FileChannel channel = FileChannel.open(temp.resolve(file + ".lock"), WRITE)) {
            assertThrows(OverlappingFileLockException.class, channel::tryLock);
        }
    }

    private void liveWorker(boolean interrupt, boolean refuseClose) throws Exception {
        DatabaseManager db = open("live.db");
        var release = new CountDownLatch(1);
        var closes = new AtomicInteger();
        var flushes = new AtomicInteger();
        db.setConnectionCloseActionForTest(c -> {
            assertEquals(DatabaseManager.WORKER_THREAD_NAME, Thread.currentThread().getName());
            closes.incrementAndGet();
            if (refuseClose) throw new SQLException("refused on worker");
            c.close();
        });
        var work = holdWorker(db, release);
        var pending = db.runAsync(c -> fail("forced drain must discard queued work"));
        try {
            if (interrupt) Thread.currentThread().interrupt();
            ShutdownResult result = db.shutdownWithFlush(() -> flushes.incrementAndGet() == 1, 30, 40, 50);
            assertEquals(interrupt, Thread.currentThread().isInterrupted());
            Thread.interrupted();
            assertEquals(interrupt, result.interrupted());
            assertFalse(result.workerTerminatedCleanly());
            assertFalse(result.connectionClosedCleanly());
            assertFalse(result.flushSucceeded());
            assertEquals(SHUTDOWN_INCOMPLETE, db.getShutdownState());
            assertTrue(db.isCloseRequested());
            assertEquals(0, closes.get());
            assertEquals(0, flushes.get());
            assertTrue(hasSevere("[DATA_RECOVERY_UNSAFE]"));
            assertOwned(db, "live.db");
            assertInstanceOf(IllegalStateException.class,
                    assertThrows(ExecutionException.class, () -> pending.get(2, SECONDS)).getCause());
        } finally {
            Thread.interrupted();
            release.countDown();
        }
        work.get(5, SECONDS);
        assertEquals(1, closes.get());
        if (refuseClose) {
            assertTrue(db.isCloseFailed());
            assertTrue(hasSevere("Deferred SQLite connection close failed"));
            assertEquals(SHUTDOWN_INCOMPLETE, db.getShutdownState());
            assertOwned(db, "live.db");
        } else {
            assertEquals(TERMINATED, db.getShutdownState());
            assertTrue(open("live.db").isInitialized());
        }
    }

    private boolean hasSevere(String text) {
        return records.stream().anyMatch(r -> r.getLevel() == Level.SEVERE && r.getMessage().contains(text));
    }

    @Test void t03LiveWorkerOwnsDeferredClose() throws Exception { liveWorker(false, false); }
    @Test void t04InterruptedShutdownRetainsOwnership() throws Exception { liveWorker(true, false); }

    // Fail-closed ownership intentionally lasts until JVM exit. Isolate these two
    // cases so Windows can release the real handles before @TempDir cleanup.
    private void runCloseFailureProcess(String scenario) throws Exception {
        var log = temp.resolve("child.log");
        var process = new ProcessBuilder(Path.of(System.getProperty("java.home"), "bin", "java").toString(),
                "-cp", System.getProperty("surefire.test.class.path", System.getProperty("java.class.path")),
                getClass().getName(), scenario, temp.toString()).redirectErrorStream(true).redirectOutput(log.toFile()).start();
        try {
            assertTrue(process.waitFor(20, SECONDS));
            assertEquals(0, process.exitValue(), Files.readString(log));
        } finally { process.destroyForcibly(); }
    }

    public static void main(String[] args) throws Exception {
        var test = new Wp01S2DatabaseManagerShutdownTest();
        test.temp = Path.of(args[1]);
        if ("deferred".equals(args[0])) test.liveWorker(false, true);
        else test.coordinatorCloseFailure();
    }

    private void coordinatorCloseFailure() throws Exception {
        DatabaseManager db = open("fail.db");
        db.setConnectionCloseActionForTest(c -> {
            assertEquals(CLOSING, db.getShutdownState());
            throw new SQLException("refused on coordinator");
        });
        ShutdownResult result = db.shutdown();
        assertFalse(result.connectionClosedCleanly());
        assertTrue(result.failureSummary().contains("refused on coordinator"));
        assertTrue(db.isCloseFailed());
        assertTrue(hasSevere("Failed to close SQLite"));
        assertEquals(SHUTDOWN_INCOMPLETE, db.getShutdownState());
        assertOwned(db, "fail.db");
    }

    @Test void t06CoordinatorCloseFailsClosed() throws Exception { runCloseFailureProcess("coordinator"); }
    @Test void t27DeferredCloseFailsClosed() throws Exception { runCloseFailureProcess("deferred"); }

    @Test
    void t07FlushFailureStillCloses() throws Exception {
        for (boolean throwing : List.of(false, true)) {
            DatabaseManager db = open("flush" + throwing + ".db");
            checkRestoredOnClose(db);
            var result = db.shutdownWithFlush(() -> {
                if (throwing) throw new IllegalStateException("flush refused");
                return false;
            });
            assertFalse(result.flushSucceeded());
            assertTrue(result.failureSummary().contains(throwing ? "flush refused" : "flush failed"));
            assertTrue(result.connectionClosedCleanly());
            assertEquals(TERMINATED, db.getShutdownState());
        }
    }

    private void raceSubmissions(int threads, int burst) throws Exception {
        var db = open("race.db");
        var ready = new CountDownLatch(threads);
        var race = new CountDownLatch(1);
        var exec = Executors.newFixedThreadPool(threads);
        var count = new AtomicInteger();
        var atFlush = new AtomicInteger();
        var results = new ArrayList<Future<List<CompletableFuture<?>>>>();
        try {
            for (int t = 0; t < threads; t++) results.add(exec.submit(() -> {
                var calls = new ArrayList<CompletableFuture<?>>();
                calls.add(db.runAsync(c -> count.incrementAndGet()));
                ready.countDown();
                await(race);
                for (int i = 0; i < burst; i++) {
                    calls.add(i % 2 == 0 ? db.runAsync(c -> count.incrementAndGet())
                            : db.supplyAsync(c -> count.incrementAndGet()));
                }
                return calls;
            }));
            await(ready);
            race.countDown();
            assertTrue(db.shutdownWithFlush(() -> { atFlush.set(count.get()); return true; }).isClean());
            int accepted = 0;
            for (var result : results) {
                for (var call : result.get(5, SECONDS)) {
                    if (call.isCompletedExceptionally()) assertRefused(call);
                    else { call.get(5, SECONDS); accepted++; }
                }
            }
            assertTrue(accepted >= threads);
            assertEquals(accepted, atFlush.get());
            assertRefused(db.runAsync(c -> fail("late admission")));
        } finally {
            race.countDown();
            exec.shutdownNow();
        }
    }

    @Test void t08ConcurrentSubmissionDuringShutdown() throws Exception { raceSubmissions(4, 50); }
    @Test void t26BurstAtSubmissionBoundary() throws Exception { raceSubmissions(12, 250); }

    private Connection blockWrites(String file) throws SQLException {
        Connection c = new org.sqlite.JDBC().connect("jdbc:sqlite:" + temp.resolve(file), new Properties());
        try (var s = c.createStatement()) {
            s.execute("CREATE TABLE probe(n INTEGER)");
            s.execute("BEGIN IMMEDIATE");
            return c;
        } catch (SQLException ex) {
            c.close();
            throw ex;
        }
    }

    private static void writeProbe(Connection c) throws SQLException {
        try (var s = c.createStatement()) { s.executeUpdate("INSERT INTO probe VALUES(1)"); }
    }

    @Test
    void t23WorkerBusyReleasesConnectionLock() throws Exception {
        var db = open("worker.db");
        checkRestoredOnClose(db);
        try (var blocker = blockWrites("worker.db")) {
            var started = new CountDownLatch(1);
            var work = db.runAsync(c -> {
                assertEquals(DatabaseManager.WORKER_THREAD_NAME, Thread.currentThread().getName());
                checkTimeout(c, 5000);
                started.countDown();
                writeProbe(c);
            });
            await(started);
            assertTrue(db.shutdownWithFlush(() -> true, 12000, 500, 500).isClean());
            var failure = assertThrows(CompletionException.class, work::join);
            assertEquals(5, assertInstanceOf(SQLException.class, failure.getCause()).getErrorCode());
        }
    }

    @Test
    void t24ScopedBusyTimeoutDuringFinalPersistence() throws Exception {
        var db = open("final.db");
        checkRestoredOnClose(db);
        var elapsed = new AtomicLong();
        try (var blocker = blockWrites("final.db")) {
            var result = db.shutdownWithFlush(() -> {
                assertEquals(FINAL_PERSISTENCE, db.getShutdownState());
                long start = System.nanoTime();
                try {
                    db.executeSyncWithTimeout(c -> { checkTimeout(c, 2000); writeProbe(c); return null; }, 500);
                    throw new AssertionError("Contended write succeeded");
                } catch (SQLException ex) {
                    elapsed.set(System.nanoTime() - start);
                    assertEquals(5, ex.getErrorCode());
                    throw new CompletionException(ex);
                }
            });
            double ms = elapsed.get() / 1_000_000.0;
            System.out.printf(Locale.ROOT, "T24-1 elapsedMs=%.3f SQLITE_BUSY restored=5000%n", ms);
            assertTrue(ms >= 1900 && ms <= 2500, "Measured lock wait " + ms + " ms");
            assertFalse(result.flushSucceeded());
            assertTrue(result.connectionClosedCleanly());
        }
    }

    @Test
    void t32SingleFlightAcrossConcurrentAndRepeatedCalls() throws Exception {
        var db = open("single.db");
        var flushes = new AtomicInteger();
        var closes = new AtomicInteger();
        var entered = new CountDownLatch(1);
        var release = new CountDownLatch(1);
        db.setConnectionCloseActionForTest(c -> { closes.incrementAndGet(); c.close(); });
        var pool = Executors.newFixedThreadPool(5);
        try {
            var first = pool.submit(() -> db.shutdownWithFlush(() -> {
                flushes.incrementAndGet(); entered.countDown(); await(release); return true;
            }));
            await(entered);
            var others = new ArrayList<Future<ShutdownResult>>();
            var ready = new CountDownLatch(4);
            for (int i = 0; i < 4; i++) others.add(pool.submit(() -> {
                ready.countDown();
                return db.shutdownWithFlush(() -> { flushes.incrementAndGet(); return false; });
            }));
            await(ready);
            release.countDown();
            var result = first.get(5, SECONDS);
            assertTrue(result.isClean());
            for (var other : others) assertSame(result, other.get(5, SECONDS));
            assertSame(result, db.shutdown());
            assertEquals(1, flushes.get());
            assertEquals(1, closes.get());
        } finally {
            release.countDown();
            pool.shutdownNow();
        }
    }

    @Test
    void t33InterruptWaitsForCooperativeWorker() throws Exception {
        var db = open("force.db");
        var started = new CountDownLatch(1);
        var forced = new CountDownLatch(1);
        var release = new CountDownLatch(1);
        var work = db.runAsync(c -> {
            started.countDown();
            try { Thread.sleep(15000); fail("Missing force interrupt"); }
            catch (InterruptedException expected) { forced.countDown(); await(release); }
        });
        await(started);
        var flag = new AtomicBoolean();
        var task = new FutureTask<>(() -> {
            var result = db.shutdownWithFlush(() -> true, 10000, 2000, 100);
            flag.set(Thread.currentThread().isInterrupted());
            return result;
        });
        Thread caller = new Thread(task);
        caller.start();
        try {
            awaitState(db, DRAINING);
            caller.interrupt();
            await(forced);
            assertFalse(task.isDone());
        } finally { release.countDown(); }
        var result = task.get(3, SECONDS);
        work.get(1, SECONDS);
        assertTrue(result.workerTerminatedCleanly());
        assertTrue(result.connectionClosedCleanly());
        assertTrue(result.interrupted());
        assertTrue(flag.get());
    }

    @Test
    void t35UnlinkFailureAllowsReopen() throws Exception {
        var db = open("unlink.db");
        Path lock = temp.resolve("unlink.db.lock");
        var unlinks = new AtomicInteger();
        db.setLockFileUnlinkForTest(path -> {
            assertEquals(lock, path);
            unlinks.incrementAndGet();
            throw new IOException("injected unlink failure");
        });
        assertTrue(db.shutdown().isClean());
        assertEquals(1, unlinks.get());
        assertTrue(Files.exists(lock));
        assertFalse(db.isOwnershipHeld());
        try (var channel = FileChannel.open(lock, WRITE); var acquired = channel.tryLock()) {
            assertNotNull(acquired);
        }
        assertTrue(open("unlink.db").isInitialized());
    }
}

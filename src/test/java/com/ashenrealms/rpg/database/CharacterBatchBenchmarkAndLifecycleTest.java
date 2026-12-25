package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.character.CharacterManager;
import com.ashenrealms.rpg.character.ProgressionRuleConfig;
import com.ashenrealms.rpg.character.SelectionResult;
import com.ashenrealms.rpg.character.XpResult;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.resources.ResourceManager;
import com.ashenrealms.rpg.resources.ResourceMaxChangePolicy;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.lang.reflect.Method;
import java.lang.reflect.Proxy;
import java.nio.file.Files;
import java.nio.file.Path;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.Statement;
import java.time.Clock;
import java.time.Instant;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Locale;
import java.util.UUID;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.function.Supplier;
import java.util.logging.Logger;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * Pure-Java JUnit 5 quantitative benchmark (WP03-QA-09, Q09 A) and PluginShutdown lifecycle
 * integrity verification (WP03-QA-10, Q10 B) on temporary SQLite WAL databases.
 */
class CharacterBatchBenchmarkAndLifecycleTest {

    private static final Instant FIXED_INSTANT = Instant.now().plusSeconds(10);
    private static final long FIXED_NOW = FIXED_INSTANT.toEpochMilli();
    private static final Clock FIXED_CLOCK = Clock.fixed(FIXED_INSTANT, ZoneOffset.UTC);
    private static final int BENCH_ITERATIONS = 5;

    @TempDir
    Path tempDir;

    // -------------------------------------------------------------------------
    // WP03-QA-09 (Q09 A): Quantitative SQLite WAL Benchmark (1, 10, 50, 200 rows)
    // -------------------------------------------------------------------------

    @Test
    void qa09_sqliteBenchmarkPerRowVsUpdateBatchAcross1To200Rows() throws Exception {
        // Warm-up JIT & SQLite WAL on isolated temp DB
        runWarmup();

        int[] rowCounts = {1, 10, 50, 200};
        for (int n : rowCounts) {
            double[] perRowMs = new double[BENCH_ITERATIONS];
            double[] batchMs = new double[BENCH_ITERATIONS];
            int perRowTxCount = -1;
            int batchTxCount = -1;

            for (int iter = 0; iter < BENCH_ITERATIONS; iter++) {
                // 1) Per-row baseline (autoCommit = true -> N transactions)
                Path perRowDbPath = tempDir.resolve("bench_perrow_" + n + "_" + iter + ".db");
                List<CharacterData> perRowTargets = seedDatabase(perRowDbPath, n, "PerRow", iter);
                DatabaseManager perRowDb = openDb(perRowDbPath, "wp03-bench-perrow");
                try {
                    CharacterRepository repo = new CharacterRepository(FIXED_CLOCK);
                    AtomicInteger txCounter = new AtomicInteger(0);
                    long startNs = System.nanoTime();
                    TestDatabaseAccess.executeSync(perRowDb, conn -> {
                        conn.setAutoCommit(true);
                        Connection spyConn = wrapTransactionCounter(conn, txCounter);
                        for (CharacterData row : perRowTargets) {
                            assertTrue(repo.update(spyConn, row));
                        }
                        return null;
                    });
                    long elapsedNs = System.nanoTime() - startNs;
                    perRowMs[iter] = elapsedNs / 1_000_000.0;
                    perRowTxCount = txCounter.get();
                    verifyPersistedRows(perRowDb, repo, perRowTargets, false);
                } finally {
                    perRowDb.shutdown();
                }

                // 2) Batch WP-03 (chunkSize = 50 -> ceil(N / 50) transactions)
                Path batchDbPath = tempDir.resolve("bench_batch_" + n + "_" + iter + ".db");
                List<CharacterData> batchTargets = seedDatabase(batchDbPath, n, "Batch", iter);
                DatabaseManager batchDb = openDb(batchDbPath, "wp03-bench-batch");
                try {
                    CharacterRepository repo = new CharacterRepository(FIXED_CLOCK);
                    AtomicInteger txCounter = new AtomicInteger(0);
                    long startNs = System.nanoTime();
                    BatchUpdateResult res = TestDatabaseAccess.executeSync(batchDb, conn -> {
                        conn.setAutoCommit(true);
                        Connection spyConn = wrapTransactionCounter(conn, txCounter);
                        return repo.updateBatch(spyConn, batchTargets, CharacterRepository.DEFAULT_BATCH_CHUNK_SIZE);
                    });
                    long elapsedNs = System.nanoTime() - startNs;
                    batchMs[iter] = elapsedNs / 1_000_000.0;
                    batchTxCount = txCounter.get();
                    assertEquals(n, res.committedCount());
                    assertTrue(res.failures().isEmpty());
                    verifyPersistedRows(batchDb, repo, batchTargets, true);
                } finally {
                    batchDb.shutdown();
                }
            }

            int expectedBatchTx = (n + CharacterRepository.DEFAULT_BATCH_CHUNK_SIZE - 1)
                    / CharacterRepository.DEFAULT_BATCH_CHUNK_SIZE;
            assertEquals(n, perRowTxCount, "Per-row tx count mismatch for N=" + n);
            assertEquals(expectedBatchTx, batchTxCount, "Batch tx count mismatch for N=" + n);

            Stats perStats = Stats.of(perRowMs);
            Stats batchStats = Stats.of(batchMs);
            double speedup = batchStats.median() > 0.0 ? perStats.median() / batchStats.median() : 0.0;

            System.out.printf(
                    Locale.ROOT,
                    "[WP03-BENCH] N=%d | perRowTx=%d batchTx=%d | perRowMs(min=%.3f,med=%.3f,max=%.3f) | batchMs(min=%.3f,med=%.3f,max=%.3f) | speedup=%.2fx%n",
                    n,
                    perRowTxCount,
                    batchTxCount,
                    perStats.min(), perStats.median(), perStats.max(),
                    batchStats.min(), batchStats.median(), batchStats.max(),
                    speedup
            );
        }
    }

    // -------------------------------------------------------------------------
    // WP03-QA-10 (Q10 B): Automated PluginShutdown Lifecycle & DB Integrity
    // -------------------------------------------------------------------------

    @Test
    void qa10_pluginShutdownLifecycleAndSqliteIntegrityAcrossRestart() throws Exception {
        Path dbPath = tempDir.resolve("qa10_lifecycle.db");
        Path recoveryDir = tempDir.resolve("qa10_recovery");
        Logger logger = Logger.getLogger("wp03-qa10");
        CharacterRepository repo = new CharacterRepository(FIXED_CLOCK);

        int totalPlayers = 60;
        List<UUID> uuids = new ArrayList<>(totalPlayers);

        // Round 1: Boot -> 60 players (> 50 -> 2 chunks) + runtime mutations + 5 unloads + PluginShutdown.stop
        DatabaseManager db1 = openDb(dbPath, "wp03-qa10-1");
        CharacterManager chars1 = CharacterManager.open(
                db1, repo, ProgressionRuleConfig.defaults(), logger, recoveryDir);
        ResourceManager resources1 = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT, db1, new ResourceRepository(), logger);

        for (int i = 0; i < totalPlayers; i++) {
            UUID uuid = UUID.nameUUIDFromBytes(("qa10-" + i).getBytes());
            uuids.add(uuid);
            String name = "Hero" + i;
            assertTrue(chars1.loadPlayer(uuid, name).get(5, TimeUnit.SECONDS).isEmpty());
            assertEquals(SelectionResult.SUCCESS,
                    chars1.selectRace(uuid, name, Race.values()[i % Race.values().length]).get(5, TimeUnit.SECONDS));
            assertTrue(chars1.setTutorialCompleted(uuid, true).get(5, TimeUnit.SECONDS));
            assertEquals(SelectionResult.SUCCESS,
                    chars1.selectClass(uuid, PlayerClass.values()[i % PlayerClass.values().length]).get(5, TimeUnit.SECONDS));
            long epoch = chars1.sessions().currentEpoch(uuid);
            assertEquals(XpResult.Status.COMMITTED,
                    chars1.addXpAsync(uuid, 25L + i, epoch).get(5, TimeUnit.SECONDS).status());
        }

        for (int i = 0; i < 5; i++) {
            chars1.unloadPlayer(uuids.get(i)).get(5, TimeUnit.SECONDS);
        }

        AtomicBoolean tasksCancelled1 = new AtomicBoolean(false);
        ShutdownResult stop1 = invokePluginShutdownStop(
                () -> tasksCancelled1.set(true),
                db1,
                resources1::flushForShutdown,
                chars1::flushForShutdown,
                logger,
                5000L, 2000L, 2000L
        );
        assertTrue(tasksCancelled1.get());
        assertTrue(stop1.isClean(), "Round 1 PluginShutdown.stop must be clean");

        // Verify PRAGMA integrity_check = ok, 60/60 rows persisted, 0 ARCS recovery frames, and Round 2 clean restart
        DatabaseManager db2 = openDb(dbPath, "wp03-qa10-2");
        try {
            TestDatabaseAccess.executeSync(db2, conn -> {
                try (Statement stmt = conn.createStatement();
                     ResultSet rs = stmt.executeQuery("PRAGMA integrity_check")) {
                    assertTrue(rs.next());
                    assertEquals("ok", rs.getString(1));
                }
                for (int i = 0; i < totalPlayers; i++) {
                    CharacterData row = repo.findByUuid(conn, uuids.get(i)).orElseThrow();
                    assertEquals(25L + i, row.getXp());
                    if (i >= 5) {
                        assertEquals(FIXED_NOW, row.getUpdatedAt());
                    }
                }
                return null;
            });

            Path recoveryLogFile = recoveryDir.resolve("character_recovery.log");
            assertTrue(!Files.exists(recoveryLogFile) || Files.size(recoveryLogFile) < 76L,
                    "Recovery log must contain 0 ARCS frames (header-only) after clean shutdown");

            CharacterManager chars2 = CharacterManager.open(
                    db2, repo, ProgressionRuleConfig.defaults(), logger, recoveryDir);
            ResourceManager resources2 = new ResourceManager(
                    ResourceMaxChangePolicy.CLAMP_CURRENT, db2, new ResourceRepository(), logger);

            AtomicBoolean tasksCancelled2 = new AtomicBoolean(false);
            ShutdownResult stop2 = invokePluginShutdownStop(
                    () -> tasksCancelled2.set(true),
                    db2,
                    resources2::flushForShutdown,
                    chars2::flushForShutdown,
                    logger,
                    5000L, 2000L, 2000L
            );
            assertTrue(tasksCancelled2.get());
            assertTrue(stop2.isClean(), "Round 2 clean restart PluginShutdown.stop must be clean");
        } finally {
            db2.shutdown();
        }

        DatabaseManager db3 = openDb(dbPath, "wp03-qa10-3");
        try {
            TestDatabaseAccess.executeSync(db3, conn -> {
                try (Statement stmt = conn.createStatement();
                     ResultSet rs = stmt.executeQuery("PRAGMA integrity_check")) {
                    assertTrue(rs.next());
                    assertEquals("ok", rs.getString(1));
                }
                return null;
            });
        } finally {
            db3.shutdown();
        }
    }

    // -------------------------------------------------------------------------
    // Helpers
    // -------------------------------------------------------------------------

    private void runWarmup() throws Exception {
        Path warmupDbPath = tempDir.resolve("warmup.db");
        List<CharacterData> targets = seedDatabase(warmupDbPath, 20, "Warmup", 0);
        DatabaseManager db = openDb(warmupDbPath, "wp03-warmup");
        try {
            CharacterRepository repo = new CharacterRepository(FIXED_CLOCK);
            TestDatabaseAccess.executeSync(db, conn -> {
                repo.updateBatch(conn, targets, CharacterRepository.DEFAULT_BATCH_CHUNK_SIZE);
                return null;
            });
        } finally {
            db.shutdown();
        }
    }

    private static DatabaseManager openDb(Path dbPath, String loggerName) throws Exception {
        DatabaseManager db = new DatabaseManager(dbPath.toFile(), Logger.getLogger(loggerName));
        db.initialize();
        return db;
    }

    private static List<CharacterData> seedDatabase(Path dbPath, int n, String prefix, int iter) throws Exception {
        DatabaseManager db = openDb(dbPath, "wp03-seed");
        try {
            CharacterRepository repo = new CharacterRepository(FIXED_CLOCK);
            long baseTime = FIXED_NOW - 10_000L;
            List<CharacterData> updates = new ArrayList<>(n);
            TestDatabaseAccess.executeSync(db, conn -> {
                for (int i = 0; i < n; i++) {
                    UUID uuid = UUID.nameUUIDFromBytes((prefix + "-" + iter + "-" + i).getBytes());
                    CharacterData initial = CharacterData.createNew(uuid, "Init" + i, Race.HUMAN, 1, baseTime);
                    assertTrue(repo.insert(conn, initial));
                    updates.add(new CharacterData(
                            uuid,
                            prefix + "User" + i,
                            Race.values()[i % Race.values().length],
                            PlayerClass.values()[i % PlayerClass.values().length],
                            3 + (i % 15),
                            500L + i,
                            2 + (i % 4),
                            100L + i,
                            null,
                            true,
                            baseTime,
                            FIXED_NOW
                    ));
                }
                return null;
            });
            return updates;
        } finally {
            db.shutdown();
        }
    }

    private static void verifyPersistedRows(
            DatabaseManager db,
            CharacterRepository repo,
            List<CharacterData> expectedList,
            boolean checkFixedNow
    ) throws Exception {
        TestDatabaseAccess.executeSync(db, conn -> {
            for (CharacterData expected : expectedList) {
                CharacterData actual = repo.findByUuid(conn, expected.getUuid()).orElseThrow();
                assertEquals(expected.getUsername(), actual.getUsername());
                assertEquals(expected.getLevel(), actual.getLevel());
                assertEquals(expected.getXp(), actual.getXp());
                if (checkFixedNow) {
                    assertEquals(FIXED_NOW, actual.getUpdatedAt());
                }
            }
            return null;
        });
    }

    private static Connection wrapTransactionCounter(Connection delegate, AtomicInteger txCounter) {
        return (Connection) Proxy.newProxyInstance(
                Connection.class.getClassLoader(),
                new Class<?>[]{Connection.class},
                (proxy, method, args) -> {
                    if ("commit".equals(method.getName())) {
                        txCounter.incrementAndGet();
                    }
                    Object res = method.invoke(delegate, args);
                    if ("prepareStatement".equals(method.getName()) && res instanceof PreparedStatement ps) {
                        return Proxy.newProxyInstance(
                                PreparedStatement.class.getClassLoader(),
                                new Class<?>[]{PreparedStatement.class},
                                (psProxy, psMethod, psArgs) -> {
                                    Object psRes = psMethod.invoke(ps, psArgs);
                                    if ("executeUpdate".equals(psMethod.getName()) && delegate.getAutoCommit()) {
                                        txCounter.incrementAndGet();
                                    }
                                    return psRes;
                                }
                        );
                    }
                    return res;
                }
        );
    }

    private static ShutdownResult invokePluginShutdownStop(
            Runnable cancelTasks,
            DatabaseManager db,
            Supplier<ShutdownResult.FlushResult> resources,
            Supplier<ShutdownResult.FlushResult> characters,
            Logger logger,
            long drain,
            long force,
            long lock
    ) throws Exception {
        Class<?> clazz = Class.forName("com.ashenrealms.rpg.PluginShutdown");
        Method stop = clazz.getDeclaredMethod(
                "stop",
                Runnable.class,
                DatabaseManager.class,
                Supplier.class,
                Supplier.class,
                Logger.class,
                long.class,
                long.class,
                long.class
        );
        stop.setAccessible(true);
        return (ShutdownResult) stop.invoke(null, cancelTasks, db, resources, characters, logger, drain, force, lock);
    }

    private record Stats(double min, double median, double max) {
        static Stats of(double[] values) {
            double[] copy = Arrays.copyOf(values, values.length);
            Arrays.sort(copy);
            double median = copy.length % 2 == 1
                    ? copy[copy.length / 2]
                    : (copy[copy.length / 2 - 1] + copy[copy.length / 2]) / 2.0;
            return new Stats(copy[0], median, copy[copy.length - 1]);
        }
    }
}

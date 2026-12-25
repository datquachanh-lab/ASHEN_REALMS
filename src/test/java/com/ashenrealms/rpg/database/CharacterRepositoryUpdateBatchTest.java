package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.race.Race;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.lang.reflect.Proxy;
import java.nio.file.Path;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.SQLException;
import java.sql.Statement;
import java.time.Clock;
import java.time.Instant;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.logging.Logger;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * Pure-Java JUnit 5 verification suite for {@link CharacterRepository#updateBatch} (WP03-QA-01..04).
 */
class CharacterRepositoryUpdateBatchTest {

    private static final long CREATED_AT = 1_700_000_000_000L;
    private static final long FIXED_NOW = 1_765_000_000_123L;
    private static final Clock FIXED_CLOCK =
            Clock.fixed(Instant.ofEpochMilli(FIXED_NOW), ZoneOffset.UTC);

    @TempDir
    Path tempDir;

    // -------------------------------------------------------------------------
    // WP03-QA-01: Happy path, chunk boundaries, 10-column fidelity, Clock
    // -------------------------------------------------------------------------

    @Test
    void qa01_chunkBoundariesAndColumnFidelity() throws Exception {
        int[] sizes = {0, 1, 49, 50, 51, 200};
        int[] expectedChunks = {0, 1, 1, 1, 2, 4};

        for (int s = 0; s < sizes.length; s++) {
            final int n = sizes[s];
            final int expectedChunkCount = expectedChunks[s];
            Path dbPath = tempDir.resolve("qa01_" + n + ".db");
            withDatabase(dbPath, db -> {
                CharacterRepository repo = new CharacterRepository(FIXED_CLOCK);
                List<CharacterData> updated = new ArrayList<>(n);

                TestDatabaseAccess.executeSync(db, conn -> {
                    for (int i = 0; i < n; i++) {
                        UUID uuid = UUID.nameUUIDFromBytes(("qa01-" + n + "-" + i).getBytes());
                        CharacterData base = CharacterData.createNew(uuid, "User" + i, Race.HUMAN, 1, CREATED_AT);
                        assertTrue(repo.insert(conn, base));

                        Race newRace = Race.values()[i % Race.values().length];
                        PlayerClass newClass = PlayerClass.values()[i % PlayerClass.values().length];
                        updated.add(new CharacterData(
                                uuid,
                                "Updated" + i,
                                newRace,
                                newClass,
                                5 + (i % 20),
                                1234L + i,
                                2 + (i % 5),
                                999L + i,
                                (i % 2 == 0) ? "guild-" + i : null,
                                i % 3 == 0,
                                CREATED_AT,
                                CREATED_AT + 10L
                        ));
                    }
                    return null;
                });

                AtomicInteger executeBatchCalls = new AtomicInteger();
                BatchUpdateResult result = TestDatabaseAccess.executeSync(db, conn -> {
                    Connection countingConn = wrapCountingExecuteBatch(conn, executeBatchCalls);
                    return repo.updateBatch(countingConn, updated);
                });

                assertEquals(expectedChunkCount, executeBatchCalls.get(), "Chunk count mismatch for N=" + n);
                assertEquals(n, result.committedCount());
                assertEquals(n, result.committedSnapshots().size());
                assertTrue(result.failures().isEmpty());

                TestDatabaseAccess.executeSync(db, conn -> {
                    for (CharacterData expected : updated) {
                        CharacterData actual = repo.findByUuid(conn, expected.getUuid()).orElseThrow();
                        assertEquals(expected.getUsername(), actual.getUsername());
                        assertEquals(expected.getRace(), actual.getRace());
                        assertEquals(expected.getPlayerClass(), actual.getPlayerClass());
                        assertEquals(expected.getLevel(), actual.getLevel());
                        assertEquals(expected.getXp(), actual.getXp());
                        assertEquals(expected.getCurrentFloor(), actual.getCurrentFloor());
                        assertEquals(expected.getGold(), actual.getGold());
                        assertEquals(expected.getGuildId(), actual.getGuildId());
                        assertEquals(expected.isTutorialCompleted(), actual.isTutorialCompleted());
                        assertEquals(CREATED_AT, actual.getCreatedAt());
                        assertEquals(FIXED_NOW, actual.getUpdatedAt());
                    }
                    return null;
                });
            });
        }
    }

    @Test
    void qa01_invalidChunkSizeThrows() throws Exception {
        Path dbPath = tempDir.resolve("qa01_invalid_chunk.db");
        withDatabase(dbPath, db -> {
            CharacterRepository repo = new CharacterRepository(FIXED_CLOCK);
            TestDatabaseAccess.executeSync(db, conn -> {
                assertThrows(IllegalArgumentException.class, () -> repo.updateBatch(conn, List.of(), 0));
                assertThrows(IllegalArgumentException.class, () -> repo.updateBatch(conn, List.of(), -5));
                return null;
            });
        });
    }

    // -------------------------------------------------------------------------
    // WP03-QA-02: int[] count verification (0, SUCCESS_NO_INFO, EXECUTE_FAILED)
    // -------------------------------------------------------------------------

    @Test
    void qa02_missingRowTriggersFallbackAndReturnsMissingRowFailure() throws Exception {
        Path dbPath = tempDir.resolve("qa02_missing.db");
        withDatabase(dbPath, db -> {
            CharacterRepository repo = new CharacterRepository(FIXED_CLOCK);
            CharacterData row1 = createSample("qa02-1", "Alpha", 10);
            CharacterData missing = createSample("qa02-missing", "Ghost", 99);
            CharacterData row2 = createSample("qa02-2", "Beta", 20);

            TestDatabaseAccess.executeSync(db, conn -> {
                assertTrue(repo.insert(conn, row1));
                assertTrue(repo.insert(conn, row2));
                return null;
            });

            CharacterData row1Updated = withLevelAndName(row1, "AlphaPrime", 11);
            CharacterData row2Updated = withLevelAndName(row2, "BetaPrime", 21);

            BatchUpdateResult result = TestDatabaseAccess.executeSync(db, conn ->
                    repo.updateBatch(conn, List.of(row1Updated, missing, row2Updated)));

            assertEquals(2, result.committedCount());
            assertEquals(List.of(row1Updated, row2Updated), result.committedSnapshots());
            assertEquals(1, result.failures().size());
            BatchFailure failure = result.failures().get(0);
            assertEquals(missing.getUuid(), failure.snapshot().getUuid());
            assertEquals(BatchFailure.Reason.MISSING_ROW, failure.reason());
            assertNull(failure.error());

            TestDatabaseAccess.executeSync(db, conn -> {
                assertEquals("AlphaPrime", repo.findByUuid(conn, row1.getUuid()).orElseThrow().getUsername());
                assertEquals("BetaPrime", repo.findByUuid(conn, row2.getUuid()).orElseThrow().getUsername());
                return null;
            });
        });
    }

    @Test
    void qa02_statementSuccessNoInfoAcceptedAndExecuteFailedTriggersFallback() throws Exception {
        CharacterRepository repo = new CharacterRepository(FIXED_CLOCK);
        CharacterData a = createSample("qa02-proxy-a", "One", 1);
        CharacterData b = createSample("qa02-proxy-b", "Two", 2);

        // 1) SUCCESS_NO_INFO -> committed without rollback or fallback
        AtomicBoolean rolledBackSuccessCase = new AtomicBoolean(false);
        Connection successConn = mockBatchConnection(
                new int[]{Statement.SUCCESS_NO_INFO, Statement.SUCCESS_NO_INFO},
                rolledBackSuccessCase,
                1
        );
        BatchUpdateResult okResult = repo.updateBatch(successConn, List.of(a, b));
        assertFalse(rolledBackSuccessCase.get());
        assertEquals(2, okResult.committedCount());
        assertTrue(okResult.failures().isEmpty());

        // 2) EXECUTE_FAILED -> rollback + fallback; simulate row B throwing SQLException on per-row retry
        AtomicBoolean rolledBackFailCase = new AtomicBoolean(false);
        Connection failConn = mockBatchConnectionWithFallbackFailure(
                new int[]{1, Statement.EXECUTE_FAILED},
                rolledBackFailCase
        );
        BatchUpdateResult failResult = repo.updateBatch(failConn, List.of(a, b));
        assertTrue(rolledBackFailCase.get());
        assertEquals(1, failResult.committedCount());
        assertEquals(List.of(a), failResult.committedSnapshots());
        assertEquals(1, failResult.failures().size());
        assertEquals(b, failResult.failures().get(0).snapshot());
        assertEquals(BatchFailure.Reason.SQL_ERROR, failResult.failures().get(0).reason());
        assertNotNull(failResult.failures().get(0).error());
    }

    // -------------------------------------------------------------------------
    // WP03-QA-03: Mid-chunk SQL trigger rollback & autoCommit restoration
    // -------------------------------------------------------------------------

    @Test
    void qa03_midChunkSqlTriggerRollsBackAndRestoresAutoCommitTrue() throws Exception {
        verifyTriggerRollbackAndAutoCommitRestoration("qa03_autocommit_true.db", true);
    }

    @Test
    void qa03_midChunkSqlTriggerRollsBackAndRestoresAutoCommitFalse() throws Exception {
        verifyTriggerRollbackAndAutoCommitRestoration("qa03_autocommit_false.db", false);
    }

    private void verifyTriggerRollbackAndAutoCommitRestoration(String dbName, boolean initialAutoCommit)
            throws Exception {
        Path dbPath = tempDir.resolve(dbName);
        withDatabase(dbPath, db -> {
            CharacterRepository repo = new CharacterRepository(FIXED_CLOCK);
            List<CharacterData> rows = new ArrayList<>();
            for (int i = 0; i < 5; i++) {
                rows.add(createSample(dbName + "-" + i, "Player" + i, i + 1));
            }
            CharacterData failingRow = rows.get(2);

            TestDatabaseAccess.executeSync(db, conn -> {
                for (CharacterData row : rows) {
                    assertTrue(repo.insert(conn, row));
                }
                try (Statement stmt = conn.createStatement()) {
                    stmt.execute("""
                            CREATE TRIGGER trg_fail_row3
                            BEFORE UPDATE ON players
                            WHEN NEW.uuid = '%s'
                            BEGIN
                                SELECT RAISE(ABORT, 'injected_fail');
                            END;
                            """.formatted(failingRow.getUuid()));
                }
                return null;
            });

            List<CharacterData> updates = new ArrayList<>();
            for (int i = 0; i < 5; i++) {
                updates.add(withLevelAndName(rows.get(i), "NewName" + i, 50 + i));
            }

            TestDatabaseAccess.executeSync(db, conn -> {
                boolean originalAutoCommit = conn.getAutoCommit();
                conn.setAutoCommit(initialAutoCommit);
                try {
                    BatchUpdateResult result = repo.updateBatch(conn, updates);

                    assertEquals(initialAutoCommit, conn.getAutoCommit(),
                            "autoCommit must be restored to prevAutoCommit in finally");
                    assertEquals(4, result.committedCount());
                    assertEquals(1, result.failures().size());
                    assertEquals(failingRow.getUuid(), result.failures().get(0).snapshot().getUuid());
                    assertEquals(BatchFailure.Reason.SQL_ERROR, result.failures().get(0).reason());

                    // Verify a subsequent statement on the same connection works normally
                    CharacterData row0Followup = withLevelAndName(rows.get(0), "AfterRecovery", 77);
                    assertTrue(repo.update(conn, row0Followup));
                    if (!initialAutoCommit) {
                        conn.commit();
                    }
                    assertEquals("AfterRecovery", repo.findByUuid(conn, rows.get(0).getUuid()).orElseThrow().getUsername());
                } finally {
                    conn.setAutoCommit(originalAutoCommit);
                }
                return null;
            });
        });
    }

    // -------------------------------------------------------------------------
    // WP03-QA-04: WP01-T36 partial salvage semantics & all-fail handling
    // -------------------------------------------------------------------------

    @Test
    void qa04_wp01T36PartialSalvageSemantics() throws Exception {
        Path dbPath = tempDir.resolve("qa04_t36.db");
        withDatabase(dbPath, db -> {
            CharacterRepository repo = new CharacterRepository(FIXED_CLOCK);
            CharacterData a = createSample("qa04-a", "AliceOld", 2);
            CharacterData b = createSample("qa04-b", "BobOld", 3);
            CharacterData c = createSample("qa04-c", "CharlieOld", 4);

            TestDatabaseAccess.executeSync(db, conn -> {
                assertTrue(repo.insert(conn, a));
                assertTrue(repo.insert(conn, b));
                assertTrue(repo.insert(conn, c));
                try (Statement stmt = conn.createStatement()) {
                    stmt.execute("""
                            CREATE TRIGGER trg_block_charlie
                            BEFORE UPDATE ON players
                            WHEN NEW.uuid = '%s'
                            BEGIN
                                SELECT RAISE(ABORT, 't36_blocked_c');
                            END;
                            """.formatted(c.getUuid()));
                }
                return null;
            });

            CharacterData aNew = withLevelAndName(a, "AliceNew", 12);
            CharacterData bNew = withLevelAndName(b, "BobNew", 13);
            CharacterData cNew = withLevelAndName(c, "CharlieNew", 14);

            BatchUpdateResult result = TestDatabaseAccess.executeSync(db, conn ->
                    repo.updateBatch(conn, List.of(aNew, bNew, cNew)));

            assertEquals(2, result.committedCount());
            assertEquals(List.of(aNew, bNew), result.committedSnapshots());
            assertEquals(1, result.failures().size());
            assertEquals(cNew, result.failures().get(0).snapshot());
            assertEquals(BatchFailure.Reason.SQL_ERROR, result.failures().get(0).reason());

            TestDatabaseAccess.executeSync(db, conn -> {
                assertEquals("AliceNew", repo.findByUuid(conn, a.getUuid()).orElseThrow().getUsername());
                assertEquals("BobNew", repo.findByUuid(conn, b.getUuid()).orElseThrow().getUsername());
                assertEquals("CharlieOld", repo.findByUuid(conn, c.getUuid()).orElseThrow().getUsername());
                return null;
            });
        });
    }

    @Test
    void qa04_allRowsMissingReturnsZeroCommittedWithoutThrowing() throws Exception {
        Path dbPath = tempDir.resolve("qa04_all_missing.db");
        withDatabase(dbPath, db -> {
            CharacterRepository repo = new CharacterRepository(FIXED_CLOCK);
            CharacterData m1 = createSample("qa04-m1", "Missing1", 1);
            CharacterData m2 = createSample("qa04-m2", "Missing2", 2);

            BatchUpdateResult result = TestDatabaseAccess.executeSync(db, conn ->
                    repo.updateBatch(conn, List.of(m1, m2)));

            assertEquals(0, result.committedCount());
            assertTrue(result.committedSnapshots().isEmpty());
            assertEquals(2, result.failures().size());
            assertEquals(BatchFailure.Reason.MISSING_ROW, result.failures().get(0).reason());
            assertEquals(BatchFailure.Reason.MISSING_ROW, result.failures().get(1).reason());
        });
    }

    // -------------------------------------------------------------------------
    // Helpers
    // -------------------------------------------------------------------------

    @FunctionalInterface
    private interface DatabaseConsumer {
        void accept(DatabaseManager db) throws Exception;
    }

    private static void withDatabase(Path dbPath, DatabaseConsumer body) throws Exception {
        DatabaseManager db = new DatabaseManager(dbPath.toFile(), Logger.getLogger("wp03-qa-test"));
        db.initialize();
        try {
            body.accept(db);
        } finally {
            db.shutdown();
        }
    }

    private static CharacterData createSample(String key, String username, int level) {
        UUID uuid = UUID.nameUUIDFromBytes(key.getBytes());
        return new CharacterData(
                uuid,
                username,
                Race.HUMAN,
                PlayerClass.VANGUARD,
                level,
                level * 100L,
                1,
                50L,
                null,
                false,
                CREATED_AT,
                CREATED_AT
        );
    }

    private static CharacterData withLevelAndName(CharacterData base, String username, int level) {
        return new CharacterData(
                base.getUuid(),
                username,
                base.getRace(),
                base.getPlayerClass(),
                level,
                level * 250L,
                base.getCurrentFloor(),
                base.getGold(),
                base.getGuildId(),
                base.isTutorialCompleted(),
                base.getCreatedAt(),
                base.getUpdatedAt()
        );
    }

    private static Connection wrapCountingExecuteBatch(Connection delegate, AtomicInteger executeBatchCalls) {
        return (Connection) Proxy.newProxyInstance(
                Connection.class.getClassLoader(),
                new Class<?>[]{Connection.class},
                (proxy, method, args) -> {
                    Object res = method.invoke(delegate, args);
                    if ("prepareStatement".equals(method.getName()) && res instanceof PreparedStatement ps) {
                        return Proxy.newProxyInstance(
                                PreparedStatement.class.getClassLoader(),
                                new Class<?>[]{PreparedStatement.class},
                                (psProxy, psMethod, psArgs) -> {
                                    if ("executeBatch".equals(psMethod.getName())) {
                                        executeBatchCalls.incrementAndGet();
                                    }
                                    return psMethod.invoke(ps, psArgs);
                                }
                        );
                    }
                    return res;
                }
        );
    }

    private static Connection mockBatchConnection(
            int[] batchCounts,
            AtomicBoolean rolledBack,
            int fallbackExecuteUpdateResult
    ) {
        AtomicBoolean autoCommit = new AtomicBoolean(true);
        AtomicInteger executeUpdateCalls = new AtomicInteger(0);
        return (Connection) Proxy.newProxyInstance(
                Connection.class.getClassLoader(),
                new Class<?>[]{Connection.class},
                (proxy, method, args) -> switch (method.getName()) {
                    case "getAutoCommit" -> autoCommit.get();
                    case "setAutoCommit" -> {
                        autoCommit.set((Boolean) args[0]);
                        yield null;
                    }
                    case "commit" -> null;
                    case "rollback" -> {
                        rolledBack.set(true);
                        yield null;
                    }
                    case "prepareStatement" -> mockPreparedStatement(
                            batchCounts,
                            fallbackExecuteUpdateResult,
                            executeUpdateCalls,
                            Integer.MAX_VALUE
                    );
                    default -> defaultReturn(method.getReturnType());
                }
        );
    }

    private static Connection mockBatchConnectionWithFallbackFailure(
            int[] batchCounts,
            AtomicBoolean rolledBack
    ) {
        AtomicBoolean autoCommit = new AtomicBoolean(true);
        AtomicInteger executeUpdateCalls = new AtomicInteger(0);
        return (Connection) Proxy.newProxyInstance(
                Connection.class.getClassLoader(),
                new Class<?>[]{Connection.class},
                (proxy, method, args) -> switch (method.getName()) {
                    case "getAutoCommit" -> autoCommit.get();
                    case "setAutoCommit" -> {
                        autoCommit.set((Boolean) args[0]);
                        yield null;
                    }
                    case "commit" -> null;
                    case "rollback" -> {
                        rolledBack.set(true);
                        yield null;
                    }
                    case "prepareStatement" -> mockPreparedStatement(
                            batchCounts,
                            1,
                            executeUpdateCalls,
                            2
                    );
                    default -> defaultReturn(method.getReturnType());
                }
        );
    }

    private static PreparedStatement mockPreparedStatement(
            int[] batchCounts,
            int executeUpdateResult,
            AtomicInteger executeUpdateCalls,
            int failOnExecuteUpdateCall
    ) {
        return (PreparedStatement) Proxy.newProxyInstance(
                PreparedStatement.class.getClassLoader(),
                new Class<?>[]{PreparedStatement.class},
                (proxy, method, args) -> switch (method.getName()) {
                    case "executeBatch" -> batchCounts;
                    case "executeUpdate" -> {
                        if (executeUpdateCalls.incrementAndGet() >= failOnExecuteUpdateCall) {
                            throw new SQLException("Simulated row failure on fallback");
                        }
                        yield executeUpdateResult;
                    }
                    case "close" -> null;
                    default -> defaultReturn(method.getReturnType());
                }
        );
    }

    private static Object defaultReturn(Class<?> returnType) {
        if (returnType == boolean.class) {
            return false;
        }
        if (returnType == int.class) {
            return 0;
        }
        if (returnType == long.class) {
            return 0L;
        }
        return null;
    }
}

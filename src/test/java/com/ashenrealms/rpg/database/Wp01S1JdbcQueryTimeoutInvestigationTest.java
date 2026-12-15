package com.ashenrealms.rpg.database;

import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.nio.file.Path;
import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.SQLTimeoutException;
import java.sql.Statement;
import java.util.Locale;

import static org.junit.jupiter.api.Assertions.*;

class Wp01S1JdbcQueryTimeoutInvestigationTest {
    @TempDir Path temp;

    private static org.sqlite.JDBC localDriver;

    @BeforeAll
    static void ensureDriverRegistered() throws ClassNotFoundException, SQLException {
        Class.forName("org.sqlite.JDBC");
        if (DriverManager.drivers().noneMatch(org.sqlite.JDBC.class::isInstance)) {
            localDriver = new org.sqlite.JDBC();
            DriverManager.registerDriver(localDriver);
        }
    }

    @AfterAll
    static void releaseLocalDriver() throws SQLException {
        if (localDriver != null) DriverManager.deregisterDriver(localDriver);
    }

    private Connection open(String file) throws SQLException {
        return DriverManager.getConnection("jdbc:sqlite:" + temp.resolve(file));
    }

    private static long scalar(Statement s, String sql) throws SQLException {
        try (ResultSet rows = s.executeQuery(sql)) {
            assertTrue(rows.next());
            return rows.getLong(1);
        }
    }

    private record Measurement(long nanos, SQLException error) {
        double ms() { return nanos / 1_000_000.0; }
    }

    @FunctionalInterface
    private interface SqlCall { void execute() throws SQLException; }

    private static Measurement measure(String id, SqlCall call) {
        SQLException error = null;
        long start = System.nanoTime();
        try {
            call.execute();
        } catch (SQLException ex) {
            error = ex;
        }
        long nanos = System.nanoTime() - start;
        Measurement result = new Measurement(nanos, error);
        System.out.printf(Locale.ROOT, "%s elapsedMs=%.3f exception=%s message=%s%n",
                id, result.ms(), error == null ? "NONE" : error.getClass().getName(),
                error == null ? "NONE" : error.getMessage());
        return result;
    }

    private static void assertBusyTimeout(Measurement m) {
        assertNotNull(m.error(), "Conflicting write succeeded while lock held");
        assertTrue(m.error() instanceof SQLTimeoutException || m.error().getErrorCode() == 5,
                () -> "Unexpected SQL error: " + m.error());
    }

    @Test
    void t20CpuBoundSelectCompletesDespiteQueryTimeout() throws SQLException {
        try (Connection c = open("cpu.db"); Statement s = c.createStatement()) {
            s.setQueryTimeout(1);
            // Aggregate forces SQLite to finish the finite workload before yielding the first row.
            Measurement m = measure("T20-1", () -> {
                long sum = scalar(s, "WITH RECURSIVE n(x) AS (VALUES(1) UNION ALL "
                        + "SELECT x+1 FROM n WHERE x<30000000) SELECT sum(x) FROM n");
                assertEquals(450000015000000L, sum);
            });
            assertNull(m.error(), "sqlite-jdbc 3.49.1.0 completed this CPU-bound workload");
            assertTrue(m.ms() > 1000, "Workload must outlast the configured timeout to characterize it");
        }
    }

    // Keep the first write in a real file. An independent writer blocks only the second file.
    private void rolledBackTransaction(String id, Connection c) throws SQLException {
        try (Connection blocker = open("locked.db"); Statement lock = blocker.createStatement();
             Statement s = c.createStatement();
             PreparedStatement attach = c.prepareStatement("ATTACH DATABASE ? AS locked")) {
            s.execute("CREATE TABLE probe(v INTEGER)");
            lock.execute("CREATE TABLE probe(v INTEGER)");
            attach.setString(1, temp.resolve("locked.db").toString());
            attach.execute();
            lock.execute("BEGIN IMMEDIATE");
            try {
                c.setAutoCommit(false);
                assertEquals(1, s.executeUpdate("INSERT INTO main.probe VALUES(1)"));
                s.setQueryTimeout(1);
                Measurement m = measure(id, () -> s.executeUpdate("INSERT INTO locked.probe VALUES(2)"));
                c.rollback();
                assertBusyTimeout(m);
                assertTrue(m.ms() >= 800, "Expected a busy wait before failure");
                assertEquals(0, scalar(s, "SELECT count(*) FROM main.probe"));
                assertEquals(0, scalar(lock, "SELECT count(*) FROM probe"));
                try (Connection reader = open("txn.db"); Statement verify = reader.createStatement()) {
                    assertEquals(0, scalar(verify, "SELECT count(*) FROM probe"));
                }
                System.out.println(id + " rollback=OK partialRows=0");
            } finally {
                lock.execute("ROLLBACK");
            }
        }
    }

    @Test
    void t21TransactionRollback() throws SQLException {
        try (Connection c = open("txn.db")) {
            rolledBackTransaction("T21-1", c);
        }
    }

    @Test
    void t22SameConnectionAfterRollback() throws SQLException {
        try (Connection c = open("txn.db")) {
            rolledBackTransaction("T22-1", c);
            assertFalse(c.isClosed());
            c.setAutoCommit(true);
            assertTrue(c.getAutoCommit());
            try (Statement s = c.createStatement()) {
                assertEquals(1, scalar(s, "SELECT 1"));
                assertEquals(1, s.executeUpdate("INSERT INTO main.probe VALUES(42)"));
                assertEquals(42, scalar(s, "SELECT v FROM main.probe"));
            }
            System.out.println("T22-1 closed=false autoCommit=true select=1 readBack=42 REUSABLE");
        }
    }

    private static void configureWal(Statement s) throws SQLException {
        s.execute("PRAGMA foreign_keys=ON");
        try (ResultSet r = s.executeQuery("PRAGMA journal_mode=WAL")) {
            assertTrue(r.next());
            assertEquals("wal", r.getString(1));
        }
        s.execute("PRAGMA synchronous=NORMAL");
        s.execute("PRAGMA busy_timeout=5000");
        assertEquals(1, scalar(s, "PRAGMA synchronous"));
        assertEquals(1, scalar(s, "PRAGMA foreign_keys"));
        assertEquals(5000, scalar(s, "PRAGMA busy_timeout"));
    }

    @Test
    void t25WriterLockTimeoutPrecedence() throws SQLException {
        try (Connection a = open("wal.db"); Connection b = open("wal.db");
             Statement lock = a.createStatement(); Statement write = b.createStatement();
             Statement inspect = b.createStatement()) {
            configureWal(lock);
            configureWal(write);
            lock.execute("CREATE TABLE probe(v INTEGER)");
            lock.execute("BEGIN IMMEDIATE");
            try {
                String insert = "INSERT INTO probe VALUES(1)";
                Measurement control = measure("T25-control", () -> write.executeUpdate(insert));
                assertBusyTimeout(control);
                assertTrue(control.ms() >= 4500);
                write.setQueryTimeout(1);
                Measurement m = measure("T25-1", () -> write.executeUpdate(insert));
                assertBusyTimeout(m);
                System.out.println("T25-1 busy_timeout_after=" + scalar(inspect, "PRAGMA busy_timeout"));
                assertTrue((m.ms() >= 800 && m.ms() <= 1500)
                        || (m.ms() >= 4500 && m.ms() <= control.ms() + 1000),
                        "Inconclusive lock wait: " + m.ms());
                assertEquals(0, scalar(lock, "SELECT count(*) FROM probe"));
            } finally {
                lock.execute("ROLLBACK");
            }
        }
    }
}

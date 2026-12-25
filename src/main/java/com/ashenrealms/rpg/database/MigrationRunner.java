package com.ashenrealms.rpg.database;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import java.time.Instant;
import java.util.Comparator;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.logging.Logger;

/**
 * Applies pending {@link DatabaseMigration} steps and tracks applied schema versions.
 */
public final class MigrationRunner {

    private final List<DatabaseMigration> migrations;
    private final Logger logger;

    public MigrationRunner(List<DatabaseMigration> migrations, Logger logger) {
        this.migrations = migrations.stream()
                .sorted(Comparator.comparingInt(DatabaseMigration::getVersion))
                .toList();
        this.logger = logger;
    }

    /**
     * Ensures {@code schema_migrations} exists and applies any pending migrations in order.
     *
     * @param connection active JDBC connection
     * @throws SQLException if migration tracking or execution fails
     */
    public void runPendingMigrations(Connection connection) throws SQLException {
        if (!connection.getAutoCommit() && migrations.stream().anyMatch(V4CharacterIdentityMigration.class::isInstance))
            throw new SQLException("V4 migration requires an independent boundary");
        ensureSchemaMigrationsTable(connection);
        Set<Integer> appliedVersions = loadAppliedVersions(connection);

        for (DatabaseMigration migration : migrations) {
            if (appliedVersions.contains(migration.getVersion())) {
                continue;
            }

            boolean previousAutoCommit = connection.getAutoCommit();
            connection.setAutoCommit(false);
            try {
                migration.migrate(connection);
                recordAppliedVersion(connection, migration);
                connection.commit();
                if (logger != null) {
                    logger.info("Applied database migration v" + migration.getVersion()
                            + ": " + migration.getDescription());
                }
            } catch (SQLException | RuntimeException | Error ex) {
                try {
                    connection.rollback();
                } catch (SQLException rollbackEx) {
                    ex.addSuppressed(rollbackEx);
                    // Do not restore autocommit on an indeterminate transaction.
                    try { connection.close(); } catch (SQLException close) { ex.addSuppressed(close); }
                }
                throw ex;
            } finally {
                if (!connection.isClosed()) connection.setAutoCommit(previousAutoCommit);
            }
        }
    }

    /**
     * Returns the highest applied migration version, or {@code 0} if none.
     *
     * @param connection active JDBC connection
     * @return current schema version
     * @throws SQLException if query fails
     */
    public int getCurrentVersion(Connection connection) throws SQLException {
        ensureSchemaMigrationsTable(connection);
        try (PreparedStatement stmt = connection.prepareStatement(
                "SELECT COALESCE(MAX(version), 0) FROM schema_migrations");
             ResultSet rs = stmt.executeQuery()) {
            return rs.next() ? rs.getInt(1) : 0;
        }
    }

    private void ensureSchemaMigrationsTable(Connection connection) throws SQLException {
        try (Statement stmt = connection.createStatement()) {
            stmt.execute("""
                    CREATE TABLE IF NOT EXISTS schema_migrations (
                        version INTEGER PRIMARY KEY NOT NULL,
                        description TEXT NOT NULL,
                        applied_at INTEGER NOT NULL
                    )
                    """);
        }
    }

    private Set<Integer> loadAppliedVersions(Connection connection) throws SQLException {
        Set<Integer> versions = new HashSet<>();
        try (PreparedStatement stmt = connection.prepareStatement("SELECT version FROM schema_migrations");
             ResultSet rs = stmt.executeQuery()) {
            while (rs.next()) {
                versions.add(rs.getInt("version"));
            }
        }
        return versions;
    }

    private void recordAppliedVersion(Connection connection, DatabaseMigration migration) throws SQLException {
        try (PreparedStatement stmt = connection.prepareStatement(
                "INSERT INTO schema_migrations (version, description, applied_at) VALUES (?, ?, ?)")) {
            stmt.setInt(1, migration.getVersion());
            stmt.setString(2, migration.getDescription());
            stmt.setLong(3, Instant.now().toEpochMilli());
            if (stmt.executeUpdate()!=1) throw new SQLException("Migration marker not written");
        }
    }
}

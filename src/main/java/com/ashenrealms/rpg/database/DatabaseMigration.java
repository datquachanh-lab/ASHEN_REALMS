package com.ashenrealms.rpg.database;

import java.sql.Connection;
import java.sql.SQLException;

/**
 * Contract for versioned SQLite schema migrations.
 */
public interface DatabaseMigration {

    /**
     * Strictly increasing positive version number for this migration.
     *
     * @return migration version
     */
    int getVersion();

    /**
     * Human-readable summary stored in {@code schema_migrations}.
     *
     * @return migration description
     */
    String getDescription();

    /**
     * Executes schema DDL/DML within a caller-managed transaction.
     *
     * @param connection active JDBC connection
     * @throws SQLException if any SQL statement fails
     */
    void migrate(Connection connection) throws SQLException;
}

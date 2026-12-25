package com.ashenrealms.rpg.database;

import java.sql.Connection;
import java.sql.SQLException;
import java.sql.Statement;

/**
 * Schema v2 migration adding the {@code character_resources} table to persist current
 * HP, MP, STA, and Poise values across logout and server restart (Option A).
 *
 * <p>Uses {@code CREATE TABLE IF NOT EXISTS} so existing Milestone 1 tables and data remain untouched.
 */
public final class V2CharacterResourcesMigration implements DatabaseMigration {

    @Override
    public int getVersion() {
        return 2;
    }

    @Override
    public String getDescription() {
        return "Add character_resources table for persistent current HP, MP, STA, and Poise";
    }

    @Override
    public void migrate(Connection connection) throws SQLException {
        try (Statement stmt = connection.createStatement()) {
            stmt.execute("""
                    CREATE TABLE IF NOT EXISTS character_resources (
                        uuid TEXT PRIMARY KEY NOT NULL,
                        current_hp REAL NOT NULL,
                        current_mp REAL NOT NULL,
                        current_sta REAL NOT NULL,
                        current_poise REAL NOT NULL,
                        updated_at INTEGER NOT NULL,
                        FOREIGN KEY (uuid) REFERENCES players(uuid) ON DELETE CASCADE
                    )
                    """);
        }
    }
}

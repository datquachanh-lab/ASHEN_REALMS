package com.ashenrealms.rpg.database;

import java.sql.Connection;
import java.sql.SQLException;
import java.sql.Statement;

/**
 * Initial SQLite schema aligned with MASTER_BLUEPRINT.md (Phần VII. Database Design).
 *
 * <p>Uses {@code CREATE TABLE IF NOT EXISTS} so existing player or server data is never overwritten.
 */
public final class V1InitialSchemaMigration implements DatabaseMigration {

    @Override
    public int getVersion() {
        return 1;
    }

    @Override
    public String getDescription() {
        return "Initial schema: players, player_floors, item_instances, auction_listings";
    }

    @Override
    public void migrate(Connection connection) throws SQLException {
        try (Statement stmt = connection.createStatement()) {
            stmt.execute("""
                    CREATE TABLE IF NOT EXISTS players (
                        uuid TEXT PRIMARY KEY NOT NULL,
                        username TEXT NOT NULL,
                        race TEXT,
                        player_class TEXT,
                        level INTEGER NOT NULL DEFAULT 1,
                        xp INTEGER NOT NULL DEFAULT 0,
                        current_floor INTEGER NOT NULL DEFAULT 1,
                        gold INTEGER NOT NULL DEFAULT 0,
                        guild_id TEXT,
                        tutorial_completed INTEGER NOT NULL DEFAULT 0,
                        created_at INTEGER NOT NULL,
                        updated_at INTEGER NOT NULL
                    )
                    """);

            stmt.execute("""
                    CREATE TABLE IF NOT EXISTS player_floors (
                        uuid TEXT PRIMARY KEY NOT NULL,
                        unlocked_floors TEXT NOT NULL DEFAULT '[1]',
                        obtained_seals TEXT NOT NULL DEFAULT '[]',
                        completed_quests TEXT NOT NULL DEFAULT '[]',
                        faction_rep TEXT NOT NULL DEFAULT '{}',
                        FOREIGN KEY (uuid) REFERENCES players(uuid) ON DELETE CASCADE
                    )
                    """);

            stmt.execute("""
                    CREATE TABLE IF NOT EXISTS item_instances (
                        instance_id TEXT PRIMARY KEY NOT NULL,
                        owner_uuid TEXT NOT NULL,
                        template_id TEXT NOT NULL,
                        rarity TEXT NOT NULL,
                        enhancement_level INTEGER NOT NULL DEFAULT 0,
                        unlocked_sockets INTEGER NOT NULL DEFAULT 0,
                        broken_sockets INTEGER NOT NULL DEFAULT 0,
                        socketed_runes TEXT NOT NULL DEFAULT '[]'
                    )
                    """);

            stmt.execute("""
                    CREATE TABLE IF NOT EXISTS auction_listings (
                        listing_id TEXT PRIMARY KEY NOT NULL,
                        seller_uuid TEXT NOT NULL,
                        item_instance_id TEXT NOT NULL,
                        price INTEGER NOT NULL,
                        created_at INTEGER NOT NULL
                    )
                    """);

            stmt.execute("CREATE INDEX IF NOT EXISTS idx_players_username ON players(username)");
            stmt.execute("CREATE INDEX IF NOT EXISTS idx_item_instances_owner ON item_instances(owner_uuid)");
            stmt.execute("CREATE INDEX IF NOT EXISTS idx_auction_seller ON auction_listings(seller_uuid)");
        }
    }
}

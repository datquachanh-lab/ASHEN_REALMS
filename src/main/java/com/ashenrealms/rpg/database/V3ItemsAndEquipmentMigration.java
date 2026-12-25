package com.ashenrealms.rpg.database;

import java.sql.Connection;
import java.sql.SQLException;
import java.sql.Statement;

/**
 * Schema v3 migration for Milestone 3 (M3-Q01 Option A).
 *
 * <p>Additively extends {@code item_instances} with {@code tier}, {@code durability},
 * {@code max_durability}, and {@code revision} while preserving legacy {@code enhancement_level}.
 * Also creates {@code player_equipment}, {@code item_tx_ledger}, {@code material_balances},
 * {@code pity_state}, and {@code durability_death_ledger}.
 */
public final class V3ItemsAndEquipmentMigration implements DatabaseMigration {

    @Override
    public int getVersion() {
        return 3;
    }

    @Override
    public String getDescription() {
        return "Add M3 item_instances columns and equipment, ledger, material, pity, and death-idempotency tables";
    }

    @Override
    public void migrate(Connection connection) throws SQLException {
        try (Statement stmt = connection.createStatement()) {
            stmt.execute("""
                    ALTER TABLE item_instances
                    ADD COLUMN tier INTEGER NOT NULL DEFAULT 1 CHECK(tier BETWEEN 1 AND 7)
                    """);

            stmt.execute("""
                    ALTER TABLE item_instances
                    ADD COLUMN durability INTEGER NOT NULL DEFAULT 100 CHECK(durability >= 0)
                    """);

            stmt.execute("""
                    ALTER TABLE item_instances
                    ADD COLUMN max_durability INTEGER NOT NULL DEFAULT 100 CHECK(max_durability >= 1)
                    """);

            stmt.execute("""
                    ALTER TABLE item_instances
                    ADD COLUMN revision INTEGER NOT NULL DEFAULT 0 CHECK(revision >= 0)
                    """);

            stmt.execute("""
                    CREATE TRIGGER IF NOT EXISTS trg_item_instances_durability_insert
                    BEFORE INSERT ON item_instances
                    WHEN NEW.durability > NEW.max_durability
                    BEGIN
                        SELECT RAISE(ABORT, 'durability must be <= max_durability');
                    END
                    """);

            stmt.execute("""
                    CREATE TRIGGER IF NOT EXISTS trg_item_instances_durability_update
                    BEFORE UPDATE OF durability, max_durability ON item_instances
                    WHEN NEW.durability > NEW.max_durability
                    BEGIN
                        SELECT RAISE(ABORT, 'durability must be <= max_durability');
                    END
                    """);

            stmt.execute("""
                    CREATE TABLE IF NOT EXISTS player_equipment (
                        owner_uuid TEXT NOT NULL,
                        slot TEXT NOT NULL,
                        instance_id TEXT NOT NULL UNIQUE,
                        equipped_at INTEGER NOT NULL,
                        PRIMARY KEY (owner_uuid, slot),
                        FOREIGN KEY (owner_uuid) REFERENCES players(uuid) ON DELETE CASCADE,
                        FOREIGN KEY (instance_id) REFERENCES item_instances(instance_id) ON DELETE CASCADE
                    )
                    """);

            stmt.execute("""
                    CREATE TABLE IF NOT EXISTS item_tx_ledger (
                        tx_id TEXT PRIMARY KEY NOT NULL,
                        owner_uuid TEXT NOT NULL,
                        action TEXT NOT NULL,
                        payload_json TEXT NOT NULL,
                        payload_hash TEXT NOT NULL,
                        state TEXT NOT NULL CHECK(state IN ('COMMITTED_PENDING_DELIVERY', 'DELIVERED', 'ROLLED_BACK')),
                        created_at INTEGER NOT NULL,
                        updated_at INTEGER NOT NULL
                    )
                    """);

            stmt.execute("""
                    CREATE TABLE IF NOT EXISTS material_balances (
                        owner_uuid TEXT NOT NULL,
                        material_id TEXT NOT NULL,
                        quantity INTEGER NOT NULL DEFAULT 0 CHECK(quantity >= 0),
                        updated_at INTEGER NOT NULL,
                        PRIMARY KEY (owner_uuid, material_id)
                    )
                    """);

            stmt.execute("""
                    CREATE TABLE IF NOT EXISTS pity_state (
                        owner_uuid TEXT NOT NULL,
                        target_tier INTEGER NOT NULL CHECK(target_tier BETWEEN 2 AND 7),
                        fail_count INTEGER NOT NULL DEFAULT 0 CHECK(fail_count >= 0),
                        updated_at INTEGER NOT NULL,
                        PRIMARY KEY (owner_uuid, target_tier)
                    )
                    """);

            stmt.execute("""
                    CREATE TABLE IF NOT EXISTS durability_death_ledger (
                        owner_uuid TEXT PRIMARY KEY NOT NULL,
                        last_death_id INTEGER NOT NULL DEFAULT 0 CHECK(last_death_id >= 0),
                        updated_at INTEGER NOT NULL
                    )
                    """);

            stmt.execute("CREATE INDEX IF NOT EXISTS idx_player_equipment_instance ON player_equipment(instance_id)");
            stmt.execute("CREATE INDEX IF NOT EXISTS idx_item_tx_ledger_owner_state ON item_tx_ledger(owner_uuid, state)");
        }
    }
}

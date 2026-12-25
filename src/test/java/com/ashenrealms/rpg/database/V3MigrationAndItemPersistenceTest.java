package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.items.DurabilityState;
import com.ashenrealms.rpg.items.EquipmentSlot;
import com.ashenrealms.rpg.items.ItemInstance;
import com.ashenrealms.rpg.items.Rarity;
import com.ashenrealms.rpg.items.SocketState;
import com.ashenrealms.rpg.items.Tier;
import com.ashenrealms.rpg.race.Race;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.io.File;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import java.time.Clock;
import java.time.Instant;
import java.time.ZoneOffset;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.logging.Logger;

import static org.junit.jupiter.api.Assertions.*;

class V3MigrationAndItemPersistenceTest {

    private static final Logger LOGGER = Logger.getLogger("V3MigrationTest");
    private static final Clock FIXED_CLOCK =
            Clock.fixed(Instant.parse("2026-12-06T00:00:00Z"), ZoneOffset.UTC);

    @TempDir
    java.nio.file.Path tempDir;

    @Test
    void m3Qa01MigratesV2ToV3PreservingLegacyEnhancementAndIntegrity() throws Exception {
        File dbFile = tempDir.resolve("m3_v2_to_v3.db").toFile();
        UUID playerUuid = UUID.randomUUID();
        UUID legacyItemId = UUID.randomUUID();

        // 1. Initialize V2 database and seed V1/V2 + legacy enhanced item_instances row
        DatabaseManager v2Manager = new DatabaseManager(
                dbFile,
                List.of(new V1InitialSchemaMigration(), new V2CharacterResourcesMigration()),
                LOGGER
        );
        v2Manager.initialize();
        try {
            TestDatabaseAccess.executeSync(v2Manager, conn -> {
                CharacterRepository charRepo = new CharacterRepository(FIXED_CLOCK);
                CharacterData player = new CharacterData(
                        playerUuid, "LegacyHero", Race.HUMAN, PlayerClass.VANGUARD,
                        10, 500L, 3, 1200L, null, true, 1000L, 1000L
                );
                assertTrue(charRepo.insert(conn, player));

                try (PreparedStatement stmt = conn.prepareStatement("""
                        INSERT INTO item_instances (
                            instance_id, owner_uuid, template_id, rarity,
                            enhancement_level, unlocked_sockets, broken_sockets, socketed_runes
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        """)) {
                    stmt.setString(1, legacyItemId.toString());
                    stmt.setString(2, playerUuid.toString());
                    stmt.setString(3, "wpn_vanguard_greatsword");
                    stmt.setString(4, "EPIC");
                    stmt.setInt(5, 7);
                    stmt.setInt(6, 2);
                    stmt.setInt(7, 1);
                    stmt.setString(8, "[\"rune_ruby\"]");
                    stmt.executeUpdate();
                }
                return null;
            });
        } finally {
            v2Manager.shutdown();
        }

        // 2. Reopen with m3Migrations() (includes V3)
        DatabaseManager v3Manager = new DatabaseManager(dbFile, DatabaseManager.m3Migrations(), LOGGER);
        v3Manager.initialize();
        try {
            TestDatabaseAccess.executeSync(v3Manager, conn -> {
                MigrationRunner runner = new MigrationRunner(DatabaseManager.m3Migrations(), LOGGER);
                assertEquals(3, runner.getCurrentVersion(conn));

                ItemInstanceRepository itemRepo = new ItemInstanceRepository();
                ItemInstance migrated = itemRepo.findById(conn, legacyItemId).orElseThrow();
                assertTrue(migrated.isLegacyEnhanced());
                assertEquals(7, migrated.enhancementLevel());
                assertEquals(Tier.T1, migrated.tier());
                assertEquals(100, migrated.durability().current());
                assertEquals(100, migrated.durability().max());
                assertEquals(0, migrated.revision());
                assertEquals(2, migrated.sockets().unlockedSockets());
                assertEquals(1, migrated.sockets().brokenSockets());
                assertEquals(List.of("rune_ruby"), migrated.sockets().socketedRunes());

                try (Statement stmt = conn.createStatement();
                     ResultSet rs = stmt.executeQuery("PRAGMA integrity_check")) {
                    assertTrue(rs.next());
                    assertEquals("ok", rs.getString(1));
                }
                return null;
            });
        } finally {
            v3Manager.shutdown();
        }
    }

    @Test
    void m3Qa01FailedMigrationRollsBackCleanly() throws Exception {
        File dbFile = tempDir.resolve("m3_rollback.db").toFile();
        DatabaseMigration failingV3 = new DatabaseMigration() {
            @Override
            public int getVersion() {
                return 3;
            }

            @Override
            public String getDescription() {
                return "Failing V3 simulation";
            }

            @Override
            public void migrate(Connection connection) throws SQLException {
                try (Statement stmt = connection.createStatement()) {
                    stmt.execute("CREATE TABLE temp_should_rollback (id INTEGER PRIMARY KEY)");
                    stmt.execute("INVALID SQL STATEMENT TO TRIGGER ROLLBACK");
                }
            }
        };

        DatabaseManager manager = new DatabaseManager(
                dbFile,
                List.of(new V1InitialSchemaMigration(), new V2CharacterResourcesMigration(), failingV3),
                LOGGER
        );
        assertThrows(SQLException.class, manager::initialize);
        manager.shutdown();

        DatabaseManager recoveryManager = new DatabaseManager(
                dbFile,
                List.of(new V1InitialSchemaMigration(), new V2CharacterResourcesMigration()),
                LOGGER
        );
        recoveryManager.initialize();
        try {
            TestDatabaseAccess.executeSync(recoveryManager, conn -> {
                MigrationRunner runner = new MigrationRunner(
                        List.of(new V1InitialSchemaMigration(), new V2CharacterResourcesMigration()), LOGGER);
                assertEquals(2, runner.getCurrentVersion(conn));
                try (PreparedStatement stmt = conn.prepareStatement(
                        "SELECT name FROM sqlite_master WHERE type='table' AND name='temp_should_rollback'");
                     ResultSet rs = stmt.executeQuery()) {
                    assertFalse(rs.next());
                }
                return null;
            });
        } finally {
            recoveryManager.shutdown();
        }
    }

    @Test
    void m3Qa02ConstraintsRepositoriesAndWp03BatchCoexistence() throws Exception {
        File dbFile = tempDir.resolve("m3_qa02.db").toFile();
        DatabaseManager manager = new DatabaseManager(dbFile, DatabaseManager.m3Migrations(), LOGGER);
        manager.initialize();

        UUID ownerA = UUID.randomUUID();
        UUID ownerB = UUID.randomUUID();
        UUID itemId = UUID.randomUUID();

        try {
            TestDatabaseAccess.executeSync(manager, conn -> {
                CharacterRepository charRepo = new CharacterRepository(FIXED_CLOCK);
                CharacterData playerA = new CharacterData(
                        ownerA, "PlayerA", Race.HIGH_ELF, PlayerClass.ARCANIST,
                        5, 100L, 2, 500L, null, true, 1000L, 1000L
                );
                CharacterData playerB = new CharacterData(
                        ownerB, "PlayerB", Race.DWARF, PlayerClass.WARDEN,
                        5, 100L, 2, 500L, null, true, 1000L, 1000L
                );
                assertTrue(charRepo.insert(conn, playerA));
                assertTrue(charRepo.insert(conn, playerB));

                // 1. SQLite constraint checks: tier 0/8, durability -1, durability > max_durability
                assertThrows(SQLException.class, () -> insertRawItem(conn, UUID.randomUUID(), ownerA, 0, 50, 100));
                assertThrows(SQLException.class, () -> insertRawItem(conn, UUID.randomUUID(), ownerA, 8, 50, 100));
                assertThrows(SQLException.class, () -> insertRawItem(conn, UUID.randomUUID(), ownerA, 1, -1, 100));
                assertThrows(SQLException.class, () -> insertRawItem(conn, UUID.randomUUID(), ownerA, 1, 101, 100));

                // 2. ItemInstanceRepository CRUD + optimistic revision locking
                ItemInstanceRepository itemRepo = new ItemInstanceRepository();
                ItemInstance created = new ItemInstance(
                        itemId, ownerA, "wpn_arcanist_staff", Rarity.LEGENDARY, Tier.T2,
                        new DurabilityState(90, 110), 0, 0, new SocketState(2, 0, List.of("rune_sapphire"))
                );
                itemRepo.insert(conn, created);

                ItemInstance loaded = itemRepo.findById(conn, itemId).orElseThrow();
                assertEquals(created, loaded);
                assertEquals(1, itemRepo.findByOwner(conn, ownerA).size());

                ItemInstance updated = loaded.withTier(Tier.T3).withNextRevision();
                assertTrue(itemRepo.updateWithRevision(conn, updated, 0));
                assertFalse(itemRepo.updateWithRevision(conn, updated.withNextRevision(), 0),
                        "Stale revision must fail optimistic update");

                // 3. EquipmentRepository ownership enforcement & slot uniqueness
                EquipmentRepository equipRepo = new EquipmentRepository(FIXED_CLOCK);
                assertThrows(IllegalArgumentException.class,
                        () -> equipRepo.equip(conn, ownerB, EquipmentSlot.WEAPON, itemId));
                equipRepo.equip(conn, ownerA, EquipmentSlot.WEAPON, itemId);
                assertEquals(Map.of(EquipmentSlot.WEAPON, itemId), equipRepo.findEquippedByOwner(conn, ownerA));
                assertTrue(equipRepo.unequip(conn, ownerA, EquipmentSlot.WEAPON));
                assertTrue(equipRepo.findEquippedSlot(conn, ownerA, EquipmentSlot.WEAPON).isEmpty());

                // 4. MaterialWalletRepository non-negative enforcement
                MaterialWalletRepository walletRepo = new MaterialWalletRepository(FIXED_CLOCK);
                walletRepo.credit(conn, ownerA, "mat_floor_01", 10);
                assertEquals(10L, walletRepo.getBalance(conn, ownerA, "mat_floor_01"));
                assertFalse(walletRepo.debit(conn, ownerA, "mat_floor_01", 11));
                assertTrue(walletRepo.debit(conn, ownerA, "mat_floor_01", 6));
                assertEquals(4L, walletRepo.getBalance(conn, ownerA, "mat_floor_01"));

                // 5. ItemTransactionLedger idempotency + payload mismatch rejection
                ItemTransactionLedger ledger = new ItemTransactionLedger(FIXED_CLOCK);
                UUID txId = UUID.randomUUID();
                assertTrue(ledger.recordPendingDelivery(conn, txId, ownerA, "CRAFT_T1", "{\"tpl\":\"staff\"}"));
                assertFalse(ledger.recordPendingDelivery(conn, txId, ownerA, "CRAFT_T1", "{\"tpl\":\"staff\"}"));
                assertThrows(IllegalStateException.class, () ->
                        ledger.recordPendingDelivery(conn, txId, ownerA, "CRAFT_T1", "{\"tpl\":\"tampered\"}"));
                assertEquals(1, ledger.findPendingByOwner(conn, ownerA).size());
                assertTrue(ledger.markDelivered(conn, txId));
                assertTrue(ledger.findPendingByOwner(conn, ownerA).isEmpty());

                // 6. PityRepository & DurabilityDeathLedger
                PityRepository pityRepo = new PityRepository(FIXED_CLOCK);
                assertThrows(IllegalArgumentException.class, () -> pityRepo.getFailCount(conn, ownerA, Tier.T1));
                assertEquals(1, pityRepo.incrementFailCount(conn, ownerA, Tier.T4));
                assertEquals(2, pityRepo.incrementFailCount(conn, ownerA, Tier.T4));
                pityRepo.resetFailCount(conn, ownerA, Tier.T4);
                assertEquals(0, pityRepo.getFailCount(conn, ownerA, Tier.T4));

                DurabilityDeathLedger deathLedger = new DurabilityDeathLedger(FIXED_CLOCK);
                assertTrue(deathLedger.tryClaimDeathId(conn, ownerA, 10L));
                assertFalse(deathLedger.tryClaimDeathId(conn, ownerA, 10L));
                assertFalse(deathLedger.tryClaimDeathId(conn, ownerA, 9L));
                assertTrue(deathLedger.tryClaimDeathId(conn, ownerA, 11L));
                assertEquals(11L, deathLedger.getLastDeathId(conn, ownerA));

                // 7. WP-03 CharacterRepository.updateBatch coexistence
                CharacterData updatedA = new CharacterData(
                        ownerA, "PlayerA", Race.HIGH_ELF, PlayerClass.ARCANIST,
                        6, 250L, 3, 950L, null, true, 1000L, 2000L
                );
                BatchUpdateResult batchResult = charRepo.updateBatch(conn, List.of(updatedA));
                assertEquals(1, batchResult.committedCount());
                assertTrue(batchResult.failures().isEmpty());
                assertEquals(950L, charRepo.findByUuid(conn, ownerA).orElseThrow().getGold());

                // 8. Delete item instance
                assertTrue(itemRepo.deleteById(conn, itemId));
                assertTrue(itemRepo.findById(conn, itemId).isEmpty());
                return null;
            });
        } finally {
            manager.shutdown();
        }
    }

    private static void insertRawItem(
            Connection conn,
            UUID instanceId,
            UUID ownerUuid,
            int tier,
            int durability,
            int maxDurability
    ) throws SQLException {
        try (PreparedStatement stmt = conn.prepareStatement("""
                INSERT INTO item_instances (
                    instance_id, owner_uuid, template_id, rarity,
                    enhancement_level, unlocked_sockets, broken_sockets, socketed_runes,
                    tier, durability, max_durability, revision
                ) VALUES (?, ?, 'wpn_test', 'COMMON', 0, 0, 0, '[]', ?, ?, ?, 0)
                """)) {
            stmt.setString(1, instanceId.toString());
            stmt.setString(2, ownerUuid.toString());
            stmt.setInt(3, tier);
            stmt.setInt(4, durability);
            stmt.setInt(5, maxDurability);
            stmt.executeUpdate();
        }
    }
}

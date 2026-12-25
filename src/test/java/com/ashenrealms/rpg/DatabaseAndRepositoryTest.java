package com.ashenrealms.rpg;

import com.ashenrealms.rpg.database.TestDatabaseAccess;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.database.CharacterRepository;
import com.ashenrealms.rpg.database.DatabaseManager;
import com.ashenrealms.rpg.database.DatabaseMigration;
import com.ashenrealms.rpg.database.V1InitialSchemaMigration;
import com.ashenrealms.rpg.race.Race;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.io.File;
import java.nio.file.Files;
import java.nio.file.Path;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import java.util.HashSet;
import java.util.List;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.CompletionException;
import java.util.logging.Logger;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * Integration tests against a real SQLite database file in a temporary directory.
 */
class DatabaseAndRepositoryTest {

    @TempDir
    Path tempDir;

    private DatabaseManager databaseManager;

    @AfterEach
    void tearDown() {
        if (databaseManager != null) {
            databaseManager.shutdown();
            databaseManager = null;
        }
    }

    @Test
    void migrationCreatesAllBlueprintTablesAndIsIdempotent() throws SQLException {
        File dbFile = tempDir.resolve("ashen_realms.db").toFile();
        databaseManager = new DatabaseManager(dbFile, Logger.getLogger("TestDB"));
        databaseManager.initialize();

        assertEquals(2, databaseManager.getAppliedSchemaVersion());

        Set<String> tables = TestDatabaseAccess.executeSync(databaseManager, conn -> {
            Set<String> found = new HashSet<>();
            try (PreparedStatement stmt = conn.prepareStatement(
                    "SELECT name FROM sqlite_master WHERE type = 'table'");
                 ResultSet rs = stmt.executeQuery()) {
                while (rs.next()) {
                    found.add(rs.getString("name"));
                }
            }
            return found;
        });

        assertTrue(tables.contains("schema_migrations"));
        assertTrue(tables.contains("players"));
        assertTrue(tables.contains("player_floors"));
        assertTrue(tables.contains("item_instances"));
        assertTrue(tables.contains("auction_listings"));
        assertTrue(tables.contains("character_resources"));

        // Re-initializing must not fail or reset schema version.
        databaseManager.shutdown();
        databaseManager = new DatabaseManager(dbFile, Logger.getLogger("TestDB"));
        databaseManager.initialize();
        assertEquals(2, databaseManager.getAppliedSchemaVersion());
    }

    @Test
    void repositoryPersistsByUuidPreventsDuplicatesAndSurvivesReopen() throws SQLException {
        File dbFile = tempDir.resolve("ashen_realms.db").toFile();
        databaseManager = new DatabaseManager(dbFile, Logger.getLogger("TestDB"));
        databaseManager.initialize();

        CharacterRepository repo = new CharacterRepository();
        UUID playerUuid = UUID.randomUUID();
        long now = System.currentTimeMillis();
        CharacterData initial = CharacterData.createNew(playerUuid, "HeroOne", Race.HIGH_ELF, 1, now);

        boolean firstInsert = TestDatabaseAccess.executeSync(databaseManager, conn -> repo.insert(conn, initial));
        assertTrue(firstInsert, "Initial insert must succeed");

        boolean duplicateInsert = TestDatabaseAccess.executeSync(databaseManager, conn ->
                repo.insert(conn, CharacterData.createNew(playerUuid, "HeroRenamed", Race.DWARF, 1, now + 1000)));
        assertFalse(duplicateInsert, "Duplicate UUID insert must be rejected without overwriting");

        // Update tutorial & class
        TestDatabaseAccess.executeSync(databaseManager, conn -> repo.updateTutorialCompleted(conn, playerUuid, true));
        TestDatabaseAccess.executeSync(databaseManager, conn -> repo.updatePlayerClass(conn, playerUuid, PlayerClass.ARCANIST, false));

        // Close and reopen SQLite DB to prove durable persistence
        databaseManager.shutdown();
        databaseManager = new DatabaseManager(dbFile, Logger.getLogger("TestDB"));
        databaseManager.initialize();

        Optional<CharacterData> reloadedOpt = TestDatabaseAccess.executeSync(databaseManager, conn -> repo.findByUuid(conn, playerUuid));
        assertTrue(reloadedOpt.isPresent(), "Character must still exist after DB reopen");

        CharacterData reloaded = reloadedOpt.get();
        assertEquals(playerUuid, reloaded.getUuid());
        assertEquals("HeroOne", reloaded.getUsername());
        assertEquals(Race.HIGH_ELF, reloaded.getRace());
        assertEquals(PlayerClass.ARCANIST, reloaded.getPlayerClass());
        assertTrue(reloaded.isTutorialCompleted());
        assertEquals(1, reloaded.getLevel());
        assertEquals(1, reloaded.getCurrentFloor());
    }

    @Test
    void failedMigrationRollsBackAndDoesNotLeakOpenConnection() throws SQLException {
        File dbFile = tempDir.resolve("rollback_test.db").toFile();
        DatabaseMigration failingV2 = new DatabaseMigration() {
            @Override
            public int getVersion() {
                return 2;
            }

            @Override
            public String getDescription() {
                return "Failing v2 migration";
            }

            @Override
            public void migrate(Connection connection) throws SQLException {
                try (Statement stmt = connection.createStatement()) {
                    stmt.execute("CREATE TABLE temp_partial_table (id INTEGER PRIMARY KEY)");
                }
                throw new SQLException("Simulated v2 failure");
            }
        };

        DatabaseManager failingManager = new DatabaseManager(
                dbFile,
                List.of(new V1InitialSchemaMigration(), failingV2),
                Logger.getLogger("TestRollback")
        );
        assertThrows(SQLException.class, failingManager::initialize);
        assertFalse(failingManager.isInitialized());
        failingManager.shutdown();

        // Reopen with v1 only: v1 must be recorded, temp_partial_table must have rolled back.
        databaseManager = new DatabaseManager(dbFile, List.of(new V1InitialSchemaMigration()), Logger.getLogger("TestRollback"));
        databaseManager.initialize();
        assertEquals(1, databaseManager.getAppliedSchemaVersion());

        boolean partialTableExists = TestDatabaseAccess.executeSync(databaseManager, conn -> {
            try (PreparedStatement stmt = conn.prepareStatement(
                    "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'temp_partial_table'");
                 ResultSet rs = stmt.executeQuery()) {
                return rs.next();
            }
        });
        assertFalse(partialTableExists, "Rolled-back migration must not leave partial tables behind");
    }

    @Test
    void tutorialUpdatePreservesExistingCompletedQuests() throws SQLException {
        File dbFile = tempDir.resolve("quests_preserve.db").toFile();
        databaseManager = new DatabaseManager(dbFile, Logger.getLogger("TestQuests"));
        databaseManager.initialize();

        CharacterRepository repo = new CharacterRepository();
        UUID uuid = UUID.randomUUID();
        TestDatabaseAccess.executeSync(databaseManager, conn -> repo.insert(conn, CharacterData.createNew(uuid, "QuestHero", Race.HUMAN, 1, 1L)));

        // Pre-seed another completed quest in player_floors
        TestDatabaseAccess.executeSync(databaseManager, conn -> {
            try (PreparedStatement stmt = conn.prepareStatement(
                    "UPDATE player_floors SET completed_quests = ? WHERE uuid = ?")) {
                stmt.setString(1, "[\"side_quest_01\"]");
                stmt.setString(2, uuid.toString());
                stmt.executeUpdate();
            }
            return null;
        });

        TestDatabaseAccess.executeSync(databaseManager, conn -> repo.updateTutorialCompleted(conn, uuid, true));
        String questsAfterTrue = TestDatabaseAccess.executeSync(databaseManager, conn -> {
            try (PreparedStatement stmt = conn.prepareStatement(
                    "SELECT completed_quests FROM player_floors WHERE uuid = ?")) {
                stmt.setString(1, uuid.toString());
                try (ResultSet rs = stmt.executeQuery()) {
                    return rs.next() ? rs.getString(1) : "";
                }
            }
        });
        assertTrue(questsAfterTrue.contains("side_quest_01"));
        assertTrue(questsAfterTrue.contains("floor_01_tutorial"));

        TestDatabaseAccess.executeSync(databaseManager, conn -> repo.updateTutorialCompleted(conn, uuid, false));
        String questsAfterFalse = TestDatabaseAccess.executeSync(databaseManager, conn -> {
            try (PreparedStatement stmt = conn.prepareStatement(
                    "SELECT completed_quests FROM player_floors WHERE uuid = ?")) {
                stmt.setString(1, uuid.toString());
                try (ResultSet rs = stmt.executeQuery()) {
                    return rs.next() ? rs.getString(1) : "";
                }
            }
        });
        assertTrue(questsAfterFalse.contains("side_quest_01"));
        assertFalse(questsAfterFalse.contains("floor_01_tutorial"));
    }

    @Test
    void invalidDatabaseLocationAndPostShutdownCallsFailSafely() throws Exception {
        // Test 15: DB path pointing to an existing directory instead of a file cannot open
        Path dirAsDb = Files.createDirectory(tempDir.resolve("not_a_file"));
        DatabaseManager badManager = new DatabaseManager(dirAsDb.toFile(), Logger.getLogger("TestErr"));
        assertThrows(SQLException.class, badManager::initialize);
        assertFalse(badManager.isInitialized());
        badManager.shutdown();

        // Post-shutdown async calls complete exceptionally instead of crashing caller thread
        File validDb = tempDir.resolve("valid.db").toFile();
        databaseManager = new DatabaseManager(validDb, Logger.getLogger("TestShutdown"));
        databaseManager.initialize();
        databaseManager.shutdown();

        assertThrows(CompletionException.class, () -> databaseManager.supplyAsync(conn -> true).join());
    }
}

package com.ashenrealms.rpg;

import com.ashenrealms.rpg.database.TestDatabaseAccess;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.character.CharacterManager;
import com.ashenrealms.rpg.character.ProgressionRuleConfig;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.database.CharacterRepository;
import com.ashenrealms.rpg.database.DatabaseManager;
import com.ashenrealms.rpg.database.ResourceRepository;
import com.ashenrealms.rpg.database.V1InitialSchemaMigration;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.resources.ResourceManager;
import com.ashenrealms.rpg.resources.ResourceMaxChangePolicy;
import com.ashenrealms.rpg.resources.ResourceOperationResult;
import com.ashenrealms.rpg.resources.ResourceSnapshot;
import com.ashenrealms.rpg.resources.ResourceType;
import com.ashenrealms.rpg.stats.CharacterStats;
import com.ashenrealms.rpg.stats.ClassModifierRegistry;
import com.ashenrealms.rpg.stats.RaceModifierRegistry;
import com.ashenrealms.rpg.stats.StatConfig;
import com.ashenrealms.rpg.stats.StatManager;
import com.ashenrealms.rpg.stats.StatType;
import com.ashenrealms.rpg.utils.MessageUtils;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.io.File;
import java.nio.file.Path;
import java.sql.SQLException;
import java.util.List;
import java.util.Optional;
import java.util.UUID;
import java.util.logging.Logger;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * Integration & regression tests verifying Milestone 1 SQLite characters,
 * schema v1 -> v2 upgrade preservation, StatManager, ResourceManager persistence,
 * and profile formatting.
 */
class Milestone21IntegrationTest {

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
    void milestone1DatabaseLoadsUntouchedAndIntegratesWithStatAndResourceFoundations() throws SQLException {
        File dbFile = tempDir.resolve("ashen_realms.db").toFile();
        databaseManager = new DatabaseManager(
                dbFile,
                List.of(new V1InitialSchemaMigration()),
                Logger.getLogger("M21Integration")
        );
        databaseManager.initialize();

        CharacterRepository repository = new CharacterRepository();

        // Pre-seed Milestone 1 character matching accepted Admin record under schema v1
        UUID adminUuid = UUID.fromString("40c73079-eb42-3445-9f3c-c31a5964a44a");
        CharacterData seeded = CharacterData.createNew(adminUuid, "Admin", Race.HIGH_ELF, 1, 1000L);
        seeded.setPlayerClass(PlayerClass.ARCANIST);
        seeded.setTutorialCompleted(true);
        boolean inserted = TestDatabaseAccess.executeSync(databaseManager, conn -> repository.insert(conn, seeded));
        assertTrue(inserted);

        // Reopen DB with Option A default migrations (v1 -> v2) cleanly
        databaseManager.shutdown();
        databaseManager = new DatabaseManager(dbFile, Logger.getLogger("M21Integration"));
        databaseManager.initialize();
        assertEquals(2, databaseManager.getAppliedSchemaVersion(), "Schema must upgrade cleanly from v1 to v2");

        CharacterManager characterManager = new CharacterManager(
                databaseManager,
                repository,
                ProgressionRuleConfig.defaults(),
                Logger.getLogger("M21Integration")
        );

        Optional<CharacterData> loadedOpt = characterManager.loadPlayer(adminUuid, "Admin").join();
        assertTrue(loadedOpt.isPresent());
        CharacterData loaded = loadedOpt.get();

        // Milestone 1 fields remain completely untouched
        assertEquals(Race.HIGH_ELF, loaded.getRace());
        assertEquals(PlayerClass.ARCANIST, loaded.getPlayerClass());
        assertTrue(loaded.isTutorialCompleted());
        assertEquals(1, loaded.getLevel());

        // Compute stats & load persisted/initial resources
        StatManager statManager = new StatManager(
                StatConfig.defaults(),
                RaceModifierRegistry.blueprintDefaults(),
                ClassModifierRegistry.blueprintDefaults()
        );
        ResourceManager resourceManager = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT,
                databaseManager,
                new ResourceRepository(),
                Logger.getLogger("M21Integration")
        );

        CharacterStats stats = statManager.recalculate(loaded);
        resourceManager.loadOrInitializeAsync(adminUuid, stats, true).join();

        assertEquals(98.0, resourceManager.getMax(adminUuid, ResourceType.HP), 1e-6);
        assertEquals(52.5, resourceManager.getMax(adminUuid, ResourceType.MP), 1e-6);
        assertEquals(10.0, stats.getFinal(StatType.INT), 1e-6);

        // Deplete MP, simulate logout + full DB reopen (server restart) -> MP must NOT auto-refill
        assertEquals(ResourceOperationResult.SUCCESS, resourceManager.consume(adminUuid, ResourceType.MP, 12.5));
        resourceManager.unloadAndSaveAsync(adminUuid).join();
        characterManager.unloadPlayer(adminUuid).join();
        statManager.invalidate(adminUuid);
        assertTrue(databaseManager.shutdownWithFlush(() ->
                resourceManager.saveAllBlocking() && characterManager.saveAllBlocking()).isClean());

        databaseManager = new DatabaseManager(dbFile, Logger.getLogger("M21Integration"));
        databaseManager.initialize();
        CharacterManager restartedCharMgr = new CharacterManager(
                databaseManager,
                repository,
                ProgressionRuleConfig.defaults(),
                Logger.getLogger("M21Integration")
        );
        ResourceManager restartedResMgr = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT,
                databaseManager,
                new ResourceRepository(),
                Logger.getLogger("M21Integration")
        );

        CharacterData reloaded = restartedCharMgr.loadPlayer(adminUuid, "Admin").join().orElseThrow();
        CharacterStats recomputed = statManager.recalculate(reloaded);
        restartedResMgr.loadOrInitializeAsync(adminUuid, recomputed, true).join();

        assertEquals(40.0, restartedResMgr.getCurrent(adminUuid, ResourceType.MP), 1e-6);
        ResourceSnapshot snap = restartedResMgr.getSnapshot(adminUuid).orElseThrow();
        String profile = String.join("\n", MessageUtils.buildProfileLines(reloaded, recomputed, snap));
        assertTrue(profile.contains("HP 98/98"));
        assertTrue(profile.contains("MP 40/53"));
        assertTrue(profile.contains("High Elf"));
        assertTrue(profile.contains("Arcanist"));

        // Clean shutdown flushes & clears without error
        assertTrue(databaseManager.shutdownWithFlush(() ->
                restartedResMgr.saveAllBlocking() && restartedCharMgr.saveAllBlocking()).isClean());
        statManager.clearAll();
        restartedResMgr.clearAll();
    }
}

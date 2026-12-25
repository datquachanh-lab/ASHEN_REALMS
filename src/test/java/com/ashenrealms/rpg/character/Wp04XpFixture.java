package com.ashenrealms.rpg.character;

import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.database.CharacterRepository;
import com.ashenrealms.rpg.database.DatabaseManager;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.stats.StatManager;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.io.TempDir;

import java.nio.file.Path;
import java.util.Properties;
import java.util.UUID;
import java.util.logging.Logger;

import static org.junit.jupiter.api.Assertions.*;

abstract class Wp04XpFixture {
    @TempDir Path dir;
    final UUID id = UUID.randomUUID();
    final CharacterRepository repo = new CharacterRepository();
    final StatManager stats = new StatManager(null, null, null);
    DatabaseManager db;
    CharacterManager chars;
    long epoch;

    @BeforeEach void start() throws Exception {
        db = new DatabaseManager(dir.resolve("xp.db").toFile(), Logger.getLogger("wp04.xp"));
        db.initialize();
        chars = new CharacterManager(db, repo, null, null, null, this::checkpoint);
        chars.attachStatManager(stats);
    }

    void checkpoint(CharacterManager.XpPhase phase) {}

    @AfterEach void stop() {
        db.shutdown();
    }

    void seed(int level, long xp) {
        var row = new CharacterData(id, "Hero", Race.DWARF, PlayerClass.WARDEN, level, xp, 13,
                718, "Guild", true, 7, 11);
        assertTrue(db.supplyAsync(conn -> repo.insert(conn, row)).join());
        chars.loadPlayer(id, "Hero").join().orElseThrow();
        epoch = chars.sessions().currentEpoch(id);
    }

    CharacterData cached() {
        return chars.getCached(id).orElseThrow();
    }

    CharacterData reopened() throws Exception {
        try (var connection = new org.sqlite.JDBC().connect("jdbc:sqlite:" + dir.resolve("xp.db"), new Properties())) {
            return repo.findByUuid(connection, id).orElseThrow();
        }
    }

    void sql(String statement) {
        db.runAsync(conn -> {
            try (var stmt = conn.createStatement()) { stmt.execute(statement); }
        }).join();
    }

    void assertFields(CharacterData row, int level, long xp) {
        assertEquals(id, row.getUuid());
        assertEquals("Hero", row.getUsername());
        assertEquals(Race.DWARF, row.getRace());
        assertEquals(PlayerClass.WARDEN, row.getPlayerClass());
        assertEquals(13, row.getCurrentFloor());
        assertEquals(718, row.getGold());
        assertEquals("Guild", row.getGuildId());
        assertTrue(row.isTutorialCompleted());
        assertEquals(7, row.getCreatedAt());
        assertEquals(level, row.getLevel());
        assertEquals(xp, row.getXp());
    }
}

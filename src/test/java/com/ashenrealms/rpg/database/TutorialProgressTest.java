package com.ashenrealms.rpg.database;

import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

import java.nio.file.Path;
import java.sql.SQLException;
import java.util.concurrent.CompletionException;

import static org.junit.jupiter.api.Assertions.*;

class TutorialProgressTest {
    private final GenerationIdentityTest fixture = new GenerationIdentityTest();

    @BeforeEach void open(@TempDir Path dir) throws Exception {
        fixture.dir = dir;
        fixture.open();
        fixture.create();
    }

    @AfterEach void close() { fixture.close(); }

    private void seed(String text) {
        fixture.db.forCharacter(fixture.u, c -> {
            try (var stmt = c.prepareStatement("UPDATE player_floors SET completed_quests=? WHERE uuid=?")) {
                stmt.setString(1, text);
                stmt.setString(2, fixture.u.toString());
                return stmt.executeUpdate();
            }
        }).thenAccept(count -> assertEquals(1, count)).join();
    }

    private String read() {
        return fixture.db.supplyAsync(c -> {
            try (var stmt = c.createStatement();
                 var rs = stmt.executeQuery("SELECT completed_quests FROM player_floors")) {
                return rs.next() ? rs.getString(1) : null;
            }
        }).join();
    }

    private void expectRefusal() {
        var error = assertThrows(CompletionException.class,
                () -> fixture.manager.setTutorialCompleted(fixture.u, true).join());
        assertInstanceOf(SQLException.class, error.getCause());
        assertFalse(fixture.row().isTutorialCompleted());
        assertEquals(123, fixture.row().getUpdatedAt());
        assertTrue(fixture.db.supplyAsync(c -> c.getAutoCommit()).join());
    }

    @Test void missingFloorCannotUnlockClass() {
        fixture.db.forCharacter(fixture.u, c -> {
            try (var stmt = c.createStatement()) {
                return stmt.executeUpdate("DELETE FROM player_floors");
            }
        }).thenAccept(count -> assertEquals(1, count)).join();
        expectRefusal();
        assertNull(read());
    }

    @ParameterizedTest
    @ValueSource(strings = {"", "null", "{}", "[1]", "[null]", "[false]", "[\"lost\"", "['side']", "[\"side\"] junk"})
    void corruptProgressRemainsUntouched(String raw) {
        seed(raw);
        expectRefusal();
        assertEquals(raw, read());
    }

    @Test void escapedAndRepeatedSideQuestsSurviveRoundTripAndRestart() throws Exception {
        String raw = "[\"quest\\\"one\",\"quest\\\\two\",\"quest\\\\two\",\"cổ thành\"]";
        seed(raw);
        assertTrue(fixture.manager.setTutorialCompleted(fixture.u, true).join());
        assertTrue(fixture.manager.setTutorialCompleted(fixture.u, true).join());
        fixture.restart();
        assertTrue(fixture.row().isTutorialCompleted());
        assertEquals(raw.substring(0, raw.length() - 1) + ",\"floor_01_tutorial\"]", read());
        assertTrue(fixture.manager.setTutorialCompleted(fixture.u, false).join());
        assertFalse(fixture.row().isTutorialCompleted());
        assertEquals(raw, read());
    }

    @Test void outerTransactionRemainsOwnedByCaller() {
        fixture.db.forCharacter(fixture.u, c -> {
            c.setAutoCommit(false);
            try {
                assertThrows(SQLException.class, () -> fixture.players.updateTutorialCompleted(c, fixture.u, true));
                assertFalse(c.getAutoCommit());
            } finally {
                c.rollback();
                c.setAutoCommit(true);
            }
            return true;
        }).join();
        assertFalse(fixture.row().isTutorialCompleted());
    }

    @Test void ignoredFloorWriteRollsBackAndLeavesCacheLocked() {
        long epoch = fixture.manager.sessions().beginSession(fixture.u).sessionEpoch();
        fixture.manager.loadPlayer(fixture.u, "QA", epoch).join();
        fixture.db.forCharacter(fixture.u, c -> {
            try (var stmt = c.createStatement()) {
                stmt.execute("CREATE TEMP TRIGGER refuse_progress BEFORE UPDATE OF completed_quests "
                        + "ON player_floors BEGIN SELECT RAISE(IGNORE); END");
            }
            return true;
        }).join();
        expectRefusal();
        assertFalse(fixture.manager.getCached(fixture.u).orElseThrow().isTutorialCompleted());
        assertEquals("[]", read());
    }

    @Test void removesOnlyTutorialEvenWithEscapedAndDuplicateKeys() {
        seed("[\"floor_01_tutorial\",\"side\",\"floor_01_tutori\\u0061l\",\"side\"]");
        assertTrue(fixture.manager.setTutorialCompleted(fixture.u, true).join());
        assertEquals("[\"floor_01_tutorial\",\"side\",\"side\"]", read());
        assertTrue(fixture.manager.setTutorialCompleted(fixture.u, false).join());
        assertEquals("[\"side\",\"side\"]", read());
    }
}

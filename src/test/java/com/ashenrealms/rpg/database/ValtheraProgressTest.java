package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.character.CharacterManager;
import com.ashenrealms.rpg.classes.PlayerClass;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;
import java.nio.file.Path;
import java.util.concurrent.CompletionException;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraProgressTest {
    private final GenerationIdentityTest f = new GenerationIdentityTest();
    private long epoch;

    @BeforeEach void open(@TempDir Path dir) throws Exception {
        f.dir = dir;
        f.open();
        f.create();
        epoch = f.manager.sessions().beginSession(f.u).sessionEpoch();
        f.manager.loadPlayer(f.u, "QA", epoch).join();
    }

    @AfterEach void close() { f.close(); }

    @Test void activeGenerationAndOneCompletionAcrossRestart() throws Exception {
        var a = f.manager.completeValtheraTraining(f.u, 1, epoch);
        var b = f.manager.completeValtheraTraining(f.u, 1, epoch);
        assertTrue(a.join());
        assertFalse(b.join());
        assertTrue(f.manager.getCached(f.u).orElseThrow().isTutorialCompleted());
        f.restart();
        assertTrue(f.row().isTutorialCompleted());
        assertEquals(1, f.scalar("SELECT count(*) FROM player_floors WHERE completed_quests='[\"floor_01_tutorial\"]'"));
    }

    @Test void staleEpochOrGenerationCannotSubmit() {
        assertFalse(f.manager.completeValtheraTraining(f.u, 2, epoch).join());
        f.manager.sessions().beginSession(f.u);
        assertFalse(f.manager.completeValtheraTraining(f.u, 1, epoch).join());
        assertFalse(f.row().isTutorialCompleted());
    }

    @Test void invalidFloorDataCannotPublish() {
        f.db.forCharacter(f.u, c -> {
            try (var stmt = c.createStatement()) {
                return stmt.executeUpdate("UPDATE player_floors SET completed_quests='broken'");
            }
        }).join();
        assertThrows(CompletionException.class, () -> f.manager.completeValtheraTraining(f.u, 1, epoch).join());
        assertFalse(f.manager.getCached(f.u).orElseThrow().isTutorialCompleted());
        assertFalse(f.row().isTutorialCompleted());
    }

    @Test void restrictsFloorAndStage() {
        var row = f.row();
        assertTrue(CharacterManager.trainingEligible(row, 1));
        row.setCurrentFloor(2);
        assertFalse(CharacterManager.trainingEligible(row, 1));
        row.setCurrentFloor(1);
        row.setPlayerClass(PlayerClass.VANGUARD);
        assertFalse(CharacterManager.trainingEligible(row, 1));
    }
}

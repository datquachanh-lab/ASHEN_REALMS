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

    @Test void dawnwatchRequiresTrainingClassAndCurrentSession() {
        assertFalse(f.manager.mayEnterDawnwatch(f.u,1,epoch).join());
        assertTrue(f.manager.completeValtheraTraining(f.u,1,epoch).join());
        assertFalse(f.manager.mayEnterDawnwatch(f.u,1,epoch).join());
        assertTrue(f.manager.selectClass(f.u,PlayerClass.VANGUARD).join().isSuccess());
        assertTrue(f.manager.mayEnterDawnwatch(f.u,1,epoch).join());
        assertFalse(f.manager.mayEnterTraining(f.u,1,epoch).join());
        assertFalse(f.manager.mayEnterDawnwatch(f.u,2,epoch).join());
        f.manager.sessions().beginSession(f.u);
        assertFalse(f.manager.mayEnterDawnwatch(f.u,1,epoch).join());
    }

    @Test void dawnwatchRejectsStaleCacheAndMissingUnlock() throws Exception {
        assertTrue(f.manager.completeValtheraTraining(f.u,1,epoch).join());
        var cached=f.manager.getCached(f.u).orElseThrow();
        cached.setPlayerClass(PlayerClass.VANGUARD);
        assertFalse(f.manager.mayEnterDawnwatch(f.u,1,epoch).join());
        cached.setPlayerClass(null);
        assertTrue(f.manager.selectClass(f.u,PlayerClass.VANGUARD).join().isSuccess());
        f.db.forCharacter(f.u,c->{
            try(var q=c.createStatement()){return q.executeUpdate("DELETE FROM player_floors");}
        }).join();
        assertFalse(f.manager.mayEnterDawnwatch(f.u,1,epoch).join());
        assertEquals(0,f.scalar("SELECT count(*) FROM player_floors"));
    }

    @Test void entryOnlyReadsUnlockedProgressForTheAdmittedGeneration() {
        assertTrue(f.manager.mayEnterTraining(f.u, 1, epoch).join());
        assertFalse(f.manager.mayEnterTraining(f.u, 2, epoch).join());
        assertFalse(f.manager.mayEnterTraining(f.u, 1, epoch + 1).join());
        assertFalse(f.row().isTutorialCompleted());
        assertTrue(f.manager.completeValtheraTraining(f.u, 1, epoch).join());
        assertFalse(f.manager.mayEnterTraining(f.u, 1, epoch).join());
    }

    @Test void missingOrMalformedUnlockNeverGrantsTravel() {
        for (String value : new String[]{"[]", "[2]", "[11]", "[1,1]", "[1,0]", "[1.0]",
                "[1,null]", "[1] true", "[1,]", "[\"1\"]", "broken"}) {
            f.db.forCharacter(f.u, c -> {
                try (var q = c.prepareStatement("UPDATE player_floors SET unlocked_floors=? WHERE uuid=?")) {
                    q.setString(1, value);
                    q.setString(2, f.u.toString());
                    return q.executeUpdate();
                }
            }).join();
            assertFalse(f.manager.mayEnterTraining(f.u, 1, epoch).join(), value);
        }
        f.db.forCharacter(f.u, c -> {
            try (var q = c.createStatement()) { return q.executeUpdate("DELETE FROM player_floors"); }
        }).join();
        assertFalse(f.manager.mayEnterTraining(f.u, 1, epoch).join());
        assertFalse(f.row().isTutorialCompleted());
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

    private void checkGrant(int gold, int iron, int moss) throws Exception {
        assertEquals(gold, f.row().getGold());
        assertEquals(iron, f.scalar("SELECT COALESCE(sum(quantity),0) FROM material_balances WHERE owner_generation_id=1 AND material_id='mat_floor_01'"));
        assertEquals(moss, f.scalar("SELECT COALESCE(sum(quantity),0) FROM material_balances WHERE owner_generation_id=1 AND material_id='mat_floor_02'"));
        assertEquals(0, f.scalar("SELECT count(*) FROM item_instances"));
        assertEquals(0, f.scalar("SELECT count(*) FROM item_tx_ledger"));
    }

    @Test void grantCommitsOnceAcrossTwoSubmissionsToggleAndRestart() throws Exception {
        var a = f.manager.completeValtheraTraining(f.u, 1, epoch, true);
        var b = f.manager.completeValtheraTraining(f.u, 1, epoch, true);
        assertTrue(a.join().awarded());
        assertFalse(b.join().completed());
        assertEquals(150, f.manager.getCached(f.u).orElseThrow().getGold());
        checkGrant(150,4,2);
        f.restart();
        assertTrue(f.row().isTutorialCompleted());
        checkGrant(150,4,2);
        long next = f.manager.sessions().beginSession(f.u).sessionEpoch();
        f.manager.loadPlayer(f.u,"QA",next).join();
        assertTrue(f.manager.setTutorialCompleted(f.u,false).join());
        var result = f.manager.completeValtheraTraining(f.u,1,next,true).join();
        assertTrue(result.completed());
        assertFalse(result.awarded());
        checkGrant(150,4,2);
        assertEquals(1,f.scalar("SELECT count(*) FROM player_floors WHERE completed_quests LIKE '%valthera_smith_grant_1%'"));
    }

    @Test void adminAndDisabledTrainingNeverPayOrBackfill() throws Exception {
        assertTrue(f.manager.setTutorialCompleted(f.u,true).join());
        assertFalse(f.manager.completeValtheraTraining(f.u,1,epoch,true).join().awarded());
        assertTrue(f.manager.setTutorialCompleted(f.u,false).join());
        assertTrue(f.manager.completeValtheraTraining(f.u,1,epoch).join());
        assertFalse(f.manager.completeValtheraTraining(f.u,1,epoch,true).join().completed());
        checkGrant(0,0,0);
    }

    @Test void staleSessionOrGenerationGetsNoGrant() throws Exception {
        assertFalse(f.manager.completeValtheraTraining(f.u,2,epoch,true).join().completed());
        assertFalse(f.manager.completeValtheraTraining(f.u,1,epoch+1,true).join().completed());
        checkGrant(0,0,0);
        assertFalse(f.row().isTutorialCompleted());
    }

    private void fault(String sql) throws Exception {
        f.db.forGeneration(f.u,1,c -> {
            try (var s = c.createStatement()) { s.execute(sql); }
            return null;
        }).join();
        assertThrows(CompletionException.class, () -> f.manager.completeValtheraTraining(f.u,1,epoch,true).join());
        checkGrant(0,0,0);
        assertFalse(f.row().isTutorialCompleted());
        assertFalse(f.manager.getCached(f.u).orElseThrow().isTutorialCompleted());
        assertEquals(0, f.scalar("SELECT count(*) FROM player_floors WHERE completed_quests LIKE '%smith_grant%'"));
    }

    @Test void secondMaterialIgnoredRollsBackFirstAndGold() throws Exception {
        fault("CREATE TRIGGER lost BEFORE INSERT ON material_balances WHEN NEW.material_id='mat_floor_02' BEGIN SELECT RAISE(IGNORE); END");
    }

    @Test void questWriteFailureRollsBackBothMaterialsAndGold() throws Exception {
        fault("CREATE TRIGGER lost BEFORE UPDATE ON player_floors BEGIN SELECT RAISE(ABORT,'fault'); END");
    }

    @Test void noFloorUnlockMeansNoGrant() throws Exception {
        fault("UPDATE player_floors SET unlocked_floors='[]'");
    }

    @Test void goldOverflowCannotCreatePartialGrant() throws Exception {
        f.db.forGeneration(f.u,1,c -> f.players.creditGold(c,f.u,Long.MAX_VALUE,123)).join();
        assertThrows(CompletionException.class, () -> f.manager.completeValtheraTraining(f.u,1,epoch,true).join());
        assertEquals(Long.MAX_VALUE, f.row().getGold());
        assertEquals(0, f.scalar("SELECT count(*) FROM material_balances"));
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

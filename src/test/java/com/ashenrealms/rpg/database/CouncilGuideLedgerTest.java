package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.world.valthera.EternalCouncil.*;
import java.util.concurrent.CompletionException;
import java.nio.file.Path;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

class CouncilGuideLedgerTest {
    final ValtheraJournalTest x=new ValtheraJournalTest();
    final Cycle cycle=new Cycle("guide",2);
    @AfterEach void close(){x.close();}
    int ballots(){
        return x.f.db.forCharacter(x.actor,c->new ItemTransactionLedger().councilBallots(c,cycle.id()).size()).join();
    }
    @Test void onlyExplicitAltarConfirmationWritesEvenAfterRestart(@TempDir Path dir)throws Exception{
        x.open(dir);
        assertThrows(CompletionException.class,()->x.journal.councilGuide(x.actor,1,null,cycle).join());
        var route=x.earnSeals();
        assertThrows(CompletionException.class,()->x.journal.councilGuide(x.actor,2,route,cycle).join());
        assertTrue(x.journal.councilGuide(x.actor,1,route,cycle).join().canVote());
        assertEquals(0,ballots());
        var choice=new Altar(null,Ending.SHATTERED_REBIRTH);
        var added=x.journal.council(x.actor,1,route,cycle,choice,true).join();
        assertTrue(added.recorded() && added.accountVoted());
        assertFalse(added.canVote());
        assertEquals(1,ballots());
        x.f.restart();x.bind();
        var view=x.journal.councilGuide(x.actor,1,route,cycle).join();
        assertFalse(view.recorded() || view.canVote());
        assertEquals(choice.choice(),view.vote());
        assertEquals(added.counts(),view.counts());
        assertNull(view.winner());
        assertEquals(1,ballots());
        assertTrue(x.journal.councilGuide(x.actor,1,route,new Cycle("later",2)).join().canVote());
    }
}

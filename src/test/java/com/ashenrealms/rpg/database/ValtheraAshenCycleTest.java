package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.EternalCouncil.*;
import java.util.concurrent.CompletionException;
import java.nio.file.Path;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraAshenCycleTest {
    final ValtheraJournalTest x=new ValtheraJournalTest();
    @AfterEach void close(){x.close();}
    @Test void onlyCommittedFinalOutcomeInThisCycleSurvivesRestart(@TempDir Path dir)throws Exception{
        x.open(dir);
        var route=x.earnSeals();
        for(Ending e:Ending.values()){
            var cycle=new Cycle("ash"+e.ordinal(),1);
            var event=new AshenSurge(x.f.db,cycle);
            assertFalse(event.active());
            assertFalse(event.refresh().join());
            var altar=new Altar(null,e);
            assertNull(x.journal.council(x.actor,1,route,cycle,altar,false).join().winner());
            assertFalse(event.refresh().join());
            assertEquals(e,x.journal.council(x.actor,1,route,cycle,altar,true).join().winner());
            assertEquals(e==Ending.SHATTERED_REBIRTH,event.refresh().join());
            var season=new CouncilSeason(x.f.db,cycle,java.util.Set.of(Ending.ETERNAL_SEAL,Ending.SHATTERED_REBIRTH));
            assertFalse(season.active(Ending.ETERNAL_SEAL));
            season.refresh().join();
            assertEquals(e==Ending.ETERNAL_SEAL,season.active(Ending.ETERNAL_SEAL));
            assertEquals(e==Ending.SHATTERED_REBIRTH,new AshenSurge(season).active());
            assertFalse(season.active(Ending.MORTAL_FREEDOM));
            assertFalse(season.active(Ending.DIVINE_ASCENSION));
        }
        var cycle=new Cycle("winter",2);
        assertNull(x.journal.council(x.actor,1,route,cycle,new Altar(null,Ending.SHATTERED_REBIRTH),true).join().winner());
        assertFalse(new AshenSurge(x.f.db,cycle).refresh().join());
        x.f.restart();x.bind();
        var warm=new AshenSurge(x.f.db,new Cycle("ash1",1));
        assertTrue(warm.refresh().join());
        var restored=new CouncilSeason(x.f.db,new Cycle("ash0",1),java.util.Set.of(Ending.ETERNAL_SEAL));
        assertEquals(Ending.ETERNAL_SEAL,restored.refresh().join());
        assertTrue(restored.active(Ending.ETERNAL_SEAL));
        assertFalse(new AshenSurge(restored).active());
        var divineCycle=new Cycle("ash2",1);
        var divine=new CouncilSeason(x.f.db,divineCycle,java.util.Set.of(Ending.DIVINE_ASCENSION));
        var view=x.journal.council(x.actor,1,route,divineCycle,new Altar(null,Ending.ETERNAL_SEAL),false).join();
        assertTrue(divine.title(view).isEmpty());
        assertEquals(Ending.DIVINE_ASCENSION,divine.refresh().join());
        assertEquals("Người Kế Thừa Thần Lực",divine.title(view).orElseThrow());
        assertTrue(divine.title(new Result(null,null,view.counts(),view.winner(),false)).isEmpty());
        assertTrue(divine.title(new Result(null,Ending.ETERNAL_SEAL,view.counts(),view.winner(),false)).isEmpty());
        var invalid=new AshenSurge(x.f.db,new Cycle("ash1",2));
        assertThrows(CompletionException.class,()->invalid.refresh().join());
        assertFalse(invalid.active());
        assertFalse(new AshenSurge(x.f.db,new Cycle("next",1)).refresh().join());
    }
}

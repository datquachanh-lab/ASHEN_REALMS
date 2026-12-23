package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.listeners.DivineMark;
import com.ashenrealms.rpg.world.valthera.ValtheraJournal.RewardHistory;
import com.ashenrealms.rpg.world.valthera.ValtheraQuests.Reward;
import java.nio.file.Path;
import java.util.*;
import java.util.concurrent.CompletionException;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

class DivineMarkTest {
    @Test void sevenChaptersFromRealQuestPages(@TempDir Path dir)throws Exception{
        var x=new ValtheraJournalTest();
        try{
            x.open(dir);
            var route=x.earnSeals();
            var all=x.journal.rewards(x.actor,1,route.forest(),route,0).join();
            assertTrue(DivineMark.lines(0,all).getFirst().contains("7/7"));
            var names=List.of("Solar Heart","Verdant Seed","Tidal Crown","Ember Core","Soul Prism","Moon Fragment","Celestial Sigil");
            for(int i=1;i<=7;i++){
                var page=DivineMark.lines(i,all);
                assertEquals(4,page.size());
                assertTrue(page.getFirst().contains(names.get(i-1)));
            }
            assertThrows(CompletionException.class,()->x.journal.rewards(x.actor,2,route.forest(),route,0).join());
            assertEquals(all,x.journal.rewards(x.actor,1,route.forest(),route,0).join());
        }finally{x.close();}
    }
    @Test void noUnlockByForgedOrIncompleteSummary(){
        var locked=new RewardHistory(1,List.of());
        assertFalse(DivineMark.lines(1,List.of(locked)).toString().contains("Solar Heart"));
        var wrong=new Reward("wrong",0,Map.of(),Set.of("floor_01_seal","ember_core"));
        assertThrows(IllegalStateException.class,()->DivineMark.lines(1,List.of(new RewardHistory(1,Collections.nCopies(5,wrong)))));
        assertThrows(IllegalStateException.class,()->DivineMark.lines(0,List.of(new RewardHistory(2,List.of()))));
        assertThrows(IllegalArgumentException.class,()->DivineMark.lines(8,List.of()));
    }
}

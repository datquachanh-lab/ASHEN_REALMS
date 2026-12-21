package com.ashenrealms.rpg.database;

import java.nio.file.Path;
import java.util.concurrent.CompletionException;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

class QuestRewardsLedgerTest {
    final ValtheraJournalTest x=new ValtheraJournalTest();
    @AfterEach void close(){x.close();}

    @Test void readThirtyFiveStepsAfterRestartWithoutRegranting(@TempDir Path dir)throws Exception{
        x.open(dir);
        assertThrows(CompletionException.class,()->x.journal.rewards(x.actor,1,null,null,0).join());
        var route=x.earnSeals();
        int before=x.f.scalar("SELECT count(*) FROM item_tx_ledger");
        long gold=x.f.row().getGold();
        var all=x.journal.rewards(x.actor,1,route.forest(),route,0).join();
        assertEquals(7,all.size());
        x.f.restart();x.bind();
        for(int n=1;n<=7;n++){
            var row=all.get(n-1);
            assertEquals(n,row.floor());
            assertEquals(5,row.rewards().size());
            assertEquals(row,x.journal.rewards(x.actor,1,route.forest(),route,n).join().getFirst());
            assertTrue(row.rewards().get(3).proofs().contains("challenge_key_world_0"+n));
            assertTrue(row.rewards().get(4).proofs().contains("floor_0"+n+"_seal"));
        }
        assertEquals(gold,x.f.row().getGold());
        assertEquals(before,x.f.scalar("SELECT count(*) FROM item_tx_ledger"));
        assertThrows(CompletionException.class,()->x.journal.rewards(x.actor,2,route.forest(),route,1).join());
        assertThrows(IllegalArgumentException.class,()->x.journal.rewards(x.actor,1,route.forest(),route,8));
    }
}

package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.world.valthera.Valthera;
import java.nio.file.*;
import java.util.UUID;
import java.util.concurrent.CompletionException;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

class DawnwatchWalletTest {
    @Test void servicesRespectMapOverridesWithoutEnteringQuestChain(@TempDir Path dir)throws Exception{
        Path layout=dir.resolve("valthera-layout.yml");
        Files.writeString(layout,"npcs:\n  npc_world_01_merchant: [111, 66, 195]\n  npc_world_01_vault: [81, 66, 195]\n");
        var rules=Valthera.load(layout);
        assertEquals(5,rules.residents().size());
        assertEquals(Valthera.load().givers(),rules.givers());
        assertEquals(3,rules.givers().size());
        for(var n:rules.residents()){
            if(n.id().endsWith("_merchant"))assertEquals(111,n.x());
            else if(n.id().endsWith("_vault"))assertEquals(81,n.x());
            else assertTrue(rules.givers().contains(n));
        }
    }

    @Test void localOnlyReadNoSpendOrReceipt(@TempDir Path dir)throws Exception{
        var x=new ValtheraGuildTest();
        x.init(dir);
        try{
            var a=x.a.id();
            x.f.manager.creditGoldAsync(a,123).join();
            x.f.db.forGeneration(a,1,c->{
                x.f.wallet.credit(c,a,"mat_floor_01",4);
                x.f.wallet.credit(c,a,"mat_floor_02",2);
                x.f.wallet.credit(c,a,"stone_t1",5);
                x.f.wallet.credit(c,a,"stone_t3",33);
                return null;
            }).join();
            long tx=x.f.scalar("SELECT count(*) FROM item_tx_ledger");
            for(int i=0;i<2;i++){
                assertEquals(new DawnwatchWallet(123,4,2,5),x.f.db.forGeneration(a,1,c->DawnwatchWallet.read(c,a,1)).join());
                assertEquals(new DawnwatchWallet(0,0,0,0),x.f.db.forGeneration(x.b.id(),1,c->DawnwatchWallet.read(c,x.b.id(),1)).join());
            }
            assertEquals(tx,x.f.scalar("SELECT count(*) FROM item_tx_ledger"));
            assertEquals(33L,x.f.db.forGeneration(a,1,c->x.f.wallet.getBalance(c,a,"stone_t3")).join().longValue());
        }finally{x.close();}
    }

    @Test void rejectsAbsentOrStaleGeneration(@TempDir Path dir)throws Exception{
        var x=new ValtheraGuildTest();
        x.init(dir);
        try{
            for(long gen:new long[]{-1,0,2})
                assertThrows(CompletionException.class,()->x.f.db.supplyAsync(c->DawnwatchWallet.read(c,x.a.id(),gen)).join());
            assertThrows(CompletionException.class,()->x.f.db.supplyAsync(c->DawnwatchWallet.read(c,UUID.randomUUID(),1)).join());
        }finally{x.close();}
    }
}

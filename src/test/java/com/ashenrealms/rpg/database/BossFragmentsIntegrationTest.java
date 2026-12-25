package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.character.AuctionManager;
import com.ashenrealms.rpg.character.TradeManager;
import com.ashenrealms.rpg.world.valthera.*;
import java.nio.file.Path;
import java.util.*;
import java.util.concurrent.CompletionException;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

class BossFragmentsIntegrationTest {
    @TempDir Path dir;
    private static void grant(GenerationIdentityTest f,UUID owner,String item,int count){
        f.db.forGeneration(owner,1,c->{f.wallet.credit(c,owner,item,count);return null;}).join();
    }
    @Test void questAloneIsInsufficientAndDuplicatePiecesCannotReplaceTheMissingPart()throws Exception{
        var x=new ValtheraJournalTest();
        x.open(dir);
        try{
            x.reachKey();
            var f=x.f;
            var journal=new ValtheraJournal(f.db,x.rules,f.manager::syncCachedGold,false,true);
            assertFalse(journal.hasKey(f.u,1).join());
            assertThrows(CompletionException.class,()->GuardianTrial.prepare(x.rules,journal,
                    List.of(new GuardianTrial.Entry(x.member(1),x.arena))).join());
            for(int slot=1;slot<=3;slot++)grant(f,f.u,"key_1_"+slot,2);
            grant(f,f.u,"key_2_4",1);
            var denied=BossFragments.request(f.db,f.u,1,1,0).join();
            assertEquals(2,denied.count("key_1_1"));
            assertFalse(denied.bound().contains(0));
            grant(f,f.u,"key_1_4",1);
            var a=BossFragments.request(f.db,f.u,1,1,0);
            var b=BossFragments.request(f.db,f.u,1,1,0);
            assertTrue(a.join().bound().contains(0));
            assertEquals(1,b.join().count("key_1_1"));
            assertEquals(1,b.join().count("key_2_4"));
            assertEquals(0,b.join().count("key_1_4"));
            assertTrue(journal.hasKey(f.u,1).join());
            assertEquals(1,GuardianTrial.prepare(x.rules,journal,List.of(new GuardianTrial.Entry(x.member(1),x.arena))).join().team().size());
            assertFalse(BossFragments.request(f.db,f.u,1,2,-1).join().bound().contains(0));
            assertThrows(CompletionException.class,()->BossFragments.request(f.db,f.u,2,1,0).join());
        }finally{x.close();}
    }
    @Test void miniSettlementFailsClosedAndCannotRerollAfterRestart()throws Exception{
        var x=new ValtheraJournalTest();
        x.open(dir);
        try{
            var f=x.f;
            var kill=new ValtheraLoot.Kill(UUID.randomUUID(),f.u,1,x.mini,8,8);
            var loot=new ValtheraLoot(f.db,x.rules,f.manager,null,null,null,null,null,true);
            assertThrows(CompletionException.class,()->loot.settle(kill).join());
            grant(f,f.u,"summon_1_1",3);
            assertFalse(BossFragments.request(f.db,f.u,1,1,2).join().bound().contains(2));
            assertEquals(0,BossFragments.request(f.db,f.u,1,1,1).join().count("summon_1_1"));
            var reward=loot.settle(kill).join();
            assertTrue(reward.creditedNow());
            f.restart();
            var restored=new ValtheraLoot(f.db,x.rules,f.manager,null,null,null,null,null,true);
            var replay=restored.settle(kill).join();
            assertFalse(replay.creditedNow());
            assertEquals(reward.materials(),replay.materials());
            assertEquals(Set.of(1),BossFragments.request(f.db,f.u,1,1,-1).join().bound());
        }finally{x.close();}
    }
    @Test void overflowRollsBackChestAndShardTogether()throws Exception{
        var x=new ValtheraJournalTest();
        x.open(dir);
        try{
            var f=x.f;
            grant(f,f.u,"chest_1",1);
            f.db.forGeneration(f.u,1,c->{
                for(String mat:List.of("mat_floor_01","mat_floor_02"))f.wallet.credit(c,f.u,mat,Long.MAX_VALUE);
                return null;
            }).join();
            var before=BossFragments.request(f.db,f.u,1,1,-1).join().stock();
            assertThrows(CompletionException.class,()->BossFragments.request(f.db,f.u,1,1,5).join());
            assertEquals(before,BossFragments.request(f.db,f.u,1,1,-1).join().stock());
        }finally{x.close();}
    }
    @Test void saleAndDirectExchangeTransferOnlyLooseAssets()throws Exception{
        var t=new ValtheraTradeTest();
        t.open(dir);
        try{
            var f=t.x.f;
            var a=t.x.a;
            var b=t.x.b;
            var market=new AuctionManager(f.db,f.manager);
            grant(f,a.id(),"chest_1",1);
            var lot=new AuctionManager.Lot(UUID.randomUUID(),a.id(),1,"chest_1",1,40,123);
            assertEquals(AuctionManager.Result.LISTED,market.list(a,lot).join());
            assertEquals(0,BossFragments.request(f.db,a.id(),1,1,5).join().count("chest_1"));
            assertEquals(AuctionManager.Result.BOUGHT,market.buy(b,lot).join());
            var opened=BossFragments.request(f.db,b.id(),1,1,5).join();
            assertEquals(0,opened.count("chest_1"));
            assertEquals(1,opened.count("mat_floor_01")+opened.count("mat_floor_02"));
            long pieces=opened.stock().entrySet().stream().filter(e->e.getKey().startsWith("summon_1_")).mapToLong(Map.Entry::getValue).sum();
            assertTrue(pieces==1||pieces==2);
            assertEquals(opened.stock(),BossFragments.request(f.db,b.id(),1,1,5).join().stock());
            grant(f,a.id(),"key_1_4",1);
            var offer=new TradeManager.Offer(UUID.randomUUID(),a,b,new TradeManager.Leg("key_1_4",1),new TradeManager.Leg("gold",10),8);
            assertEquals(TradeManager.Result.APPLIED,t.trades.settle(t.both(offer),10).join());
            assertEquals(1,BossFragments.request(f.db,b.id(),1,1,-1).join().count("key_1_4"));
            assertEquals(0,BossFragments.request(f.db,a.id(),1,1,-1).join().count("key_1_4"));
        }finally{t.close();}
    }
    @Test void openPlaytestPaysOneMiniWithoutBindingOrReplay()throws Exception{
        var x=new ValtheraJournalTest();
        x.open(dir);
        try{
            var f=x.f;
            var kill=new ValtheraLoot.Kill(UUID.randomUUID(),f.u,1,x.mini,8,8);
            var loot=new ValtheraLoot(f.db,x.rules,f.manager,null,null,null,null,null,true,ValtheraLoot.LairPolicy.OPEN);
            assertTrue(loot.settle(kill).join().creditedNow());
            assertFalse(loot.settle(kill).join().creditedNow());
            assertTrue(BossFragments.request(f.db,f.u,1,1,-1).join().bound().isEmpty());
        }finally{x.close();}
    }
}

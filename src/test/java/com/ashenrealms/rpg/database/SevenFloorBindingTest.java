package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.world.valthera.*;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import java.nio.file.Path;
import java.util.*;
import java.util.concurrent.CompletionException;
import static org.junit.jupiter.api.Assertions.*;

/** Return visits by an existing character. Old seals must survive the new cost of a rematch. */
class SevenFloorBindingTest {
    @Test void oldSealsNeverAuthorizeFreeRematchesButRemainValidForTravel(@TempDir Path dir)throws Exception{
        var x=new ValtheraJournalTest();
        x.open(dir);
        try{
            var route=x.earnSeals();
            var f=x.f;
            var user=x.actor;
            var journal=new ValtheraJournal(f.db,x.rules,f.manager::syncCachedGold,false,true);
            var loot=new ValtheraLoot(f.db,x.rules,f.manager,route.forest(),route.mines(),route,null,null,true);
            for(int n=1;n<=7;n++){
                int floor=n;
                UpperHunts region=switch(n){case 1->null;case 2->route.forest();case 3->route.mines();default->route.floor(n);};
                var center=region==null?x.rules.arenaCenter():new Valthera.Point(region.arena().x(),region.arena().z());
                var team=List.of(new GuardianTrial.Entry(x.member(n),center));
                assertTrue(GuardianTrial.hasKey(x.journal,user,1,region,route.forest(),route).join());
                assertFalse(GuardianTrial.hasKey(journal,user,1,region,route.forest(),route).join());
                var denied=assertThrows(CompletionException.class,()->GuardianTrial.prepare(x.rules,journal,team,region,route.forest(),route).join());
                assertInstanceOf(GuardianTrial.KeyDenied.class,denied.getCause());
                for(int i=1;i<=4;i++){
                    int slot=i;
                    var id=BossFragments.mob(floor,slot);
                    var mob=region==null?x.rules.registry().get(id):region.book().require(region.worldName(),id).mob();
                    var kill=new ValtheraLoot.Kill(UUID.randomUUID(),user,1,id,mob.maxLevel(),50);
                    var locked=assertThrows(CompletionException.class,()->loot.settle(kill).join());
                    assertTrue(locked.getCause().getMessage().contains("No personal mini boss binding"));
                    f.db.forGeneration(user,1,c->{f.wallet.credit(c,user,BossFragments.shard(floor,slot),3);return null;}).join();
                    assertTrue(BossFragments.request(f.db,user,1,floor,slot).join().bound().contains(slot));
                    var result=loot.settle(kill).join();
                    assertTrue(result.creditedNow());
                    assertFalse(loot.settle(kill).join().creditedNow());
                    String piece=BossFragments.key(floor,slot);
                    assertTrue(result.materials().keySet().stream().filter(item->item.startsWith("key_")).allMatch(piece::equals));
                    if(!result.materials().containsKey(piece))
                        f.db.forGeneration(user,1,c->{f.wallet.credit(c,user,piece,1);return null;}).join();
                }
                assertFalse(GuardianTrial.hasKey(journal,user,1,region,route.forest(),route).join());
                var status=BossFragments.request(f.db,user,1,floor,0).join();
                assertEquals(Set.of(0,1,2,3,4),status.bound());
                assertEquals(1,GuardianTrial.prepare(x.rules,journal,team,region,route.forest(),route).join().team().size());
            }
            assertTrue(journal.finale(user,1,route).join());
            f.restart();
            for(int n=1;n<=7;n++)assertEquals(Set.of(0,1,2,3,4),BossFragments.request(f.db,user,1,n,-1).join().bound());
        }finally{x.close();}
    }
}

package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.resources.ResourceType;
import java.nio.file.Path;
import java.util.*;
import java.util.concurrent.CompletionException;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.EnumSource;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraHeritageTest {
    @ParameterizedTest @EnumSource(Heritage.class)
    void routeByRace(Heritage q,@TempDir Path dir)throws Exception{
        var x=new ValtheraJournalTest();
        x.openRace(dir,q.race);
        try{
            UUID id=x.actor;
            assertThrows(CompletionException.class,()->x.journal.heritage(id,1,q,0,null,null,false).join());
            var route=x.earnSeals();
            var forest=route.forest();
            var wrong=q==Heritage.DAWN?Heritage.DEW:Heritage.DAWN;
            assertThrows(CompletionException.class,()->x.journal.heritage(id,1,wrong,0,forest,route,false).join());
            assertThrows(CompletionException.class,()->x.journal.heritage(id,2,q,0,forest,route,false).join());
            assertEquals(q,x.f.row().getRace()==q.race?Heritage.at(q.world):null);
            for(var site:q.sites){
                assertEquals(q.sites.indexOf(site),q.index(site.x(),site.y(),site.z(),site.material()));
                assertEquals(-1,q.index(site.x(),site.y()+1,site.z(),site.material()));
                assertEquals(-1,q.index(site.x(),site.y(),site.z(),"AIR"));
            }
            var start=x.journal.heritage(id,1,q,0,forest,route,false).join();
            assertEquals(q.hint(1),start.message());
            if(q==Heritage.ALPHA){
                var service=new ValtheraLoot(x.f.db,x.rules,x.f.manager,forest,route.mines(),route);
                var spec=forest.book.require(q.world,Heritage.PREY).mob();
                var life=new Life(new SessionKey(id,911),1,UUID.randomUUID());
                var hunt=new AlphaHunt();
                for(int n=0;n<2;n++){
                    var kill=new ValtheraLoot.Kill(UUID.randomUUID(),id,1,Heritage.PREY,spec.maxLevel(),50);
                    hunt.track(kill.encounter(),spec.hp());
                    hunt.damage(kill.encounter(),life,1,spec.hp()/2.0);
                    if(n==0)hunt.onResourceRestored(id,ResourceType.HP,1,10);
                    hunt.damage(kill.encounter(),life,1,spec.hp()/2.0);
                    var proof=hunt.finish(kill);
                    assertEquals(n==1,proof!=null);
                    assertTrue(service.settleHunt(kill,proof).join().creditedNow());
                    assertFalse(service.settleHunt(kill,proof).join().creditedNow());
                    if(n==0)assertEquals(q.hint(1),x.journal.heritage(id,1,q,0,forest,route,false).join().message());
                }
            }else{
                assertEquals(q.hint(1),x.journal.heritage(id,1,q,2,forest,route,false).join().message());
                assertEquals(q==Heritage.FIRE,x.journal.heritage(id,1,q,1,forest,route,false).join().ignited());
                x.f.restart();x.bind();
                if(q==Heritage.FIRE){
                    assertTrue(x.journal.heritage(id,1,q,2,forest,route,false).join().message().contains("Lửa đã tắt"));
                    assertTrue(x.journal.heritage(id,1,q,1,forest,route,false).join().ignited());
                }
                assertEquals(q.hint(3),x.journal.heritage(id,1,q,2,forest,route,q==Heritage.FIRE).join().message());
            }
            long gold=x.f.row().getGold();
            var a=x.journal.heritage(id,1,q,0,forest,route,false);
            var b=x.journal.heritage(id,1,q,0,forest,route,false);
            assertEquals(q.gold,a.join().award()+b.join().award());
            x.f.restart();x.bind();
            var replay=x.journal.heritage(id,1,q,0,forest,route,false).join();
            assertTrue(replay.message().contains(q.honor));
            assertEquals(0,replay.award());
            assertEquals(gold+q.gold,x.f.row().getGold());
        }finally{x.close();}
    }

    @Test void alphaCannotBeSharedOrReused(){
        var id=UUID.randomUUID();
        var other=UUID.randomUUID();
        var life=new Life(new SessionKey(id,1),1,UUID.randomUUID());
        var hunt=new AlphaHunt();
        for(int n=0;n<7;n++){
            var encounter=UUID.randomUUID();
            var kill=new ValtheraLoot.Kill(encounter,id,1,Heritage.PREY,26,26);
            hunt.track(encounter,100);
            hunt.damage(encounter,life,1,60);
            hunt.onResourceRestored(other,ResourceType.HP,2,10);
            hunt.onResourceRestored(id,ResourceType.MP,2,10);
            switch(n){
                case 0 -> hunt.damage(encounter,new Life(new SessionKey(other,1),1,life.world()),1,40);
                case 1 -> hunt.damage(encounter,new Life(new SessionKey(id,2),1,life.world()),1,40);
                case 2 -> hunt.damage(encounter,life,2,40);
                case 3 -> hunt.damage(encounter,null,0,40);
                case 4 -> hunt.retire(encounter);
                case 5 -> hunt.damage(encounter,life,1,39);
                default -> hunt.damage(encounter,life,1,40);
            }
            assertEquals(n==6,hunt.finish(kill)!=null);
            assertNull(hunt.finish(kill));
        }
    }
}

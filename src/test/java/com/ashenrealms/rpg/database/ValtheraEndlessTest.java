package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.EternalCouncil.*;
import com.ashenrealms.rpg.world.valthera.GuardianTrial.*;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.combat.SessionKey;
import java.util.*;
import java.util.concurrent.CompletionException;
import java.nio.file.Path;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraEndlessTest {
    final ValtheraJournalTest x=new ValtheraJournalTest();
    FrontierRoute route;
    CouncilSeason season;
    final Cycle cycle=new Cycle("freedom",1);
    final ItemTransactionLedger ledger=new ItemTransactionLedger();
    @AfterEach void close(){x.close();}
    void bind(){
        season=new CouncilSeason(x.f.db,cycle,Set.of(Ending.MORTAL_FREEDOM));
    }
    UpperHunts region(int n){
        return switch(n){case 1->null;case 2->route.forest();case 3->route.mines();default->route.floor(n);};
    }
    GuardianTrial prepare(int n){
        var r=region(n);
        var m=new Member(new Life(new SessionKey(x.actor,100+n),1,UUID.randomUUID()),1,50);
        var point=r==null?x.rules.arenaCenter():new Valthera.Point(r.arena().x(),r.arena().z());
        return EndlessTower.prepare(x.rules,x.journal,List.of(new Entry(m,point)),r,route.forest(),route,season).join();
    }
    Victory finish(GuardianTrial trial){
        var m=trial.team().iterator().next();
        var id=UUID.randomUUID();
        trial.begin(id,trial.team());
        var r=region(trial.stage().floor());
        var boss=r==null?x.rules.registry().get(GuardianTrial.ID):r.guardian();
        assertEquals(boss.id(),trial.stage().boss());
        assertTrue(trial.hp(x.rules)>boss.hp());
        assertTrue(trial.damage(x.rules)>boss.damage());
        var k=new ValtheraLoot.Kill(id,x.actor,1,boss.id(),boss.maxLevel(),50);
        return trial.finish(k,m.life(),trial.team()).getFirst();
    }
    @Test void loopAndRollback(@TempDir Path dir)throws Exception{
        x.open(dir);
        route=x.earnSeals();
        bind();
        assertThrows(CompletionException.class,()->prepare(1));
        assertNull(season.refresh().join());
        assertEquals(Ending.MORTAL_FREEDOM,x.journal.council(x.actor,1,route,cycle,
                new Altar(null,Ending.MORTAL_FREEDOM),true).join().winner());
        assertEquals(Ending.MORTAL_FREEDOM,season.refresh().join());
        assertThrows(CompletionException.class,()->prepare(2));
        assertThrows(CompletionException.class,()->x.journal.endless(x.actor,2,route,season).join());
        var stale=finish(prepare(1));
        var loot=new ValtheraLoot(x.f.db,x.rules,x.f.manager,route.forest(),route.mines(),route);
        for(int n=1;n<=7;n++){
            var trial=prepare(n);
            assertEquals(n,trial.stage().number());
            var win=finish(trial);
            var r=loot.guardian(win).join();
            assertTrue(r.creditedNow());
            assertFalse(loot.guardian(win).join().creditedNow());
            if(n==1){
                var before=x.f.db.forGeneration(x.actor,1,c->ledger.findDeliveredByOwner(c,x.actor).size()).join();
                assertThrows(CompletionException.class,()->loot.guardian(stale).join());
                assertEquals(before,x.f.db.forGeneration(x.actor,1,c->ledger.findDeliveredByOwner(c,x.actor).size()).join());
            }
            assertEquals(n+1,x.journal.endless(x.actor,1,route,season).join().number());
        }
        x.f.restart();x.bind();bind();
        assertEquals(Ending.MORTAL_FREEDOM,season.refresh().join());
        var next=prepare(1).stage();
        assertEquals(8,next.number());
        assertEquals(2,next.lap());
        assertEquals(1.45,next.health(),1e-9);
        assertEquals(1.15,next.power(),1e-9);
        assertEquals(7,x.f.db.forGeneration(x.actor,1,c->ledger.endlessHistory(c,x.actor,cycle.id()).size()).join());
        var other=new Cycle("next",1);
        x.journal.council(x.actor,1,route,other,new Altar(null,Ending.MORTAL_FREEDOM),true).join();
        var fresh=new CouncilSeason(x.f.db,other,Set.of(Ending.MORTAL_FREEDOM));
        fresh.refresh().join();
        assertEquals(1,x.journal.endless(x.actor,1,route,fresh).join().number());
    }
    @Test void boundedDifficulty(){
        var many=new EndlessTower.Stage(Long.MAX_VALUE,GuardianTrial.ID);
        assertEquals(3,many.health());
        assertEquals(1.6,many.power());
    }
}

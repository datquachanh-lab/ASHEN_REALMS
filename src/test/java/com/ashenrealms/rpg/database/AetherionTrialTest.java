package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.AetherionTrial.Phase;
import com.ashenrealms.rpg.world.valthera.EternalCouncil.Cycle;
import com.ashenrealms.rpg.world.valthera.GuardianTrial.Member;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import java.nio.file.Path;
import java.util.*;
import java.util.concurrent.CompletionException;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

class AetherionTrialTest {
    final ValtheraJournalTest x=new ValtheraJournalTest();
    final UUID world=UUID.randomUUID(),boss=UUID.randomUUID();
    final Cycle season=new Cycle("trial",2);
    @BeforeEach void open(@TempDir Path dir)throws Exception{x.open(dir);}
    @AfterEach void close(){x.close();}
    Member member(long epoch,long gen,int level){
        return new Member(new Life(new SessionKey(x.actor,epoch),1,world),gen,level);
    }
    AetherionTrial ready(FrontierRoute route,Member... members){
        return AetherionTrial.prepare(x.rules,x.journal,route,season,AetherionTrial.WORLD,world,
                List.of(members),300).join();
    }
    @Test void rejectsStaleAndUnqualifiedRosters(){
        var a=member(1,1,50);
        assertThrows(IllegalArgumentException.class,()->ready(null,a,a));
        assertThrows(IllegalArgumentException.class,()->ready(null,member(1,1,49)));
        assertThrows(IllegalArgumentException.class,()->AetherionTrial.prepare(x.rules,x.journal,null,
                season,"floor_07_aetherion",world,List.of(a),300));
        assertThrows(CompletionException.class,()->ready(null,a));
        assertThrows(CompletionException.class,()->ready(null,member(1,2,50)));
    }
    @Test void realCombatSinkOwnsPhaseCapsAndIgnoresForeignHealth()throws Exception{
        var route=x.earnSeals();
        var a=member(7,1,50);
        var trial=ready(route,a);
        trial.begin(boss,List.of(a));
        var clock=new CombatClock(()->0L);
        var registry=new NonPlayerCombatRegistry(clock);
        var sink=new MobCombatSink(registry,clock);
        var target=new CombatTarget.NonPlayerTarget(boss,world.toString(),1,TargetKind.BOSS);
        registry.spawn(target,trial.hp(),780,74,67);
        var tick=new java.util.concurrent.atomic.AtomicLong(4);
        registry.bindAetherion(target,trial,()->List.of(a),tick::get);
        assertThrows(IllegalStateException.class,()->registry.bindAetherion(target,trial,()->List.of(a),tick::get));
        assertEquals(0,sink.apply(target,9999,25,false,true,false,false,UUID.randomUUID(),false,true,true).hp());
        assertEquals(780,registry.snapshot(target).orElseThrow().poise());
        assertEquals(0,sink.apply(target,9999,25,false).hp());
        for(int i=2;i>=0;i--){
            assertEquals(100,sink.apply(target,9999,4,false,true,false,false,x.actor,false,true,true).hp());
            assertEquals(0,sink.apply(target,9999,4,false,true,false,false,x.actor,false,true,true).hp());
            MobEntityHealth.observed(registry,target,299);
            assertEquals(i*100,trial.hp());
            assertEquals(trial.hp(),registry.snapshot(target).orElseThrow().hp());
            tick.incrementAndGet();
        }
        assertFalse(registry.alive(target));
        assertEquals(1,trial.record().join());
        registry.despawn(target);
        var replacement=new CombatTarget.NonPlayerTarget(boss,world.toString(),2,TargetKind.BOSS);
        registry.spawn(replacement,300,780,74,67);
        assertEquals(0,sink.apply(target,9999,4,false).hp());
        assertEquals(300,sink.apply(replacement,9999,4,false).hp());
    }
    @Test void sealedRunHonorsPhasesAndRestartWithoutVoting()throws Exception{
        var route=x.earnSeals();
        var a=member(1,1,50);
        var roster=List.of(a);
        var fight=ready(route,a);
        assertThrows(IllegalStateException.class,()->fight.begin(boss,List.of(member(2,1,50))));
        fight.begin(boss,roster);
        var pos=Map.of(a,AetherionArena.CENTER);
        assertNull(fight.tick(boss,0,pos).cue());
        double hp=fight.hp();
        assertEquals(0,fight.strike(UUID.randomUUID(),a,1000,1,roster));
        assertEquals(0,fight.strike(boss,a,Double.NaN,1,roster));
        assertEquals(0,fight.strike(boss,member(2,1,50),1000,1,roster));
        assertEquals(hp,fight.hp());
        assertEquals(AetherionArena.Move.MARK,fight.tick(boss,20,pos).cue().move());
        assertEquals(hp/3,fight.strike(boss,a,10000,21,roster),1e-6);
        assertEquals(Phase.FRACTURE,fight.phase());
        assertEquals(0,fight.strike(boss,a,10000,21,roster));
        assertNull(fight.tick(boss,21,pos).cue());
        assertEquals(AetherionArena.Move.CROSS,fight.tick(boss,41,pos).cue().move());
        assertFalse(fight.tick(boss,56,pos).impact());
        assertThrows(IllegalStateException.class,fight::record);
        assertTrue(AetherionTrial.proof(x.journal,season,x.actor,1).join().isEmpty());
        fight.strike(boss,a,10000,57,roster);
        assertEquals(Phase.CORE,fight.phase());
        assertNull(fight.tick(boss,57,pos).cue());
        assertEquals(AetherionArena.Move.PULSE,fight.tick(boss,77,pos).cue().move());
        assertEquals(roster,fight.tick(boss,117,pos).victims());
        assertTrue(fight.tick(boss,117,pos).victims().isEmpty());
        fight.strike(boss,a,10000,118,roster);
        assertEquals(Phase.DEFEATED,fight.phase());
        assertEquals(0,fight.hp());
        assertEquals(0,fight.strike(boss,a,1,119,roster));
        assertEquals(1,fight.record().join());
        assertEquals(0,fight.record().join());
        x.f.restart();x.bind();
        var receipt=AetherionTrial.proof(x.journal,season,x.actor,1).join().orElseThrow();
        assertEquals(boss,receipt.boss());
        assertEquals(x.actor,receipt.owner());
        assertEquals(1,receipt.generation());
        assertTrue(AetherionTrial.proof(x.journal,new Cycle("later",2),x.actor,1).join().isEmpty());
        assertThrows(CompletionException.class,()->AetherionTrial.proof(x.journal,season,x.actor,2).join());
        assertTrue(x.journal.councilGuide(x.actor,1,route,season).join().canVote());
        var stale=ready(route,a);
        stale.begin(boss,roster);
        assertEquals(0,stale.strike(boss,a,1000,1,List.of(member(2,1,50))));
        assertEquals(Phase.ABORTED,stale.phase());
        assertThrows(IllegalStateException.class,stale::record);
        assertEquals(receipt,AetherionTrial.proof(x.journal,season,x.actor,1).join().orElseThrow());
    }
}

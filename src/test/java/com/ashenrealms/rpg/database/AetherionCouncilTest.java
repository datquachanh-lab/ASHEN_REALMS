package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.listeners.CouncilGuide;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.EternalCouncil.*;
import com.ashenrealms.rpg.world.valthera.GuardianTrial.Member;
import java.nio.file.Path;
import java.util.*;
import java.util.concurrent.CompletionException;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;

import static org.junit.jupiter.api.Assertions.*;

class AetherionCouncilTest {
    final UUID world=UUID.randomUUID();
    final ValtheraJournalTest x=new ValtheraJournalTest();
    final Cycle season=new Cycle("raid114",2);
    static final Altar VOTE=new Altar(null,Ending.MORTAL_FREEDOM);
    @AfterEach void close(){x.close();}
    Member member(UUID id){return new Member(new Life(new SessionKey(id,123),1,world),1,50);}
    ValtheraJournal gated(){
        return new ValtheraJournal(x.f.db,x.rules,x.f.manager::syncCachedGold,true);
    }
    AetherionTrial clear(FrontierRoute route,Cycle cycle,List<Member> players,boolean heal){
        var trial=AetherionTrial.prepare(x.rules,gated(),route,cycle,AetherionTrial.WORLD,world,players,300).join();
        UUID boss=UUID.randomUUID();
        trial.begin(boss,players);
        for(int i=1;i<=3;i++){
            assertTrue(trial.strike(boss,players.getFirst(),9999,i,players)>0);
            if(i==1 && heal)trial.support(players.getLast(),players.getFirst(),30);
        }
        assertEquals(AetherionTrial.Phase.DEFEATED,trial.phase());
        return trial;
    }
    @Test void fullRosterRollbackSupportAndSeasonBoundVote(@TempDir Path dir)throws Exception{
        // Each participant earns all seven seals independently in the same test database.
        var roster=new ArrayList<Member>();
        for(int i=0;i<4;i++){
            var peer=new ValtheraJournalTest();
            try{
                peer.open(dir);
                peer.earnSeals();
                roster.add(member(peer.actor));
            }finally{peer.close();}
        }
        x.open(dir);
        var route=x.earnSeals();
        roster.add(member(x.actor));
        var journal=gated();
        var first=roster.getFirst().owner();
        var guide=journal.councilGuide(first,1,route,season).join();
        assertTrue(guide.needsRaid());
        assertFalse(guide.canVote());
        assertTrue(CouncilGuide.lines(season,guide,null).stream().anyMatch(s->s.contains("Aetherion")));
        assertTrue(CouncilGuide.lines(season,guide,null).stream().noneMatch(s->s.contains("Shift")));
        for(var choice:Ending.values()){
            var r=journal.council(first,1,route,season,new Altar(null,choice),true).join();
            assertTrue(r.needsRaid());
            assertFalse(r.recorded() || r.accountVoted());
        }
        assertTrue(journal.council(first,1,null,season,new Altar(Faction.DAWN_COVENANT,null),true).join().recorded());
        var fight=clear(route,season,roster,true);
        x.f.db.executeSync(c->{
            try(var s=c.createStatement()){
                s.execute("""
                  CREATE TRIGGER reject_second BEFORE INSERT ON item_tx_ledger
                  WHEN NEW.action='AETHERION_V1/raid114' AND EXISTS
                    (SELECT 1 FROM item_tx_ledger WHERE action=NEW.action)
                  BEGIN SELECT RAISE(ABORT,'second raid receipt'); END
                  """);
            }
            return null;
        });
        var failure=assertThrows(CompletionException.class,()->fight.record().join());
        assertTrue(failure.getCause().getMessage().contains("second raid receipt"),failure::toString);
        assertEquals(0,x.f.scalar("SELECT count(*) FROM item_tx_ledger WHERE action='AETHERION_V1/raid114'"));
        x.f.db.executeSync(c->{try(var s=c.createStatement()){s.execute("DROP TRIGGER reject_second");}return null;});
        assertTrue(journal.council(first,1,route,season,VOTE,true).join().needsRaid());
        var win=clear(route,season,roster,true);
        var one=win.record();
        var two=win.record();
        assertEquals(2,one.join()+two.join());
        var attack=AetherionTrial.proof(journal,season,first,1).join().orElseThrow();
        var heal=AetherionTrial.proof(journal,season,x.actor,1).join().orElseThrow();
        assertEquals(attack.encounter(),heal.encounter());
        assertEquals(attack.boss(),heal.boss());
        assertEquals(x.actor,heal.owner());
        for(var idle:roster.subList(1,4)){
            assertTrue(AetherionTrial.proof(journal,season,idle.owner(),1).join().isEmpty());
            assertTrue(journal.council(idle.owner(),1,route,season,VOTE,true).join().needsRaid());
        }
        assertTrue(journal.councilGuide(first,1,route,season).join().canVote());
        assertFalse(journal.council(first,1,route,season,VOTE,false).join().recorded());
        assertTrue(journal.council(first,1,route,season,VOTE,true).join().recorded());
        assertFalse(journal.council(first,1,route,season,VOTE,true).join().recorded());
        var winner=journal.council(x.actor,1,route,season,VOTE,true).join();
        assertEquals(VOTE.choice(),winner.winner());
        assertEquals(Map.of(VOTE.choice(),2),winner.counts());
        x.f.restart();x.bind();
        var later=gated();
        var view=later.councilGuide(roster.get(2).owner(),1,route,season).join();
        assertEquals(winner.winner(),view.winner());
        assertFalse(view.canVote() || view.needsRaid());
        assertTrue(later.councilGuide(first,1,route,new Cycle("next",2)).join().needsRaid());
        assertThrows(CompletionException.class,()->later.council(first,2,route,season,VOTE,true).join());
    }

    @Test void fourEndingsAndHistoricalBallot(@TempDir Path dir)throws Exception{
        x.open(dir);
        var route=x.earnSeals();
        assertTrue(x.journal.council(x.actor,1,route,season,VOTE,true).join().recorded());
        var old=gated().council(x.actor,1,route,season,new Altar(null,Ending.DIVINE_ASCENSION),true).join();
        assertFalse(old.needsRaid() || old.recorded() || old.canVote());
        assertEquals(VOTE.choice(),old.vote());
        assertTrue(AetherionTrial.proof(gated(),season,x.actor,1).join().isEmpty());
        for(var choice:Ending.values()){
            var cycle=new Cycle("conclusion_"+choice.ordinal(),1);
            var ballot=new Altar(null,choice);
            assertTrue(gated().council(x.actor,1,route,cycle,ballot,true).join().needsRaid());
            assertEquals(1,clear(route,cycle,List.of(member(x.actor)),false).record().join());
            var result=gated().council(x.actor,1,route,cycle,ballot,true).join();
            assertEquals(choice,result.winner());
            assertTrue(result.recorded());
        }
    }
}

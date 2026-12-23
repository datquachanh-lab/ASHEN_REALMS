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

class ValtheraReputationTest {
    ValtheraJournalTest x=new ValtheraJournalTest();
    FrontierRoute route;
    FactionReputation rep;
    ValtheraLoot loot;
    UUID id;
    @BeforeEach void open(@TempDir Path dir)throws Exception{
        x.open(dir);
        id=x.actor;
        route=x.earnSeals();
        bind();
    }
    void bind(){
        rep=new FactionReputation(x.f.db);
        loot=new ValtheraLoot(x.f.db,x.rules,x.f.manager,route.forest(),route.mines(),route,rep);
    }
    @AfterEach void close(){x.close();}
    void join(){
        assertTrue(x.journal.council(id,1,route,new Cycle("qa",5),new Altar(Faction.DRAGON_THRONE,null),true).join().recorded());
    }
    FactionReputation.Standing view(){return rep.view(id,1,7,null).join();}
    ValtheraLoot.Kill hunt(int n,String name){
        var mob=route.floor(n).book().require(route.floor(n).worldName(),name).mob();
        return new ValtheraLoot.Kill(UUID.randomUUID(),id,1,name,mob.maxLevel(),50);
    }
    @Test void onlyNewKillReceiptsAfterPledgeCount()throws Exception{
        var first=hunt(7,"aetherion_astral_stag");
        loot.settle(first).join();
        assertNull(view().faction());
        join();
        assertFalse(loot.settle(first).join().creditedNow());
        loot.settle(hunt(4,Heritage.PREY)).join();
        loot.settle(hunt(7,"aetherion_astral_sphinx")).join();
        assertEquals(0,view().hunts());
        for(int n=1;n<=6;n++){
            var k=hunt(7,"aetherion_astral_stag");
            assertTrue(loot.settle(k).join().creditedNow());
            assertFalse(loot.settle(k).join().creditedNow());
            assertEquals(Math.min(n,5),view().hunts());
            assertEquals(n<5?0:10,view().points());
        }
        var region=route.floor(7);
        var m=new Member(new Life(new SessionKey(id,77),1,UUID.randomUUID()),1,50);
        var roster=List.of(new Entry(m,new Valthera.Point(region.arena().x(),region.arena().z())));
        for(int i=0;i<2;i++){
            var trial=GuardianTrial.prepare(x.rules,x.journal,roster,region,route.forest(),route).join();
            var k=hunt(7,region.guardian().id());
            trial.begin(k.encounter(),List.of(m));
            var win=trial.finish(k,m.life(),List.of(m)).getFirst();
            assertTrue(loot.guardian(win).join().creditedNow());
            assertFalse(loot.guardian(win).join().creditedNow());
            assertEquals(1,view().guardians());
            assertEquals(35,view().points());
        }
        x.f.restart();x.bind();bind();
        assertEquals(35,view().points());
        var personal=rep.personal(id,1).join();
        assertEquals(Set.of(7),personal.creditedFloors());
        assertEquals(35,personal.standing().points());
        assertEquals(5,personal.standing().hunts());
        assertThrows(UnsupportedOperationException.class,()->personal.creditedFloors().clear());
    }
    @Test void personalReadCannotOfferOrConfirmDonationOrCrossGeneration(){
        assertNull(rep.personal(id,1).join().standing().faction());
        join();add(12);
        long initial=balance();
        var quote=view().quote();
        var current=rep.personal(id,1).join();
        assertNull(current.standing().quote());
        assertFalse(current.standing().paid());
        assertEquals(rep.snapshotDay(),current.date().toEpochDay());
        assertTrue(current.creditedFloors().isEmpty());
        assertThrows(CompletionException.class,()->rep.personal(id,2).join());
        assertEquals(initial,balance());
        assertTrue(rep.view(id,1,7,quote).join().paid());
        var after=rep.personal(id,1).join();
        assertTrue(after.standing().donated());
        assertEquals(5,after.standing().points());
        assertEquals(after,rep.personal(id,1).join());
        assertEquals(initial-4,balance());
    }
    void add(long count){
        x.f.db.forGeneration(id,1,c->{x.f.wallet.credit(c,id,"mat_floor_13",count);return null;}).join();
    }
    long balance(){
        return x.f.db.forGeneration(id,1,c->x.f.wallet.getBalance(c,id,"mat_floor_13")).join();
    }
    @Test void confirmationCannotCrossGenerationDayBalanceOrDesk()throws Exception{
        join();add(12);
        var stale=view().quote();
        add(1);
        long initial=balance();
        assertFalse(rep.view(id,1,7,stale).join().paid());
        var fresh=view().quote();
        assertFalse(rep.view(id,1,6,fresh).join().paid());
        assertFalse(rep.view(id,1,7,new FactionReputation.Quote(id,1,fresh.faction(),fresh.day()-1,7,initial)).join().paid());
        assertThrows(CompletionException.class,()->rep.view(id,2,7,fresh).join());
        assertEquals(initial,balance());
        var a=rep.view(id,1,7,fresh);
        var b=rep.view(id,1,7,fresh);
        assertNotEquals(a.join().paid(),b.join().paid());
        assertEquals(initial-4,balance());
        x.f.restart();x.bind();bind();
        assertEquals(5,view().points());
        assertTrue(rep.view(id,1,1,null).join().donated());
        assertFalse(rep.view(id,1,7,fresh).join().paid());
        assertEquals(initial-4,balance());
    }
    @Test void verifiedDonationAppearsInGuildWithoutSecondDebit()throws Exception{
        join();add(4);
        assertTrue(rep.view(id,1,7,view().quote()).join().paid());
        long after=balance();
        x.f.restart();x.bind();bind();
        var session=x.f.manager.sessions().beginSession(id);
        x.f.manager.loadPlayer(id,"QA",session.sessionEpoch()).join().orElseThrow();
        var manager=new com.ashenrealms.rpg.character.GuildManager(x.f.db,x.f.manager);
        var leader=new com.ashenrealms.rpg.character.GuildManager.Member(session,1);
        assertTrue(manager.create(leader,"Dragon").join());
        var guild=com.ashenrealms.rpg.character.GuildManager.parse(x.f.manager.getCached(id).orElseThrow().getGuildId());
        var report=manager.reputation(leader,guild).join();
        assertEquals(0,report.unpledged());
        assertEquals(1,report.factions().size());
        assertEquals(5,report.factions().get(Faction.DRAGON_THRONE).points());
        assertEquals(report,manager.reputation(leader,guild).join());
        assertEquals(after,balance());
        assertEquals(5,view().points());
    }
    @Test void failedReceiptRollsBackWallet(){
        join();add(5);
        var q=view().quote();
        x.f.db.forGeneration(id,1,c->{
            try(var stmt=c.createStatement()){
                stmt.execute("CREATE TRIGGER qa_fail_reputation BEFORE INSERT ON item_tx_ledger WHEN NEW.action='FACTION_REPUTATION_V1' BEGIN SELECT RAISE(ABORT,'test'); END");
            }
            return null;
        }).join();
        assertThrows(CompletionException.class,()->rep.view(id,1,7,q).join());
        assertEquals(q.balance(),balance());
        assertFalse(view().donated());
        assertEquals(0,view().points());
    }
}

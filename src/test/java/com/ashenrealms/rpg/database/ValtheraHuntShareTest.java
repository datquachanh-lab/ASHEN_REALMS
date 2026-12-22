package com.ashenrealms.rpg.database;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.HuntShare.Member;
import com.ashenrealms.rpg.classes.PlayerClass;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;
import java.nio.file.Path;
import java.util.*;
import java.util.concurrent.CompletionException;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraHuntShareTest {
    final GenerationIdentityTest f=new GenerationIdentityTest();
    final List<UUID> ids=new ArrayList<>();
    Valthera rules;
    ValtheraLoot service;
    @BeforeEach void open(@TempDir Path dir)throws Exception{
        f.dir=dir;f.open();
        rules=Valthera.load();
        service=new ValtheraLoot(f.db,rules,f.manager);
        for(int i=0;i<5;i++){
            var id=UUID.randomUUID();
            ids.add(id);
            var row=f.fresh(id);
            row.setPlayerClass(PlayerClass.VANGUARD);
            row.setTutorialCompleted(true);
            assertTrue(f.db.forCharacter(id,c->f.players.insert(c,row)).join());
        }
    }
    @AfterEach void close(){f.close();}
    Member peer(int i){return new Member(ids.get(i),1,1);}
    ValtheraLoot.Kill wolf(){return new ValtheraLoot.Kill(UUID.randomUUID(),ids.getFirst(),1,"valthera_ashen_wolf",1,1);}
    long xp(int i){var id=ids.get(i);return f.db.forGeneration(id,1,c->f.players.findByUuid(c,id).orElseThrow().getXp()).join();}
    @Test void readOnlyHistorySeparatesOwnerDropsFromSharedXpAfterRestart()throws Exception{
        var kill=wolf();
        var ack=service.settleHunt(kill,null,List.of(peer(1))).join();
        var owner=service.huntHistory(ids.get(0),1).join();
        var mate=service.huntHistory(ids.get(1),1).join();
        assertEquals(List.of(new ValtheraLoot.HuntEntry(kill.encounter(),kill.mob(),1,false,13,ack.gold(),ack.materials())),owner);
        assertEquals(List.of(new ValtheraLoot.HuntEntry(kill.encounter(),kill.mob(),1,true,12,0,Map.of())),mate);
        assertTrue(service.huntHistory(ids.get(2),1).join().isEmpty());
        assertThrows(CompletionException.class,()->service.huntHistory(ids.get(1),2).join());
        f.restart();
        var again=new ValtheraLoot(f.db,rules,f.manager);
        assertEquals(owner,again.huntHistory(ids.get(0),1).join());
        assertEquals(mate,again.huntHistory(ids.get(1),1).join());
        assertEquals(13,xp(0));assertEquals(12,xp(1));
        assertEquals(2,f.scalar("select count(*) from item_tx_ledger"));
    }
    @Test void historyRejectsDamagedSourceEvenIfShareStillIntact() {
        service.settleHunt(wolf(),null,List.of(peer(1))).join();
        f.db.forGeneration(ids.getFirst(),1,c->{
            try(var st=c.createStatement()){
                return st.executeUpdate("UPDATE item_tx_ledger SET payload_hash='invalid' WHERE action='VALTHERA_MATERIALS_V1'");
            }
        }).join();
        for(int i:List.of(0,1))assertThrows(CompletionException.class,()->service.huntHistory(ids.get(i),1).join());
    }
    @Test void historyIsBoundedAndNewestFirst(){
        var recent=new ArrayList<UUID>();
        for(int i=0;i<6;i++){
            var kill=wolf();
            service.settleHunt(kill,null,List.of(peer(1))).join();
            recent.addFirst(kill.encounter());
        }
        for(int i:List.of(0,1))assertEquals(recent.subList(0,5),service.huntHistory(ids.get(i),1).join()
                .stream().map(ValtheraLoot.HuntEntry::encounter).toList());
    }
    @Test void orphanGuardianNeverBecomesSoloOrSharedHunt() throws Exception {
        var owner=ids.getFirst();
        var before=f.db.forGeneration(owner,1,c->f.players.findByUuid(c,owner).orElseThrow()).join();
        var kill=new ValtheraLoot.Kill(UUID.randomUUID(),owner,1,GuardianTrial.ID,8,1);
        for(var attempt:List.of(service.settleHunt(kill,null), service.settleHunt(kill,null,List.of()),
                service.settleHunt(kill,null,List.of(peer(1))))){
            var failure=assertThrows(CompletionException.class,attempt::join);
            assertInstanceOf(IllegalArgumentException.class,failure.getCause());
            assertEquals("Trial required",failure.getCause().getMessage());
        }
        assertEquals(0,f.scalar("select count(*) from item_tx_ledger"));
        assertTrue(f.db.forGeneration(owner,1,c->f.wallet.getAllBalances(c,owner)).join().isEmpty());
        var after=f.db.forGeneration(owner,1,c->f.players.findByUuid(c,owner).orElseThrow()).join();
        assertEquals(before.getLevel(),after.getLevel());
        assertEquals(before.getXp(),after.getXp());
        assertEquals(before.getGold(),after.getGold());
        assertEquals(0,xp(1));
    }
    @Test void replayAfterRestartDoesNotCreditAnotherTeam()throws Exception{
        var kill=wolf();
        var ack=service.settleHunt(kill,null,List.of(peer(1),peer(2))).join();
        assertTrue(ack.creditedNow());
        assertEquals(9,ack.xp());
        assertEquals(9,xp(0));assertEquals(8,xp(1));assertEquals(8,xp(2));
        assertEquals(0,xp(3));
        for(var id:ids.subList(1,3))f.db.forGeneration(id,1,c->{
            assertEquals(0,f.players.findGold(c,id).orElseThrow());
            assertTrue(f.wallet.getAllBalances(c,id).isEmpty());
            var tx=f.ledger.findDeliveredByOwner(c,id);
            assertEquals(1,tx.size());
            assertTrue(tx.getFirst().intact());
            assertEquals("PARTY_HUNT_XP_V1",tx.getFirst().action());
            assertTrue(tx.getFirst().payloadJson().contains(ack.receipt().toString()));
            return null;
        }).join();
        f.restart();
        var restarted=new ValtheraLoot(f.db,rules,f.manager);
        assertFalse(restarted.settleHunt(kill,null,List.of(peer(4))).join().creditedNow());
        assertFalse(restarted.settle(kill).join().creditedNow());
        assertEquals(0,xp(4));assertEquals(8,xp(1));assertEquals(9,xp(0));
    }
    @Test void faultOnKillerReceiptRollsBackCompanionXp()throws Exception{
        f.db.executeSync(c->{try(var s=c.createStatement()){
            s.execute("CREATE TEMP TRIGGER abort_kill BEFORE INSERT ON item_tx_ledger WHEN NEW.action='VALTHERA_MATERIALS_V1' BEGIN SELECT RAISE(ABORT,'halt after shares'); END");
        }return null;});
        var err=assertThrows(CompletionException.class,()->service.settleHunt(wolf(),null,List.of(peer(1),peer(2))).join());
        assertTrue(err.getCause().toString().contains("halt after shares"),err.toString());
        for(int i=0;i<5;i++)assertEquals(0,xp(i));
        assertEquals(0,f.scalar("select count(*) from item_tx_ledger"));
        assertFalse(f.db.requiresReconciliation());
    }
    @Test void staleDuplicateOrForeignNeverWrites()throws Exception{
        assertThrows(IllegalArgumentException.class,()->service.settleHunt(wolf(),null,List.of(peer(1),peer(1))));
        assertThrows(IllegalArgumentException.class,()->service.settleHunt(wolf(),null,List.of(peer(0))));
        assertThrows(CompletionException.class,()->service.settleHunt(wolf(),null,List.of(new Member(ids.get(1),2,1))).join());
        assertThrows(CompletionException.class,()->service.settleHunt(new ValtheraLoot.Kill(UUID.randomUUID(),ids.getFirst(),1,
                GuardianTrial.ID,8,1),null,List.of(peer(1))).join());
        assertEquals(0,f.scalar("select count(*) from item_tx_ledger"));
        assertEquals(0,xp(0));assertEquals(0,xp(1));
    }
    @Test void distanceAndLevelCaps(){
        assertTrue(HuntShare.nearby(10,5,1024));
        assertFalse(HuntShare.nearby(10,4,100));
        assertFalse(HuntShare.nearby(10,11,1024.01));
        assertFalse(HuntShare.nearby(50,50,0));
        assertFalse(HuntShare.nearby(10,10,Double.NaN));
    }
    @Test void competingRequestsPayOnePool()throws Exception{
        var kill=wolf();
        var peers=List.of(peer(1),peer(2),peer(3),peer(4));
        var a=service.settleHunt(kill,null,peers);
        var b=service.settleHunt(kill,null,peers);
        assertNotEquals(a.join().creditedNow(),b.join().creditedNow());
        for(int i=0;i<5;i++)assertEquals(5,xp(i));
        assertEquals(5,f.scalar("select count(*) from item_tx_ledger"));
    }
}

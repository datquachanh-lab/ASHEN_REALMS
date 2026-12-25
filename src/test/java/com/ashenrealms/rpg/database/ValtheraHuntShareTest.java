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
    private int meadow(ValtheraJournal journal,int index){
        return journal.visit(ids.get(index),1,"npc_world_01_quest").join().counts().get("meadow");
    }
    private void startMeadow(ValtheraJournal journal){
        for(int i=0;i<2;i++)
            assertEquals(1,journal.visit(ids.get(i),1,"npc_world_01_quest").join().completed());
    }
    @Test void oneKillPaysTwoPlayersButOnlyAdvancesTheKillersJournalEvenAfterReplay()throws Exception{
        var journal=new ValtheraJournal(f.db,rules,f.manager::syncCachedGold);
        startMeadow(journal);
        int initial=f.scalar("select count(*) from item_tx_ledger");
        long ownerXp=xp(0),mateXp=xp(1);
        var kill=wolf();
        var result=service.settleHunt(kill,null,List.of(peer(1))).join();
        assertTrue(result.creditedNow());
        f.restart();
        var restored=new ValtheraLoot(f.db,rules,f.manager);
        assertFalse(restored.settleHunt(kill,null,List.of(peer(1))).join().creditedNow());
        var reopened=new ValtheraJournal(f.db,rules,f.manager::syncCachedGold);
        assertEquals(1,meadow(reopened,0));
        assertEquals(0,meadow(reopened,1));
        assertEquals(initial+3,f.scalar("select count(*) from item_tx_ledger"));
        assertEquals(ownerXp+13,xp(0));
        assertEquals(mateXp+12,xp(1));
        for(int i=0;i<2;i++){
            var entries=restored.huntHistory(ids.get(i),1).join();
            assertEquals(1,entries.size());
            assertEquals(kill.encounter(),entries.getFirst().encounter());
        }
    }
    @Test void journalWriteFailureRollsBackBothSharesAndOwnerWallet()throws Exception{
        var journal=new ValtheraJournal(f.db,rules,f.manager::syncCachedGold);
        startMeadow(journal);
        int initial=f.scalar("select count(*) from item_tx_ledger");
        var id=ids.getFirst();
        long ownerXp=xp(0),mateXp=xp(1);
        var gold=f.db.forGeneration(id,1,c->f.players.findGold(c,id).orElseThrow()).join();
        var wallet=f.db.forGeneration(id,1,c->f.wallet.getAllBalances(c,id)).join();
        f.db.executeSync(c->{try(var s=c.createStatement()){
            s.execute("CREATE TEMP TRIGGER reject_page BEFORE INSERT ON item_tx_ledger WHEN NEW.action='VALTHERA_QUEST_V1' BEGIN SELECT RAISE(ABORT,'reject hunt page'); END");
        }return null;});
        var failure=assertThrows(CompletionException.class,()->service.settleHunt(wolf(),null,List.of(peer(1))).join());
        assertTrue(failure.getCause().toString().contains("reject hunt page"),failure.toString());
        assertEquals(initial,f.scalar("select count(*) from item_tx_ledger"));
        assertEquals(ownerXp,xp(0));
        assertEquals(mateXp,xp(1));
        assertEquals(gold,f.db.forGeneration(id,1,c->f.players.findGold(c,id).orElseThrow()).join());
        assertEquals(wallet,f.db.forGeneration(id,1,c->f.wallet.getAllBalances(c,id)).join());
        for(int i=0;i<2;i++){
            assertEquals(0,meadow(journal,i));
            assertTrue(service.huntHistory(ids.get(i),1).join().isEmpty());
        }
    }
    @Test void walletSeparatesFoundersStockAndRejectsStaleGeneration() throws Exception {
        var owner=ids.getFirst();
        f.db.forGeneration(owner,1,c->{
            f.wallet.credit(c,owner,"guild/"+UUID.randomUUID()+"/stone_t3",72);
            f.wallet.credit(c,owner,"stone_t3",8);
            f.wallet.credit(c,owner,"mat_floor_14",3);
            return null;
        }).join();
        var view=service.huntWallet(owner,1).join();
        assertEquals(Map.of("stone_t3",8L,"mat_floor_14",3L),view.items());
        assertThrows(UnsupportedOperationException.class,()->view.items().clear());
        assertTrue(service.huntWallet(ids.get(1),1).join().items().isEmpty());
        assertThrows(CompletionException.class,()->service.huntWallet(owner,2).join());
        assertThrows(CompletionException.class,()->service.huntWallet(owner,0).join());
        assertEquals(0,f.scalar("select count(*) from item_tx_ledger"));
        assertEquals(83,f.scalar("select sum(quantity) from material_balances"));
    }
    @Test void persistedWalletMatchesPersonalHistoryAfterPartyHuntAndRestart() throws Exception {
        var kill=wolf();
        var reward=service.settleHunt(kill,null,List.of(peer(1))).join();
        f.restart();
        var restored=new ValtheraLoot(f.db,rules,f.manager);
        var killer=restored.huntWallet(ids.getFirst(),1).join();
        var mate=restored.huntWallet(ids.get(1),1).join();
        assertEquals(13,killer.xp());
        assertEquals(12,mate.xp());
        assertEquals(reward.gold(),killer.gold());
        assertEquals(0,mate.gold());
        assertTrue(mate.items().isEmpty());
        var expected=new TreeMap<String,Long>();
        reward.materials().forEach((k,v)->expected.put(k,v.longValue()));
        assertEquals(expected,killer.items());
        assertEquals(2,f.scalar("select count(*) from item_tx_ledger"));
    }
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
    private void support(int level){
        UUID id=ids.get(1);
        assertTrue(f.db.forGeneration(id,1,c->{
            var row=f.players.findByUuid(c,id).orElseThrow();
            row.setPlayerClass(PlayerClass.WARDEN);
            row.setLevel(level);
            return f.players.update(c,row);
        }).join());
    }
    @Test void wardenSinglePublicationHistoryAndRestart()throws Exception{
        support(1);
        var open=new ValtheraLoot(f.db,rules,f.manager,null,null,null,null,null,true,ValtheraLoot.LairPolicy.OPEN);
        var kill=wolf();
        var paid=open.settleWithShares(kill,null,List.of(peer(1))).join();
        var result=paid.finisher();
        assertEquals(13,result.xp());
        assertEquals(1,paid.shares().size());
        var share=paid.shares().getFirst();
        assertEquals(36,share.xp());
        assertEquals(result.gold(),share.gold());
        var extras=new TreeMap<String,Integer>();
        result.materials().forEach((k,n)->{if(BossFragments.tradable(k))extras.put(k,n);});
        assertEquals(extras,share.materials());
        assertTrue(open.settleWithShares(kill,null,List.of(peer(1))).join().shares().isEmpty());
        f.restart();
        var reopened=new ValtheraLoot(f.db,rules,f.manager);
        var wallet=reopened.huntWallet(ids.get(1),1).join();
        assertEquals(36,wallet.xp());
        assertEquals(result.gold(),wallet.gold());
        var stock=new TreeMap<String,Long>();
        extras.forEach((k,n)->stock.put(k,n.longValue()));
        assertEquals(stock,wallet.items());
        assertEquals(List.of(new ValtheraLoot.HuntEntry(kill.encounter(),kill.mob(),1,true,36,result.gold(),extras)),
                reopened.huntHistory(ids.get(1),1).join());
    }
    @Test void staleRosterDoesNotPayWardenOutsideLevelRange(){
        support(8);
        var paid=service.settleWithShares(wolf(),null,List.of(peer(1))).join();
        assertTrue(paid.shares().isEmpty());
        assertEquals(25,paid.finisher().xp());
        assertEquals(0,service.huntWallet(ids.get(1),1).join().gold());
        assertTrue(service.huntHistory(ids.get(1),1).join().isEmpty());
    }
}

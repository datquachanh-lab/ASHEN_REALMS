package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.character.CharacterManager;
import com.ashenrealms.rpg.database.*;
import com.ashenrealms.rpg.race.Race;
import java.nio.file.Path;
import java.util.*;
import java.util.concurrent.CompletionException;
import java.util.logging.Logger;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraLootTest {
    @TempDir Path dir;
    DatabaseManager db;
    ValtheraLoot loot;
    Valthera rules;
    CharacterManager manager;
    UUID owner = UUID.randomUUID(), encounter = UUID.randomUUID();
    MaterialWalletRepository wallet = new MaterialWalletRepository();
    ItemTransactionLedger ledger = new ItemTransactionLedger();

    @BeforeEach void setup() throws Exception {
        open();
        create(owner);
    }
    void open() throws Exception {
        db = new DatabaseManager(dir.resolve("loot.db").toFile(),DatabaseManager.identityMigrations(),Logger.getAnonymousLogger());
        db.initialize();
        manager=new CharacterManager(db,new CharacterRepository(),null,Logger.getAnonymousLogger());
        rules=Valthera.load();
        loot = new ValtheraLoot(db,rules,manager);
    }
    void create(UUID id) {
        var player = CharacterData.createNew(id,"QA",Race.HUMAN,1,123);
        assertTrue(db.forCharacter(id,c->new CharacterRepository().insert(c,player)).join());
    }
    @AfterEach void close() { db.shutdown(); }
    CharacterData saved(){
        return db.forGeneration(owner,1,c->new CharacterRepository().findByUuid(c,owner).orElseThrow()).join();
    }
    // Only seed completed quest pages in this isolated wallet fixture. The full journey
    // through crafting, upgrade, key and seal is covered by ValtheraJournalTest.
    GuardianTrial.Victory victory(ValtheraLoot.Kill k) {
        var id=k.owner();
        db.forGeneration(id,1,c->{
            String action="VALTHERA_QUEST_V1";
            for(int step=1;step<=4;step++){
                String key=action+"/"+id+"/1/step/"+step;
                var tx=UUID.nameUUIDFromBytes(key.getBytes(java.nio.charset.StandardCharsets.UTF_8));
                String json=new com.google.gson.Gson().toJson(rules.quests().reward(step));
                assertTrue(ledger.recordPendingDelivery(c,tx,id,action,json,key));
                assertTrue(ledger.markDelivered(c,tx));
            }
            return true;
        }).join();
        var journal=new ValtheraJournal(db,rules,manager::syncCachedGold);
        var session=new com.ashenrealms.rpg.combat.SessionKey(id,1);
        var life=new com.ashenrealms.rpg.skills.SkillPorts.Life(session,1,UUID.randomUUID());
        var m=new GuardianTrial.Member(life,1,k.playerLevel());
        var trial=GuardianTrial.prepare(rules,journal,List.of(new GuardianTrial.Entry(m,rules.arenaCenter()))).join();
        trial.begin(k.encounter(),List.of(m),10);
        return trial.finish(k,life,List.of(m),10).getFirst();
    }
    @Test void rawKillCannotPayEvenWithAKeyAndCanOnlyReadTheMatchingReceipt(){
        var k=kill(owner);
        var win=victory(k);
        assertThrows(CompletionException.class,()->loot.settle(k).join());
        assertThrows(CompletionException.class,()->loot.settle(k,new Random(1)).join());
        assertEquals(0,saved().getXp()+saved().getGold());
        assertTrue(balances(owner).isEmpty());
        assertTrue(loot.guardianReceipts(owner,1,null).join().isEmpty());
        var grant=loot.guardian(win).join();
        assertTrue(grant.creditedNow());
        var replay=loot.settle(k).join();
        assertEquals(new ValtheraLoot.Result(grant.receipt(),false,grant.materials(),grant.xp(),grant.gold()),replay);
        assertThrows(CompletionException.class,()->loot.settle(
                new ValtheraLoot.Kill(encounter,owner,1,GuardianTrial.ID,8,7)).join());
        assertEquals(grant.gold(),saved().getGold());
    }
    @Test void progressionInOneReceiptAndCache() {
        manager.loadPlayer(owner,"QA").join();
        var win=loot.guardian(victory(kill(owner))).join();
        assertEquals(1375,win.xp());
        assertTrue(win.gold()>=432 && win.gold()<=675);
        for(var row:List.of(saved(),manager.getCached(owner).orElseThrow())){
            assertEquals(win.gold(),row.getGold());
            assertEquals(4,row.getLevel());
            assertEquals(1375-100-Math.round(100*Math.pow(2,1.65))-Math.round(100*Math.pow(3,1.65)),row.getXp());
        }
    }
    @Test void legacyReceiptNeverBackfills(){
        var k=kill(owner);
        db.forGeneration(owner,1,c->{
            String action="VALTHERA_MATERIALS_V1";
            String json=new com.google.gson.Gson().toJson(Map.of("kill",k,"materials",Map.of()));
            assertTrue(ledger.recordPendingDelivery(c,k.transaction(),owner,action,json,action+"/"+encounter+"/"+owner+"/1"));
            assertTrue(ledger.markDelivered(c,k.transaction()));
            return true;
        }).join();
        var r=loot.settle(k).join();
        assertFalse(r.creditedNow());
        assertEquals(0,r.xp()+r.gold());
        assertEquals(0,saved().getGold()+saved().getXp());
        assertTrue(balances(owner).isEmpty());
    }
    @Test void cappedAndOverlevelled(){
        db.forGeneration(owner,1,c->{
            var repo=new CharacterRepository();
            var row=repo.findByUuid(c,owner).orElseThrow();
            row.setLevel(50);
            return repo.update(c,row);
        }).join();
        var result=loot.guardian(victory(new ValtheraLoot.Kill(encounter,owner,1,GuardianTrial.ID,8,50))).join();
        assertEquals(0,result.xp());
        assertEquals(0,saved().getXp());
        assertTrue(result.gold()>=22 && result.gold()<=34);
        assertEquals(result.gold(),saved().getGold());
    }
    ValtheraLoot.Kill kill(UUID id) {
        return new ValtheraLoot.Kill(encounter,id,1,"valthera_fallen_guardian",8,8);
    }
    Map<String,Long> balances(UUID id) {
        return db.forGeneration(id,1,c->wallet.getAllBalances(c,id)).join();
    }
    @Test void duplicateBeforeAndAfterRestart() throws Exception {
        var win=victory(kill(owner));
        var first = loot.guardian(win);
        var second = loot.guardian(win);
        var result = first.join();
        assertTrue(result.creditedNow());
        assertFalse(second.join().creditedNow());
        assertEquals(3,result.materials().size());
        db.shutdown();
        open();
        var replay = loot.settle(kill(owner)).join();
        assertFalse(replay.creditedNow());
        assertEquals(result.materials(),replay.materials());
        assertEquals(result.gold(),saved().getGold());
        assertEquals(result.gold(),replay.gold());
        assertEquals(result.xp(),replay.xp());
        assertEquals(4,saved().getLevel());
        var actual = balances(owner);
        result.materials().forEach((key,qty)->assertEquals(qty.longValue(),actual.get(key)));
        assertTrue(db.forGeneration(owner,1,c->ledger.findPendingByOwner(c,owner).isEmpty()).join());
    }
    List<GuardianTrial.Victory> team(int count){
        var journal=new ValtheraJournal(db,rules,manager::syncCachedGold);
        var world=UUID.randomUUID();
        var members=new ArrayList<GuardianTrial.Member>();
        for(int i=0;i<count;i++){
            UUID id=i==0?owner:UUID.randomUUID();
            if(i!=0)create(id);
            var m=victory(kill(id)).recipient();
            var life=new com.ashenrealms.rpg.skills.SkillPorts.Life(m.life().session(),1,world);
            members.add(new GuardianTrial.Member(life,1,m.level()));
        }
        var trial=GuardianTrial.prepare(rules,journal,members.stream()
                .map(m->new GuardianTrial.Entry(m,rules.arenaCenter())).toList()).join();
        trial.begin(encounter,members,10);
        for(var m:members)assertTrue(trial.damage(encounter,m,10));
        var winners=trial.finish(kill(owner),members.getFirst().life(),members,10);
        assertEquals(count,winners.size());
        return winners;
    }
    @Test void failedSecondGuardianRollsBackBoth(){
        var wins=team(2);
        var last=wins.getLast().recipient().owner();
        for(var win:wins)manager.loadPlayer(win.recipient().owner(),"QA").join();
        db.forGeneration(last,1,c->{wallet.credit(c,last,"stone_t1",Long.MAX_VALUE);return true;}).join();
        assertThrows(CompletionException.class,()->loot.guardianTeam(wins).join());
        assertFalse(db.requiresReconciliation());
        for(var win:wins){
            var id=win.recipient().owner();
            assertTrue(loot.guardianReceipts(id,1,encounter).join().isEmpty());
            var row=db.forGeneration(id,1,c->new CharacterRepository().findByUuid(c,id).orElseThrow()).join();
            assertEquals(0,row.getGold()+row.getXp());
            assertEquals(id.equals(last)?Map.of("stone_t1",Long.MAX_VALUE):Map.of(),balances(id));
        }
    }
    @Test void validateFullRosterAndReplayAfterReopen() throws Exception {
        var wins=team(5);
        assertThrows(CompletionException.class,()->loot.guardian(wins.getFirst()).join());
        assertThrows(CompletionException.class,()->loot.guardianTeam(wins.subList(0,4)).join());
        var duplicate=new ArrayList<>(wins);
        duplicate.set(4,wins.getFirst());
        assertThrows(CompletionException.class,()->loot.guardianTeam(duplicate).join());
        var first=loot.guardianTeam(wins);
        var second=loot.guardianTeam(wins.reversed());
        var results=first.join();
        assertEquals(5,results.size());
        assertTrue(results.values().stream().allMatch(ValtheraLoot.Result::creditedNow));
        assertTrue(second.join().values().stream().noneMatch(ValtheraLoot.Result::creditedNow));
        close();
        open();
        var replay=loot.guardianTeam(wins).join();
        results.forEach((id,r)->{
            assertEquals(r.receipt(),replay.get(id).receipt());
            assertFalse(replay.get(id).creditedNow());
            assertEquals(r.gold(),db.forGeneration(id,1,c->new CharacterRepository().findByUuid(c,id).orElseThrow().getGold()).join().longValue());
            assertEquals(1,loot.guardianReceipts(id,1,encounter).join().size());
        });
    }
    @Test void isolatedRecipientsAndConflicts() {
        UUID other = UUID.randomUUID();
        create(other);
        var first = loot.guardian(victory(kill(owner))).join();
        assertTrue(balances(other).isEmpty());
        assertNotEquals(first.receipt(),loot.guardian(victory(kill(other))).join().receipt());
        var before = balances(owner);
        assertThrows(CompletionException.class,()->loot.settle(new ValtheraLoot.Kill(
                encounter,owner,1,"valthera_armored_warbear",8,8)).join());
        assertThrows(CompletionException.class,()->loot.settle(new ValtheraLoot.Kill(
                UUID.randomUUID(),owner,2,"valthera_armored_warbear",8,8)).join());
        assertEquals(before,balances(owner));
    }
    @Test void overflowRollsBackLedgerAndWallet() {
        manager.loadPlayer(owner,"QA").join();
        db.forGeneration(owner,1,c->{ wallet.credit(c,owner,"stone_t1",Long.MAX_VALUE); return true; }).join();
        var before = balances(owner);
        var win=victory(kill(owner));
        assertThrows(CompletionException.class,()->loot.guardian(win).join());
        assertEquals(before,balances(owner));
        for(var row:List.of(saved(),manager.getCached(owner).orElseThrow())){
            assertEquals(1,row.getLevel());
            assertEquals(0,row.getGold()+row.getXp());
        }
        assertTrue(db.forGeneration(owner,1,c->ledger.findByTxId(c,kill(owner).transaction()).isEmpty()).join());
    }
    @Test void emptyRollCannotReroll() {
        var kill = new ValtheraLoot.Kill(encounter,owner,1,"valthera_armored_warbear",8,19);
        var empty = loot.settle(kill,new Random(1) {
            @Override public double nextDouble(double bound) { return 99; }
        }).join();
        assertTrue(empty.materials().isEmpty());
        var again = loot.settle(kill,new Random(2) {
            @Override public double nextDouble(double bound) { throw new AssertionError("reroll"); }
        }).join();
        assertFalse(again.creditedNow());
        assertTrue(balances(owner).isEmpty());
    }
}

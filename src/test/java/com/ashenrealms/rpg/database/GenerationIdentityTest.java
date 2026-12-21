package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.character.*;
import com.ashenrealms.rpg.character.recovery.CharacterRecoveryLog;
import com.ashenrealms.rpg.crafting.TransactionCoordinator;
import com.ashenrealms.rpg.crafting.CraftingConfigLoader;
import com.ashenrealms.rpg.crafting.DualMaterialCraftingEngine;
import com.ashenrealms.rpg.items.*;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.resources.StoredResources;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;
import java.nio.file.Path;
import java.sql.*;
import java.time.Clock;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.logging.Logger;
import static org.junit.jupiter.api.Assertions.*;

class GenerationIdentityTest {
    @TempDir Path dir;
    final UUID u=UUID.randomUUID();
    final Logger logger=Logger.getAnonymousLogger();
    final CharacterRepository players=new CharacterRepository();
    final ItemInstanceRepository items=new ItemInstanceRepository();
    final ItemTransactionLedger ledger=new ItemTransactionLedger();
    final MaterialWalletRepository wallet=new MaterialWalletRepository();
    final PityRepository pity=new PityRepository();
    DatabaseManager db;
    CharacterManager manager;

    @BeforeEach void open() throws Exception {
        db=new DatabaseManager(dir.resolve("fixture.db").toFile(),DatabaseManager.identityMigrations(),logger);
        db.initialize();
        manager=CharacterManager.open(db,players,null,logger,dir);
    }
    @AfterEach void close(){ if(db!=null) db.shutdown(); }
    void restart() throws Exception { close(); open(); }
    CharacterData fresh(UUID id){ return CharacterData.createNew(id,"QA",Race.HUMAN,1,123); }
    CharacterData create(){
        var row=fresh(u);
        assertTrue(db.forCharacter(u,c->players.insert(c,row)).join());
        return row;
    }
    CharacterData row(){return db.supplyAsync(c->players.findByUuid(c,u).orElseThrow()).join();}
    int scalar(String sql) throws Exception {
        return db.executeSync(c->{
            try(var st=c.createStatement(); var rs=st.executeQuery(sql)){assertTrue(rs.next());return rs.getInt(1);}
        });
    }
    void choose(CharacterGender choice){
        long epoch=manager.sessions().beginSession(u).sessionEpoch();
        manager.loadPlayer(u,"QA",epoch).join();
        assertTrue(manager.selectGender(u,db.generation(u),epoch,choice).join());
        assertEquals(choice,manager.getCached(u).orElseThrow().gender());
        manager.unloadPlayer(u,epoch).join();
    }
    private java.util.concurrent.CompletableFuture<Boolean> confirmPreview(UUID id,long expected) {
        return manager.reviewReset(id,expected).thenCompose(review->manager.resetConfirmed(id,expected,review));
    }

    @Test void receiptPagesExcludePriorLifeEvenWithSameOwnerAndCreationTime(){
        create();
        UUID old=UUID.randomUUID();
        db.forGeneration(u,1,c->{
            assertTrue(ledger.recordPendingDelivery(c,old,u,"QA_HISTORY","{}"));
            assertTrue(ledger.markDelivered(c,old));
            return null;
        }).join();
        assertTrue(confirmPreview(u,1).join());
        create();
        assertThrows(CompletionException.class,()->db.forGeneration(u,2,c->
                ledger.personalPage(c,u,old,Set.of("QA_HISTORY"),row->Optional.of(row.txId()))).join());
        UUID current=UUID.randomUUID();
        var page=db.forGeneration(u,2,c->{
            assertTrue(ledger.recordPendingDelivery(c,current,u,"QA_HISTORY","{}"));
            assertTrue(ledger.markDelivered(c,current));
            return ledger.personalPage(c,u,null,Set.of("QA_HISTORY"),row->Optional.of(row.txId()));
        }).join();
        assertEquals(List.of(current),page.entries());
        assertNull(page.before());
    }
    @Test void g01NullIsNeverInferred() {
        create();
        assertNull(row().gender());
        assertThrows(CompletionException.class,()->db.forCharacter(u,c->c.createStatement()
                .executeUpdate("UPDATE players SET gender='legacy'")).join());
        assertNull(row().gender());
    }
    @Test void g02WithoutAppearance() throws Exception {
        create(); choose(CharacterGender.FEMALE); restart();
        assertEquals(CharacterGender.FEMALE,row().gender());
    }
    IdentitySnapshot token(UUID id,long life) {
        return new IdentitySnapshot(id,life,3,1,Race.HUMAN,null,null);
    }
    @Test void g03DenyMissingOrUnprivileged() {
        var s=token(u,1);
        assertFalse(CharacterIdentityService.canChoose(null,s,true,false,CharacterGender.MALE,null,0));
        assertFalse(CharacterIdentityService.canChoose(s,s,false,false,CharacterGender.MALE,null,0));
        assertFalse(CharacterIdentityService.canChoose(s,s,true,true,CharacterGender.MALE,null,0));
    }
    @Test void g04MenuAndCooldown() {
        var s=token(u,1);
        assertFalse(CharacterIdentityService.canChoose(s,token(u,1),true,false,CharacterGender.MALE,null,0));
        assertFalse(CharacterIdentityService.canChoose(s,s,true,false,CharacterGender.MALE,0L,29_999_999_999L));
        assertTrue(CharacterIdentityService.canChoose(s,s,true,false,CharacterGender.MALE,0L,30_000_000_000L));
    }
    @Test void g05UpdateKeepsGenerationAndChoice(){
        create(); choose(CharacterGender.MALE);
        assertTrue(manager.adminSetRace(u,"QA",Race.DWARF).join());
        assertEquals(Race.DWARF,row().getRace());
        assertEquals(1,row().generation());
        assertEquals(CharacterGender.MALE,row().gender());
    }
    @Test void g06ResetNeedsOriginalGeneration(){
        create();
        assertFalse(manager.adminResetCharacter(u).join());
        long epoch=manager.sessions().beginSession(u).sessionEpoch();
        assertFalse(confirmPreview(u,1).join());
        manager.unloadPlayer(u,epoch).join();
        assertTrue(confirmPreview(u,1).join());
        create();
        assertThrows(CompletionException.class,()->confirmPreview(u,1).join());
        assertEquals(2,row().generation());
    }
    @Test void g07OfflineRestart() throws Exception {
        create(); choose(CharacterGender.MALE);
        assertTrue(confirmPreview(u,1).join()); restart();
        assertEquals(-1,db.generation(u));
        assertTrue(manager.findCharacter(u).join().isEmpty());
        assertTrue(manager.adminSetRace(u,"QA",Race.HUMAN).join());
        assertEquals(2,row().generation()); assertNull(row().gender());
    }
    @Test void g08SameTimestampRestartBothOrders() throws Exception {
        for(int n=1;n<=6;n++) {
            create(); assertTrue(confirmPreview(u,n).join());
        }
        var old=create(); choose(CharacterGender.MALE);
        assertTrue(confirmPreview(u,7).join());
        restart(); create(); restart();
        assertEquals(old.getCreatedAt(),row().getCreatedAt());
        assertEquals(8,row().generation()); assertNull(row().gender());
        assertThrows(CompletionException.class,()->db.supplyAsync(c->players.update(c,old)).join());
        assertThrows(CompletionException.class,()->confirmPreview(u,7).join());
        choose(CharacterGender.FEMALE); restart(); assertEquals(CharacterGender.FEMALE,row().gender());
        assertTrue(confirmPreview(u,8).join()); create(); restart();
        assertEquals(9,row().generation()); assertNull(row().gender());
    }
    @Test void g09LateEpochAndStaleDebit() {
        create();
        long epoch=manager.sessions().beginSession(u).sessionEpoch();
        long newer=manager.sessions().beginSession(u).sessionEpoch();
        assertFalse(manager.selectGender(u,1,epoch,CharacterGender.MALE).join());
        manager.unloadPlayer(u,newer).join();
        assertTrue(confirmPreview(u,1).join()); create();
        assertThrows(CompletionException.class,()->db.forGeneration(u,1,c->players.creditGold(c,u,5,321)).join());
        assertEquals(0,row().getGold());
    }
    @Test void g10WriteFailureAndRestart() throws Exception {
        create(); choose(CharacterGender.MALE);
        db.executeSync(c->c.createStatement().execute("CREATE TEMP TRIGGER reject_gender BEFORE UPDATE OF gender ON players BEGIN SELECT RAISE(ABORT,'failure'); END"));
        assertThrows(CompletionException.class,()->db.forCharacter(u,c->players.updateGender(c,u,1,CharacterGender.FEMALE)).join());
        restart(); assertEquals(CharacterGender.MALE,row().gender());
    }
    @Test void g11ThrowingSinkDoesNotUndoCommit(){
        create(); choose(CharacterGender.MALE);
        assertFalse(CharacterIdentityService.project(view->{throw new IllegalStateException();},token(u,1),false));
        assertEquals(CharacterGender.MALE,row().gender());
    }
    @Test void g12ViewsStayDistinct(){
        UUID a=new UUID(0,1), b=new UUID(0,19);
        assertEquals(Math.floorMod(a.hashCode(),18),Math.floorMod(b.hashCode(),18));
        var seen=new HashSet<UUID>();
        for(UUID id:List.of(a,b)) {
            db.forCharacter(id,c->players.insert(c,fresh(id))).join();
            db.forCharacter(id,c->players.updateGender(c,id,1,id==a?CharacterGender.MALE:CharacterGender.FEMALE)).join();
            assertTrue(CharacterIdentityService.project(view->seen.add(view.id()),token(id,1),false));
        }
        assertNotEquals(manager.findCharacter(a).join().orElseThrow().gender(),
                manager.findCharacter(b).join().orElseThrow().gender());
        assertEquals(Set.of(a,b),seen);
    }
    @Test void g13TransactionRollbackAndRestart() throws Exception {
        create();
        var result=coordinator().executeAsync(UUID.randomUUID(),u,"TEST","key",c->{
            wallet.credit(c,u,"ore",5);
            throw new SQLException("fault");
        },null).join();
        assertEquals(TransactionCoordinator.TxStatus.ROLLED_BACK,result.status());
        restart(); assertEquals(0,scalar("SELECT COUNT(*) FROM material_balances"));
        assertEquals(0,scalar("SELECT COUNT(*) FROM item_tx_ledger"));
    }
    @Test void g14LegacyIsolationAndIdempotentMigration() throws Exception {
        close();
        db=new DatabaseManager(dir.resolve("legacy.db").toFile(),DatabaseManager.m3Migrations(),logger);
        db.initialize();
        db.executeSync(c->{
            players.insert(c,fresh(u));wallet.credit(c,u,"ore",7);
            ledger.recordPendingDelivery(c,UUID.randomUUID(),u,"CRAFT_T1","{}");
            items.insert(c,item(UUID.randomUUID(),0));return null;
        });
        close();
        db=new DatabaseManager(dir.resolve("legacy.db").toFile(),DatabaseManager.identityMigrations(),logger);
        db.initialize();
        assertEquals(4,db.getAppliedSchemaVersion());
        assertEquals(1,row().generation());assertNull(row().gender());
        assertEquals(7,scalar("SELECT SUM(quantity) FROM legacy_material_balances"));
        assertTrue(db.forCharacter(u,c->items.findByOwner(c,u)).join().isEmpty());
        assertTrue(db.forCharacter(u,c->ledger.findPendingByOwner(c,u)).join().isEmpty());
        assertEquals(1,scalar("SELECT COUNT(*) FROM item_instances WHERE owner_generation_id IS NULL"));
        assertEquals(1,scalar("SELECT COUNT(*) FROM item_tx_ledger WHERE owner_generation_id IS NULL"));
        db.executeSync(c->{new MigrationRunner(DatabaseManager.identityMigrations(),logger).runPendingMigrations(c);return null;});
        assertEquals(7,scalar("SELECT SUM(quantity) FROM legacy_material_balances"));
    }
    @Test void g15UncheckedMigrationAndMarkerRollback() throws Exception {
        try(var c=new org.sqlite.JDBC().connect("jdbc:sqlite::memory:",new Properties());var s=c.createStatement()){
            var runner=new MigrationRunner(DatabaseManager.m3Migrations(),logger);
            runner.runPendingMigrations(c);
            DatabaseMigration fault=new DatabaseMigration(){
                public int getVersion(){return 4;}
                public String getDescription(){return "fault";}
                public void migrate(Connection conn)throws SQLException{
                    new V4CharacterIdentityMigration().migrate(conn);
                    throw new IllegalStateException("before marker");
                }
            };
            assertThrows(IllegalStateException.class,()->new MigrationRunner(List.of(fault),logger).runPendingMigrations(c));
            assertTrue(c.getAutoCommit());
            assertEquals(3,runner.getCurrentVersion(c));
            s.execute("CREATE TRIGGER marker BEFORE INSERT ON schema_migrations BEGIN SELECT RAISE(ABORT,'marker'); END");
            assertThrows(SQLException.class,()->new MigrationRunner(DatabaseManager.identityMigrations(),logger).runPendingMigrations(c));
            try(var rs=s.executeQuery("SELECT COUNT(*) FROM sqlite_master WHERE name='character_generations'")){
                assertTrue(rs.next());assertEquals(0,rs.getInt(1));
            }
        }
    }
    @Test void g15FloorFailureRollsBackCounter() throws Exception {
        db.executeSync(c->c.createStatement().execute("CREATE TRIGGER reject_floor BEFORE INSERT ON player_floors BEGIN SELECT RAISE(ABORT,'floor'); END"));
        assertThrows(CompletionException.class,()->db.forCharacter(u,c->players.insert(c,fresh(u))).join());
        assertEquals(0,scalar("SELECT COUNT(*) FROM character_generations"));
        assertEquals(0,scalar("SELECT COUNT(*) FROM players"));
    }
    @Test void g16CompetingCreatorsAndOverflow() throws Exception {
        var a=db.forGeneration(u,0,c->players.insert(c,fresh(u)));
        var b=db.forGeneration(u,0,c->players.insert(c,fresh(u)));
        assertTrue(a.join());assertThrows(CompletionException.class,b::join);
        assertTrue(confirmPreview(u,1).join());
        assertThrows(CompletionException.class,()->db.forGeneration(u,0,c->players.insert(c,fresh(u))).join());
        db.executeSync(c->c.createStatement().executeUpdate("UPDATE character_generations SET generation_id=9223372036854775807"));
        restart(); assertThrows(CompletionException.class,()->db.forCharacter(u,c->players.insert(c,fresh(u))).join());
        assertEquals(0,scalar("SELECT COUNT(*) FROM players"));
    }

    TransactionCoordinator coordinator(){
        return new TransactionCoordinator(db,manager,players,items,wallet,ledger,pity,null,null,Clock.systemUTC());
    }
    ItemInstance item(UUID id,long life) {
        return new ItemInstance(id,u,"qa",Rarity.COMMON,Tier.T1,DurabilityState.full(100),0,0,SocketState.EMPTY).issuedFor(life);
    }
    TransactionCoordinator.WorkResult craft(Connection c,UUID id)throws SQLException {
        var item=item(id,GenerationFence.expected(u));
        items.insert(c,item);
        return new TransactionCoordinator.WorkResult("{\"templateId\":\"qa\",\"instanceId\":\""+id+"\"}",null,item);
    }
    @Test void g17FullBagThenConcurrentReconciliation() throws Exception {
        create(); var co=coordinator(); UUID id=UUID.randomUUID(),tx=UUID.randomUUID();
        var result=co.executeAsync(tx,u,"CRAFT_T1","one",c->craft(c,id),(owner,r)->false).join();
        assertEquals(TransactionCoordinator.TxStatus.COMMITTED_PENDING_DELIVERY,result.status());
        assertThrows(CompletionException.class,()->confirmPreview(u,1).join());
        restart(); co=coordinator();
        var count=new AtomicInteger();
        var first=co.reconcilePendingDeliveries(u,(owner,r)->count.incrementAndGet()==1);
        var second=co.reconcilePendingDeliveries(u,(owner,r)->count.incrementAndGet()==1);
        assertEquals(1,first.join().size()+second.join().size());
        assertTrue(co.reconcilePendingDeliveries(u,x->false,(owner,r)->{count.incrementAndGet();return true;}).join().isEmpty());
        assertEquals(1,count.get());
        assertEquals(TransactionCoordinator.TxStatus.REJECTED_VALIDATION,
                co.executeAsync(tx,u,"CRAFT_T1","other",c->craft(c,id),null).join().status());
    }
    @Test void g17CrashAfterGivingBeforeAck() throws Exception {
        create();var co=coordinator();var count=new AtomicInteger();
        co.setCheckpointListenerForTest((point,tx)->{
            if(point==TransactionCoordinator.TxCheckpoint.AFTER_DELIVERY_BEFORE_ACK) throw new IllegalStateException("crash");
        });
        assertThrows(CompletionException.class,()->co.executeAsync(UUID.randomUUID(),u,"CRAFT_T1","one",
                c->craft(c,UUID.randomUUID()),(owner,r)->count.incrementAndGet()==1).join());
        restart();
        assertTrue(coordinator().reconcilePendingDeliveries(u,(owner,r)->count.incrementAndGet()==1).join().isEmpty());
        assertEquals(1,count.get());
        assertEquals(1,scalar("SELECT COUNT(*) FROM item_tx_ledger WHERE delivery_attempt IS NOT NULL"));
    }
    @Test void g17OldRecoveryAndStaleBatch() throws Exception {
        var old=create().copy();
        old.setLevel(33); old.setUpdatedAt(456);
        assertTrue(new CharacterRecoveryLog(dir,logger).export(old).recoveryExportSucceeded());
        assertTrue(confirmPreview(u,1).join());
        restart();assertTrue(manager.findCharacter(u).join().isEmpty());
        create();restart();assertEquals(1,row().getLevel());
        var rr=new ResourceRepository();
        var stale=new StoredResources(u,99,99,99,99,900,1);
        db.executeSync(c->{rr.restoreIfNewer(c,stale);return null;});
        assertEquals(0,scalar("SELECT COUNT(*) FROM character_resources"));
        assertThrows(SQLException.class,()->db.executeSync(c->rr.upsertBatch(c,List.of(stale),true)));
        var other=fresh(UUID.randomUUID());
        db.forCharacter(other.getUuid(),c->players.insert(c,other)).join();
        var result=db.executeSync(c->players.updateBatch(c,List.of(old,other)));
        assertEquals(1,result.failures().size());assertEquals(1,result.committedCount());
        assertEquals(1,row().getLevel());
    }
    @Test void g17PartitionedEconomyAndDurability() throws Exception {
        create();var deaths=new DurabilityDeathLedger();
        db.forCharacter(u,c->{wallet.credit(c,u,"ore",5);pity.incrementFailCount(c,u,Tier.T2);
            return deaths.tryClaimDeathId(c,u,7);}).join();
        assertTrue(confirmPreview(u,1).join());create();
        db.forCharacter(u,c->{
            assertEquals(0,wallet.getBalance(c,u,"ore"));
            assertEquals(0,pity.getFailCount(c,u,Tier.T2));
            assertEquals(0,deaths.getLastDeathId(c,u));return null;
        }).join();
        assertEquals(5,scalar("SELECT SUM(quantity) FROM material_balances"));
    }
    @Test void g17SameLifeRecoveryPreservesGender() throws Exception {
        create();choose(CharacterGender.FEMALE);
        var snapshot=row();
        snapshot.setLevel(11);
        snapshot.setUpdatedAt(snapshot.getUpdatedAt()+1);
        assertTrue(new CharacterRecoveryLog(dir,logger).export(snapshot).recoveryExportSucceeded());
        restart();restart();
        assertEquals(11,row().getLevel());
        assertEquals(CharacterGender.FEMALE,row().gender());
    }

    @Test void g17AfterCommitBeforeDelivery() throws Exception {
        create();
        var co=coordinator();
        co.setCheckpointListenerForTest((point,id)->{
            if (point==TransactionCoordinator.TxCheckpoint.AFTER_COMMIT_BEFORE_DELIVERY)
                throw new IllegalStateException("interrupted");
        });
        assertThrows(CompletionException.class,()->co.executeAsync(UUID.randomUUID(),u,"CRAFT_T1","order",
                c->craft(c,UUID.randomUUID()),(id,r)->fail()).join());
        restart();
        assertEquals(1,coordinator().reconcilePendingDeliveries(u,(id,r)->true).join().size());
        assertEquals(0,scalar("SELECT count(*) FROM item_tx_ledger WHERE state!='DELIVERED'"));
    }

    @Test void g17EquipmentOwnershipAndResetBlock() {
        create();
        UUID id=UUID.randomUUID();
        var equipment=new EquipmentRepository();
        db.forCharacter(u,c->{
            items.insert(c,item(id,1));
            equipment.equip(c,u,EquipmentSlot.WEAPON,id);
            assertEquals(id,equipment.findEquippedByOwner(c,u).get(EquipmentSlot.WEAPON));
            assertFalse(items.updateWithRevision(c,item(id,2).withNextRevision(),0));
            assertTrue(items.updateWithRevision(c,item(id,1).withNextRevision(),0));
            return null;
        }).join();
        assertThrows(CompletionException.class,()->confirmPreview(u,1).join());
        assertEquals(1,row().generation());
    }
    @Test void g06ReviewChangesBeforeConfirmation(){
        create();
        var review=manager.reviewReset(u).join();
        assertFalse(review.blocked());
        db.forCharacter(u,c->{wallet.credit(c,u,"ore",1);return null;}).join();
        assertFalse(manager.resetConfirmed(u,1,review).join());
        assertTrue(manager.resetConfirmed(u,1,manager.reviewReset(u).join()).join());
    }

    @Test void g17UnknownOutcomeAndAckBeforeSave() throws Exception {
        create();
        var co=coordinator();
        AtomicInteger attempts=new AtomicInteger();
        UUID tx=UUID.randomUUID();
        assertThrows(CompletionException.class,()->co.executeAsync(tx,u,"CRAFT_T1","timeout",
                c->craft(c,UUID.randomUUID()),(id,r)->{
                    attempts.incrementAndGet();
                    throw new IllegalStateException("callback may have run");
                }).join());
        assertEquals(1,attempts.get());
        co.setCheckpointListenerForTest((point,id)->{
            if(point==TransactionCoordinator.TxCheckpoint.AFTER_ACK_BEFORE_SAVE)
                throw new IllegalStateException("lost inventory save");
        });
        assertThrows(CompletionException.class,()->co.executeAsync(UUID.randomUUID(),u,"CRAFT_T1","ack",
                c->craft(c,UUID.randomUUID()),(id,r)->true).join());
        restart();
        assertTrue(coordinator().reconcilePendingDeliveries(u,x->false,(id,r)->fail()).join().isEmpty());
        assertEquals(1,scalar("SELECT COUNT(*) FROM item_tx_ledger WHERE delivery_attempt IS NOT NULL"));
        assertEquals(1,scalar("SELECT COUNT(*) FROM item_tx_ledger WHERE state='DELIVERED'"));
        assertTrue(manager.reviewReset(u).join().blocked());
    }

    @Test void g17RefuseMalformedAndRolledBack() {
        create();UUID one=UUID.randomUUID(),two=UUID.randomUUID();
        db.forCharacter(u,c->{
            ledger.recordPendingDelivery(c,one,u,"CRAFT_T1","{}");
            ledger.recordPendingDelivery(c,two,u,"CRAFT_T1","{}");
            return ledger.markRolledBack(c,two);
        }).join();
        assertTrue(coordinator().reconcilePendingDeliveries(u,(owner,tx)->fail()).join().isEmpty());
        assertEquals(ItemTransactionLedger.TxState.ROLLED_BACK,
                db.forCharacter(u,c->ledger.findByTxId(c,two)).join().orElseThrow().state());
        assertEquals(1,db.forCharacter(u,c->ledger.findPendingByOwner(c,u)).join().size());
    }

    @Test void g17MissingCounterIsNotNew() throws Exception {
        create();
        db.executeSync(c->c.createStatement().executeUpdate("DELETE FROM character_generations"));
        assertThrows(CompletionException.class,()->manager.adminSetRace(u,"QA",Race.DWARF).join());
        assertEquals(1,scalar("SELECT count(*) FROM players"));
    }

    private final Path configs = Path.of("src/main/resources/config");

    private ItemRegistry templates() throws Exception {
        return ItemConfigLoader.loadFromPaths(configs.resolve("items.yml"), configs.resolve("runes.yml"));
    }

    private DualMaterialCraftingEngine forge(TransactionCoordinator co) throws Exception {
        return new DualMaterialCraftingEngine(co, templates(),
                CraftingConfigLoader.loadRecipes(configs.resolve("recipes.yml")));
    }

    @Test void paidCraftSurvivesFullBagAndRestartWithoutRechargingOrRedelivery() throws Exception {
        create();
        db.forGeneration(u, 1, c -> {
            players.creditGold(c,u,150,1000).orElseThrow();
            wallet.credit(c,u,"mat_floor_01",4);
            wallet.credit(c,u,"mat_floor_02",2);
            return true;
        }).join();
        var tx = UUID.randomUUID();
        var calls = new AtomicInteger();
        var result = forge(coordinator()).craft(tx,u,"recipe_wpn_vanguard_greatsword",Tier.T1,(owner,record) -> {
            calls.incrementAndGet();
            return false;
        }).join();
        assertEquals(TransactionCoordinator.TxStatus.COMMITTED_PENDING_DELIVERY,result.status());
        assertEquals(1,calls.get());
        assertEquals(0,scalar("SELECT count(*) FROM item_tx_ledger WHERE delivery_attempt IS NOT NULL"));
        restart();
        var co = coordinator();
        var engine = forge(co);
        var delivery = engine.verifiedDelivery((owner,record) -> {
            assertEquals(u,owner);
            assertEquals(tx,record.txId());
            assertEquals(1,record.generation());
            assertNotNull(record.attempt());
            assertEquals(DualMaterialCraftingEngine.craftPayload(record.requestKey(),result.updatedItem()),record.payloadJson());
            calls.incrementAndGet();
            return true;
        });
        assertEquals(List.of(tx),co.reconcilePendingDeliveries(u,delivery).join());
        assertTrue(co.reconcilePendingDeliveries(u,delivery).join().isEmpty());
        assertEquals(2,calls.get());
        assertEquals(1,scalar("SELECT count(*) FROM item_instances"));
        assertEquals(1,scalar("SELECT count(*) FROM item_tx_ledger WHERE state='DELIVERED' AND delivery_attempt IS NULL"));
        db.forGeneration(u,1,c -> {
            assertEquals(0L,players.findGold(c,u).orElseThrow());
            assertEquals(0L,wallet.getBalance(c,u,"mat_floor_01"));
            assertEquals(0L,wallet.getBalance(c,u,"mat_floor_02"));
            assertEquals(result.updatedItem(),items.findById(c,result.updatedItem().instanceId()).orElseThrow());
            return true;
        }).join();
    }

    @Test void mismatchedCraftWithValidChecksumCannotReserveDeliverOrAck() throws Exception {
        create();
        var co = coordinator();
        var template = templates().requireTemplate("armor_ashen_helmet");
        var key = "recipe_armor_ashen_helmet";
        var calls = new AtomicInteger();
        var delivery = forge(co).verifiedDelivery((owner,receipt) -> { calls.incrementAndGet(); return true; });
        for (var mismatch : List.of("rarity","tier","recipe","duplicate","missing","damage","socket")) {
            var pristine = ItemInstance.createNew(UUID.randomUUID(),u,template,Rarity.RARE).issuedFor(1);
            var body = DualMaterialCraftingEngine.craftPayload(key,pristine);
            var json = switch (mismatch) {
                case "rarity" -> body.replace("RARE","COMMON");
                case "tier" -> body.replace("T1","T2");
                case "recipe" -> body.replace(key,"other");
                case "duplicate" -> body.replace("}",",\"rarity\":\"RARE\"}");
                case "missing" -> body.substring(0,body.indexOf(",\"rarity\""))+"}";
                default -> body;
            };
            var before = switch (mismatch) {
                case "damage" -> pristine.withDurability(pristine.durability().withDamage(1));
                case "socket" -> pristine.withSockets(new SocketState(1,0,List.of()));
                default -> pristine;
            };
            var tx = UUID.randomUUID();
            var result = co.executeAsync(tx,u,"CRAFT_T1",key,c -> {
                items.insert(c,before);
                return new TransactionCoordinator.WorkResult(json,null,before);
            },delivery).join();
            assertEquals(TransactionCoordinator.TxStatus.COMMITTED_PENDING_DELIVERY,result.status(),mismatch);
            assertTrue(db.forGeneration(u,1,c -> ledger.findByTxId(c,tx).orElseThrow().intact()).join());
        }
        restart();
        var after = coordinator();
        assertTrue(after.reconcilePendingDeliveries(u,forge(after).verifiedDelivery((owner,r) -> {
            calls.incrementAndGet();
            return true;
        })).join().isEmpty());
        assertEquals(0,calls.get());
        assertEquals(7,scalar("SELECT count(*) FROM item_tx_ledger WHERE state='COMMITTED_PENDING_DELIVERY' AND delivery_attempt IS NULL"));
        assertEquals(7,scalar("SELECT count(*) FROM item_instances"));
    }
}

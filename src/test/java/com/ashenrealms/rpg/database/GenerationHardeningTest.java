package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.character.CharacterManager;
import com.ashenrealms.rpg.crafting.TransactionCoordinator;
import com.ashenrealms.rpg.items.EquipmentSlot;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;
import java.lang.reflect.Proxy;
import java.nio.file.Path;
import java.sql.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;
import static org.junit.jupiter.api.Assertions.*;

class GenerationHardeningTest {
    private final GenerationIdentityTest f=new GenerationIdentityTest();
    private final UUID id=f.u;
    @BeforeEach void open(@TempDir Path directory) throws Exception {
        f.dir=directory;
        f.open();
        f.create();
    }
    @AfterEach void close() { f.close(); }

    private void execute(String sql) throws SQLException {
        f.db.executeSync(c->{try(var s=c.createStatement()){s.execute(sql);}return null;});
    }

    @Test void fix01CountsDistinguishUnknownAndFailed() throws Exception {
        CharacterRepository.verifyBatchCounts(new int[]{Statement.SUCCESS_NO_INFO},1,false);
        CharacterRepository.verifyBatchCounts(new int[]{1},1,true);
        for(int count:new int[]{0,2,Statement.SUCCESS_NO_INFO,Statement.EXECUTE_FAILED})
            assertThrows(SQLException.class,()->CharacterRepository.verifyBatchCounts(new int[]{count},1,true));
        assertThrows(SQLException.class,()->CharacterRepository.verifyBatchCounts(new int[]{Statement.EXECUTE_FAILED},1,false));
    }

    @Test void fix01FailedRollbackNeverRetriesOrCommits() {
        var writes=new AtomicInteger();
        var closed=new AtomicBoolean();
        Connection conn=(Connection)Proxy.newProxyInstance(Connection.class.getClassLoader(),
            new Class<?>[]{Connection.class},(proxy,method,args)->switch(method.getName()){
                case "hashCode" -> 37;
                case "equals" -> args[0]==proxy;
                case "getAutoCommit" -> true;
                case "setAutoCommit" -> { assertEquals(Boolean.FALSE,args[0]); yield null; }
                case "prepareStatement" -> { writes.incrementAndGet(); throw new SQLException("statement"); }
                case "rollback" -> throw new SQLException("rollback");
                case "close" -> {closed.set(true);yield null;}
                default -> throw new AssertionError(method);
            });
        SQLException error=assertThrows(SQLException.class,()->f.players.updateBatch(conn,List.of(f.fresh(id))));
        assertEquals(1,error.getSuppressed().length);
        assertEquals(1,writes.get());
        assertTrue(closed.get());
    }

    @Test void fix02RejectForgedMissingReusedAndRawDeletes() {
        var review=f.manager.reviewReset(id).join();
        var forged=new CharacterManager.ResetReview(id,1,review.gold(),0,0,0,0,review.balances(),review.pity());
        assertEquals(review,forged);
        assertFalse(f.manager.resetConfirmed(id,1,forged).join());
        assertFalse(f.manager.resetConfirmed(id,1,null).join());
        assertFalse(f.manager.resetConfirmed(id,1).join());
        assertFalse(f.manager.resetConfirmed(UUID.randomUUID(),1,review).join());
        assertThrows(CompletionException.class,()->f.db.forGeneration(id,1,c->f.players.deleteByUuid(c,id)).join());
        assertThrows(CompletionException.class,()->f.db.forGeneration(id,1,c->
                c.createStatement().executeUpdate("DELETE FROM players")).join());
        assertTrue(f.manager.resetConfirmed(id,1,review).join());
        assertFalse(f.manager.resetConfirmed(id,1,review).join());
    }

    @Test void fix02RollbackDoesNotConsumeProfile() throws Exception {
        var preview=f.manager.reviewReset(id).join();
        execute("CREATE TEMP TRIGGER fault BEFORE DELETE ON players BEGIN SELECT RAISE(ABORT,'stop'); END");
        assertThrows(CompletionException.class,()->f.manager.resetConfirmed(id,1,preview).join());
        assertEquals(1,f.row().generation());
        assertEquals(0,f.scalar("SELECT count(*) FROM reset_holds"));
        assertFalse(f.manager.resetConfirmed(id,1,preview).join());
    }

    @Test void fix02HoldSurvivesCleanupFailureAndRestart() throws Exception {
        var preview=f.manager.reviewReset(id).join();
        execute("CREATE TEMP TRIGGER fault BEFORE DELETE ON reset_holds BEGIN SELECT RAISE(ABORT,'stop'); END");
        assertThrows(CompletionException.class,()->f.manager.resetConfirmed(id,1,preview).join());
        assertTrue(f.db.requiresReconciliation());
        assertThrows(IllegalStateException.class,()->f.manager.sessions().beginSession(id));
        assertThrows(CompletionException.class,()->f.db.forCharacter(id,c->f.players.insert(c,f.fresh(id))).join());
        assertThrows(SQLException.class,f::restart);
    }

    @Test void fix02JoinOrChangedBalancePreventsDelete() {
        var preview=f.manager.reviewReset(id).join();
        long epoch=f.manager.sessions().beginSession(id).sessionEpoch();
        assertFalse(f.manager.resetConfirmed(id,1,preview).join());
        f.manager.unloadPlayer(id,epoch).join();
        var second=f.manager.reviewReset(id).join();
        f.db.forGeneration(id,1,c->f.players.creditGold(c,id,20,456)).join();
        assertFalse(f.manager.resetConfirmed(id,1,second).join());
        assertEquals(20,f.row().getGold());
    }

    @Test void fix03PendingRevisionChangeHoldsAck() throws Exception {
        UUID instance=UUID.randomUUID(),tx=UUID.randomUUID();
        var co=f.coordinator();
        var outcome=co.executeAsync(tx,id,"CRAFT_T1","recipe",c->f.craft(c,instance),(owner,r)->{
            assertNotNull(r.attempt());
            try {
                f.db.executeSync(c->f.items.updateWithRevision(c,f.item(instance,1).withNextRevision(),0));
            } catch (SQLException failure) {throw new AssertionError(failure);}
            return true;
        }).join();
        assertEquals(TransactionCoordinator.TxStatus.DATABASE_ERROR,outcome.status());
        assertEquals(1,f.scalar("SELECT count(*) FROM item_tx_ledger WHERE delivery_attempt IS NOT NULL"));
        f.restart();
        assertTrue(f.coordinator().reconcilePendingDeliveries(id,(o,r)->fail()).join().isEmpty());
    }

    @Test void fix03LateCallbackDoesNotReopenReservation() throws Exception {
        var late=new CompletableFuture<Boolean>();
        var counter=new AtomicInteger();
        var co=f.coordinator();
        assertThrows(CompletionException.class,()->co.executeAsync(UUID.randomUUID(),id,"CRAFT_T1","r",
            c->f.craft(c,UUID.randomUUID()),(owner,record)->{
                late.thenRun(counter::incrementAndGet);
                throw new IllegalStateException("still scheduled");
            }).join());
        assertTrue(co.reconcilePendingDeliveries(id,(o,r)->fail()).join().isEmpty());
        late.complete(true);
        f.restart();
        assertTrue(f.coordinator().reconcilePendingDeliveries(id,(o,r)->fail()).join().isEmpty());
        assertEquals(1,counter.get());
        assertEquals(1,f.scalar("SELECT count(*) FROM item_tx_ledger WHERE delivery_attempt IS NOT NULL"));
    }

    @Test void fix03NoReissueOfEquippedInstanceOrDirectAck() {
        UUID tx=UUID.randomUUID(),instance=UUID.randomUUID();
        var co=f.coordinator();
        co.executeAsync(tx,id,"CRAFT_T1","r",c->f.craft(c,instance),(o,r)->false).join();
        f.db.forCharacter(id,c->{
            new EquipmentRepository().equip(c,id,EquipmentSlot.WEAPON,instance);
            assertFalse(f.ledger.markDelivered(c,tx));
            return null;
        }).join();
        assertTrue(co.reconcilePendingDeliveries(id,(o,r)->fail()).join().isEmpty());
    }

    @Test void fix04LateUnloadDoesNotEvictNewerSession() {
        var manager=f.manager;
        long first=manager.sessions().beginSession(id).sessionEpoch();
        manager.loadPlayer(id,"One",first).join();
        long second=manager.sessions().beginSession(id).sessionEpoch();
        manager.loadPlayer(id,"Two",second).join();
        manager.unloadPlayer(id,first).join();
        assertTrue(manager.sessions().isCurrent(id,second));
        assertEquals("Two",manager.getCached(id).orElseThrow().getUsername());
        manager.syncCachedGold(id,999,456);
        assertEquals(0,manager.getCached(id).orElseThrow().getGold());
    }

    @Test void fix04StaleResourceCannotRebindThroughWorker() throws Exception {
        var old=new com.ashenrealms.rpg.resources.StoredResources(id,10,9,8,7,500,1);
        var review=f.manager.reviewReset(id).join();
        assertTrue(f.manager.resetConfirmed(id,1,review).join());
        f.create();
        assertThrows(CompletionException.class,()->f.db.forGeneration(id,2,c->{
            new ResourceRepository().upsert(c,old);
            return null;
        }).join());
        assertEquals(0,f.scalar("SELECT count(*) FROM character_resources"));
    }

    @Test void fix05ReplacementTriggerWithSameNameDetected() throws Exception {
        execute("DROP TRIGGER guard_players_UPDATE");
        execute("CREATE TRIGGER guard_players_UPDATE BEFORE UPDATE ON players BEGIN SELECT 1; END");
        assertThrows(SQLException.class,f::restart);
    }

    @Test void fix05MissingMarkerRefusesReapplication() throws Exception {
        execute("DELETE FROM schema_migrations WHERE version=4");
        assertThrows(SQLException.class,f::restart);
    }

    @Test void fix05RejectLegacyWriterOnIdentityDatabase() {
        f.close();
        f.db=new DatabaseManager(f.dir.resolve("fixture.db").toFile(),DatabaseManager.m3Migrations(),f.logger);
        assertThrows(SQLException.class,()->f.db.initialize());
    }

    @Test void fix05QuarantinedPayloadAndOwnerStayUnchanged() throws Exception {
        f.close();
        Path file=f.dir.resolve("v3.db");
        f.db=new DatabaseManager(file.toFile(),DatabaseManager.m3Migrations(),f.logger);
        f.db.initialize();
        UUID tx=UUID.randomUUID(),instance=UUID.randomUUID();
        String json="{ \"templateId\":\"qa\", \"instanceId\":\""+instance+"\" }";
        f.db.executeSync(c->{
            f.players.insert(c,f.fresh(id));
            f.items.insert(c,f.item(instance,0));
            f.wallet.credit(c,id,"ore",11);
            return f.ledger.recordPendingDelivery(c,tx,id,"CRAFT_T1",json);
        });
        f.close();
        f.db=new DatabaseManager(file.toFile(),DatabaseManager.identityMigrations(),f.logger);
        f.db.initialize();
        assertThrows(SQLException.class,()->execute("DELETE FROM legacy_material_balances"));
        assertThrows(CompletionException.class,()->f.db.forCharacter(id,c->
                c.createStatement().executeUpdate("UPDATE item_tx_ledger SET owner_generation_id=1")).join());
        assertThrows(CompletionException.class,()->f.db.forCharacter(id,c->{
            f.items.insert(c,f.item(instance,1));return null;
        }).join());
        f.db.forCharacter(id,c->{
            assertTrue(f.ledger.findPendingByOwner(c,id).isEmpty());
            assertTrue(f.items.findByOwner(c,id).isEmpty());
            assertEquals(0,f.wallet.getBalance(c,id,"ore"));
            try(var st=c.createStatement();var r=st.executeQuery("SELECT tx_id,owner_uuid,payload_json,owner_generation_id FROM item_tx_ledger")){
                assertTrue(r.next());
                assertEquals(tx.toString(),r.getString(1));
                assertEquals(id.toString(),r.getString(2));
                assertArrayEquals(json.getBytes(java.nio.charset.StandardCharsets.UTF_8),r.getBytes(3));
                assertNull(r.getObject(4));
            }
            return null;
        }).join();
        assertEquals(11,f.scalar("SELECT SUM(quantity) FROM legacy_material_balances"));
    }
}

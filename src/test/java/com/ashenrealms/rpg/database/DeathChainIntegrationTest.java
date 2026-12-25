package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.crafting.TransactionCoordinator;
import com.ashenrealms.rpg.crafting.TierUpgradeEngine;
import com.ashenrealms.rpg.crafting.CraftingConfigLoader;
import com.ashenrealms.rpg.database.DeathDurability.*;
import com.ashenrealms.rpg.items.*;
import com.ashenrealms.rpg.listeners.DeathSliceInput;
import com.ashenrealms.rpg.skills.SkillPorts;
import com.ashenrealms.rpg.skills.WeaponPowerBridge;
import com.ashenrealms.rpg.stats.StatType;
import com.google.gson.*;
import java.lang.reflect.*;
import java.nio.file.Path;
import java.sql.*;
import java.util.*;
import java.util.concurrent.*;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

/** Integration below the Paper event boundary. No fake player, scheduler, listener or success callback. */
class DeathChainIntegrationTest {
    private final GenerationIdentityTest f = new GenerationIdentityTest();
    private final DeathSliceInput input = new DeathSliceInput();
    private final EquipmentRepository slots = new EquipmentRepository();
    private final UUID owner = input.owner(), id = input.instance();
    private final Gson json = new Gson();
    private SessionKey key;
    private ItemRegistry registry;
    private EquipmentManager gear;
    private CharacterData player;
    private WeaponTransactions store;
    private DeathDurability deaths;
    private WeaponCustody admitted;
    private int slot = 7;
    private String scenario;

    @BeforeEach void open(@TempDir Path dir, TestInfo info) throws Exception {
        scenario = info.getTestMethod().orElseThrow().getName();
        f.dir = dir;
        f.open();
        registry = ItemConfigLoader.loadFromPaths(Path.of("src/main/resources/config/items.yml"),
                Path.of("src/main/resources/config/runes.yml"));
        var row = f.fresh(owner);
        row.setPlayerClass(PlayerClass.VANGUARD);
        assertTrue(f.db.forCharacter(owner,c -> f.players.insert(c,row)).join());
        bind();
        var w = input.live(key,slot);
        var item = ItemInstance.createNew(id,owner,registry.requireTemplate(w.template()),Rarity.COMMON)
                .issuedFor(1).withDurability(DurabilityState.full(140));
        f.db.forGeneration(owner,1,c -> {
            f.items.insert(c,item);
            UUID tx=UUID.randomUUID();
            String body = com.ashenrealms.rpg.crafting.DualMaterialCraftingEngine.craftPayload("recipe_wpn_vanguard_greatsword",item);
            assertTrue(f.ledger.recordPendingDelivery(c,tx,owner,"CRAFT_T1",body,"recipe_wpn_vanguard_greatsword"));
            assertTrue(f.ledger.attempt(c,f.ledger.findByTxId(c,tx).orElseThrow(),null,"issue",false));
            assertTrue(f.ledger.attempt(c,f.ledger.findByTxId(c,tx).orElseThrow(),"issue",null,true));
            return null;
        }).join();
        f.db.executeSync(c -> {
            try (var scope=GenerationFence.bind(c,owner,1)) {
                return store.change(c,player,w,()->input.live(key,slot),false);
            }
        });
        reload();
        admitted=w;
        measure("before",true);
    }

    private void bind() {
        key=f.manager.sessions().beginSession(owner);
        player=f.db.forGeneration(owner,1,c -> f.players.findByUuid(c,owner).orElseThrow()).join();
        gear=new EquipmentManager(registry);
        gear.bindGeneration(f.db::generation);
        gear.bindWeaponGate((item,epoch) -> admitted!=null && !f.db.requiresReconciliation()
                && f.manager.sessions().isCurrent(owner,key.sessionEpoch())
                && input.retained(admitted,key,slot)
                && admitted.matches(item,epoch==0 ? key.sessionEpoch() : epoch,1));
        store=new WeaponTransactions(gear,slots,f.items,f.ledger,f.players,f.db);
        deaths=new DeathDurability(f.db,store,f.items,f.ledger);
    }

    private void reload() {
        f.db.forGeneration(owner,1,c -> gear.loadFromDatabase(c,slots,f.items,owner)).join();
    }

    @AfterEach void close() { f.close(); }

    private void emit(String phase, Object detail) {
        System.out.println("CHAIN06 "+json.toJson(Map.of("case",scenario,"phase",phase,
                "owner",owner,"generation",1,"epoch",key.sessionEpoch(),"instance",id,
                "pdcFixtureRevision",input.revision(),"writes",input.writes(),"detail",detail)));
    }

    private void measure(String phase,boolean effective) {
        measure(phase,effective,Tier.T1);
    }

    private void measure(String phase,boolean effective,Tier expected) {
        var actor = new SkillPorts.Actor(new SkillPorts.Life(key,1,UUID.randomUUID()),
                PlayerClass.VANGUARD.getId(),"human",1,90,346,0,Map.of());
        double power = new WeaponPowerBridge(gear,registry).resolve(actor,null).weaponPower();
        var mods = new EquipmentStatProvider(gear).getStatModifiers(player);
        double str=mods.stream().filter(m->m.statType()==StatType.STR).mapToDouble(m->m.value()).sum();
        double vit=mods.stream().filter(m->m.statType()==StatType.VIT).mapToDouble(m->m.value()).sum();
        var saved=gear.getLoadout(owner).weapon().orElseThrow();
        assertEquals(id,saved.instanceId());
        assertEquals(effective,gear.getEffectiveLoadout(owner).weapon().isPresent());
        if (effective && expected == Tier.T2) {
            assertEquals(Tier.T2,saved.tier());
            assertEquals(20.7,power,1e-9);
            assertEquals(6.9,str,1e-9);
            assertEquals(3.45,vit,1e-9);
        } else {
            assertEquals(effective ? 18.0 : 10.0,power);
            assertEquals(effective ? 6.0 : 0.0,str);
            assertEquals(effective ? 3.0 : 0.0,vit);
        }
        emit(phase,Map.of("strBonus",str,"vitBonus",vit,"weaponPower",power,
                "savedCacheRevision",saved.revision(),"effective",effective));
    }

    private Snapshot capture(boolean routed,boolean keep) {
        var saved=gear.getEffectiveLoadout(owner).weapon().orElseThrow();
        var s=input.confirmed(key,routed,keep,State.EFFECTIVE,admitted,saved.durability().current());
        admitted=null; // Fixture removes its own admission. PaperWeapons.revoke is outside this test.
        measure("captured",false);
        return s;
    }

    private void evidence(Snapshot s, int dbRevision, int durability, int count) {
        f.db.forGeneration(owner,1,c -> {
            var row=f.items.findById(c,id).orElseThrow();
            assertEquals(owner,row.ownerUuid());
            assertEquals(1,row.generation());
            assertEquals(dbRevision,row.revision());
            assertEquals(durability,row.durability().current());
            assertEquals(id,store.saved(c,owner));
            assertEquals(count==0 ? 0L : 1L,new DurabilityDeathLedger().getLastDeathId(c,owner));
            var receipts=f.ledger.findDeliveredByOwner(c,owner).stream()
                    .filter(x->DeathDurability.ACTION.equals(x.action())).toList();
            assertEquals(count,receipts.size());
            var hashes=new TreeMap<String,String>();
            for (var record:receipts) {
                assertEquals(owner,record.ownerUuid());
                assertEquals(1,record.generation());
                assertTrue(record.intact());
                assertNull(record.attempt());
                assertEquals(ItemTransactionLedger.sha256Hex(record.payloadJson()),record.payloadHash());
                var obj=JsonParser.parseString(record.payloadJson()).getAsJsonObject();
                assertEquals(1L,obj.get("deathId").getAsLong());
                assertEquals(record.requestKey(),obj.get("request").getAsString());
                assertEquals(DeathDurability.ACTION,obj.get("action").getAsString());
                assertEquals(ItemTransactionLedger.sha256Hex(json.toJson(s)),obj.get("snapshotHash").getAsString());
                if (record.requestKey().equals(s.key())) {
                    assertEquals(s,json.fromJson(obj.get("snapshot"),Snapshot.class));
                    assertEquals(count-1,obj.getAsJsonArray("children").size());
                    if (count==2) {
                        var link=obj.getAsJsonArray("children").get(0).getAsJsonObject();
                        var child=f.ledger.findByTxId(c,UUID.fromString(link.get("tx").getAsString())).orElseThrow();
                        assertEquals(child.payloadHash(),link.get("hash").getAsString());
                        assertEquals(id.toString(),link.get("instance").getAsString());
                    }
                } else {
                    assertEquals(s.key()+"/"+id,record.requestKey());
                    assertEquals(0,obj.get("previousRevision").getAsInt());
                    assertEquals(dbRevision,obj.get("revision").getAsInt());
                    assertEquals(140,obj.get("previousDurability").getAsInt());
                    assertEquals(durability,obj.get("durability").getAsInt());
                }
                hashes.put(record.requestKey(),record.payloadHash());
            }
            if (count>0) assertTrue(hashes.containsKey(s.key()));
            emit("sqlite",Map.of("deathId",count==0 ? 0 : 1,"revision",dbRevision,"durability",durability,
                    "request",s.key(),"receiptHashes",hashes,"slot","WEAPON"));
            return null;
        }).join();
    }

    private Plan plan(WeaponCustody w) {
        return f.db.forGeneration(owner,1,c -> deaths.plan(c,w)).join();
    }

    // Explicit test orchestration across domain APIs, never a substitute for verifyAsync on Paper.
    private void reconcile(Snapshot s) {
        reconcile(s,Tier.T1);
    }

    private void reconcile(Snapshot s,Tier expected) {
        var before=input.live(key,slot);
        var first=plan(before);
        assertEquals(s.token(),first.claim());
        assertTrue(input.retained(first.before(),key,slot));
        input.apply(first);
        var after=input.live(key,slot);
        assertEquals(first.after(),after);
        assertEquals(1,input.writes());
        var second=plan(after);
        assertEquals(first.target(),second.target());
        assertEquals(first.claim(),second.claim());
        assertFalse(second.advance());
        var item=f.db.forGeneration(owner,1,c->store.eligible(c,after,player)).join();
        assertEquals(second.target(),item);
        gear.syncUpdatedItemInLoadout(owner,item);
        assertEquals(item,gear.getLoadout(owner).weapon().orElseThrow());
        admitted=after;
        assertEquals(expected,item.tier());
        measure("validated",true,expected);
    }

    private Snapshot committed(boolean core,boolean keep) {
        Snapshot s=capture(core,keep);
        var receipt=deaths.submit(s).join();
        assertEquals(1,receipt.deathId());
        assertEquals(s,receipt.snapshot());
        assertEquals(0,input.revision());
        evidence(s,1,130,2);
        measure("committed",false);
        return s;
    }

    @Test void int01CoreInputThroughReceiptAndCas() {
        reconcile(committed(true,true));
    }

    @Test void int02NativeInputDeliveredTwice() {
        var s=committed(false,true);
        assertEquals(1,deaths.submit(s).join().deathId());
        reconcile(s);
        evidence(s,1,130,2);
    }

    private void upgradeOverlap(boolean delayResult) throws Exception {
        var coordinator=f.coordinator();
        var before=admitted;
        var tx=UUID.randomUUID();
        var change=new WeaponCustody.Change(tx,"TIER_UPGRADE",id+"/0",before);
        var inTx=new CountDownLatch(1);
        var release=new CountDownLatch(1);
        // Real worker and SQL transaction. Only the upgrade business result is synthetic.
        coordinator.setCheckpointListenerForTest((at,which)->{
            if (at==TransactionCoordinator.TxCheckpoint.BEFORE_COMMIT && tx.equals(which)) {
                inTx.countDown();
                try { assertTrue(release.await(10,TimeUnit.SECONDS)); }
                catch(InterruptedException interrupted) { throw new AssertionError(interrupted); }
            }
        });
        var queue=new LinkedBlockingQueue<Runnable>();
        var upgrade=coordinator.executeAsync(tx,owner,change.action(),change.request(),c->{
            var item=f.items.findById(c,id).orElseThrow();
            var result=item.withNextRevision();
            assertTrue(f.items.updateWithRevision(c,result,0));
            return new TransactionCoordinator.WorkResult("{\"instanceId\":\""+id+"\",\"succeeded\":false,\"revision\":1}",null,result);
        },null);
        var notification=upgrade.thenApplyAsync(r->r,queue::add);
        Snapshot s;
        CompletableFuture<Receipt> pending;
        try {
            assertTrue(inTx.await(10,TimeUnit.SECONDS));
            assertTrue(coordinator.isPlayerBusy(owner));
            admitted=null;
            s=input.confirmed(key,false,true,State.MUTATION_PENDING,null,-1);
            pending=deaths.submit(s);
            assertFalse(pending.isDone());
            measure("overlap",false);
        } finally { release.countDown(); }
        var done=upgrade.join();
        assertTrue(done.isCommitted(),done.message());
        Runnable notify=queue.poll(10,TimeUnit.SECONDS);
        assertNotNull(notify);
        if (!delayResult) notify.run();
        assertEquals(-1,pending.join().revision());
        evidence(s,1,140,1);
        if (delayResult) {
            assertFalse(notification.isDone());
            notify.run(); // Test executor, not a Paper callback.
        }
        var result=notification.join();
        var issued=f.db.forGeneration(owner,1,c->f.ledger.findByTxId(c,tx).orElseThrow()).join();
        assertTrue(change.permits(issued,before,result.updatedItem(),key.sessionEpoch(),1));
        emit("upgrade",Map.of("upgradeReceipt",issued.payloadHash(),"tx",tx,
                "notificationAfterDeath",delayResult,"revision",result.updatedItem().revision()));
        assertThrows(CompletionException.class,()->plan(input.live(key,slot)));
        assertEquals(0,input.writes());
        measure("unresolvedUpgrade",false);
    }

    @Test void int03QueuedBehindOpenUpgrade() throws Exception { upgradeOverlap(false); }
    @Test void int04UpgradeNotificationConsumedAfterDeath() throws Exception { upgradeOverlap(true); }

    // Real business operation and worker. Only the input stack and main-thread dispatch are fixtures.
    private record Overlap(Snapshot snapshot, Runnable notice, UUID tx, Tier tier) {}

    private Overlap interruptedUpgrade(boolean afterAck, boolean success) throws Exception {
        var config = CraftingConfigLoader.loadEnhancement(Path.of("src/main/resources/config/enhancement.yml"));
        var rule = config.findUpgradeRule(Tier.T1).orElseThrow();
        var stone = registry.findStone(rule.stoneTier()).orElseThrow().id();
        f.db.forGeneration(owner,1,c -> {
            f.wallet.credit(c,owner,stone,rule.stoneCost());
            assertEquals(rule.goldCost(),f.players.creditGold(c,owner,rule.goldCost(),1234).orElseThrow().longValue());
            return null;
        }).join();
        var tx = UUID.randomUUID();
        var co = f.coordinator();
        var original = gear.getLoadout(owner).weapon().orElseThrow();
        var notice = new LinkedBlockingQueue<Runnable>();
        co.bindWeaponMutation(new TransactionCoordinator.WeaponMutation() {
            public void begin(TransactionCoordinator.Operation op, String action, String request) {
                UUID transaction=op.tx(), who=op.owner();
                long life=op.generation(), epoch=op.epoch();
                assertEquals(tx,transaction);
                assertEquals(owner,who);
                assertEquals(1,life);
                assertEquals(key.sessionEpoch(),epoch);
                assertEquals("TIER_UPGRADE",action);
                assertEquals(id+"/0",request);
                input.beginUpgrade(op,new WeaponCustody.Change(transaction,action,request,admitted));
                admitted = null;
            }
            public void finish(TransactionCoordinator.Operation op, TransactionCoordinator.TxOutcome outcome, Throwable error) {
                UUID transaction=op.tx(), who=op.owner();
                notice.add(() -> {
                    assertNull(error);
                    assertEquals(owner,who);
                    assertEquals(tx,transaction);
                    assertEquals(TransactionCoordinator.TxStatus.COMMITTED_DELIVERED,outcome.status());
                    input.lateNotification(op);
                });
            }
        });
        var checkpoint = afterAck ? TransactionCoordinator.TxCheckpoint.AFTER_ACK_BEFORE_SAVE
                                  : TransactionCoordinator.TxCheckpoint.BEFORE_COMMIT;
        var paused = new CountDownLatch(1);
        var release = new CountDownLatch(1);
        co.setCheckpointListenerForTest((at,which) -> {
            if (at != checkpoint || !tx.equals(which)) return;
            paused.countDown();
            try { assertTrue(release.await(15,TimeUnit.SECONDS)); }
            catch (InterruptedException interrupted) { throw new AssertionError(interrupted); }
        });
        var engine = new TierUpgradeEngine(co,registry,config,() -> success ? 0.0 : 0.99);
        var result = engine.upgrade(tx,owner,id,0);
        Snapshot s;
        CompletableFuture<Receipt> queued;
        try {
            assertTrue(paused.await(10,TimeUnit.SECONDS));
            assertTrue(co.isPlayerBusy(owner));
            s = input.interrupted(key,original,!afterAck);
            assertEquals(original,s.upgrade().original());
            assertEquals(tx,s.upgrade().change().tx());
            assertNull(s.weapon());
            queued = deaths.submit(s);
            assertFalse(queued.isDone());
            measure("suspended",false);
        } finally { release.countDown(); }
        var outcome = result.get(10,TimeUnit.SECONDS);
        assertEquals(TransactionCoordinator.TxStatus.COMMITTED_DELIVERED,outcome.status());
        var expected = success ? Tier.T2 : Tier.T1;
        assertEquals(original.withTier(expected).withNextRevision(),outcome.updatedItem());
        var receipt = queued.get(10,TimeUnit.SECONDS);
        assertEquals(new Receipt(1,s,-1,-1),receipt);
        assertEquals(receipt,deaths.submit(s).join());
        evidence(s,1,140,1);
        f.db.forGeneration(owner,1,c -> {
            var r = f.ledger.findByTxId(c,tx).orElseThrow();
            assertTrue(r.intact());
            assertEquals(outcome.payloadJson(),r.payloadJson());
            assertEquals(0,f.players.findByUuid(c,owner).orElseThrow().getGold());
            assertEquals(0,f.wallet.getBalance(c,owner,stone));
            var summary = f.ledger.findDeliveredByOwner(c,owner).stream()
                    .filter(x -> s.key().equals(x.requestKey())).findFirst().orElseThrow();
            var body = JsonParser.parseString(summary.payloadJson()).getAsJsonObject();
            assertEquals(2,body.get("version").getAsInt());
            assertEquals(r.payloadHash(),body.get("upgradeHash").getAsString());
            emit("linked",Map.of("checkpoint",checkpoint,"tx",tx,"request",r.requestKey(),
                    "upgradeHash",r.payloadHash(),"tier",expected,"death",s.token(),"state",r.state()));
            return null;
        }).join();
        assertEquals(0,input.revision());
        assertEquals(0,input.writes());
        measure("committedBeforeNotification",false);
        return new Overlap(s,notice.remove(),tx,expected);
    }

    @Test void int03RealUpgradeDuringDeath() throws Exception {
        var overlap = interruptedUpgrade(false,true);
        overlap.notice.run();
        measure("revokedCallback",false);
        reconcile(overlap.snapshot,overlap.tier);
        assertEquals(1,input.revision());
        assertEquals(Tier.T2,gear.getEffectiveLoadout(owner).weapon().orElseThrow().tier());
    }

    @Test void int04DelayedUpgradeAfterDeathAndCas() throws Exception {
        var overlap = interruptedUpgrade(true,true);
        slot = 12;
        reconcile(overlap.snapshot,overlap.tier);
        overlap.notice.run();
        overlap.notice.run();
        reconcile(overlap.snapshot,overlap.tier);
        assertEquals(1,input.writes());
        evidence(overlap.snapshot,1,140,1);
    }

    @Test void int04MissStillAdvancesExactlyOneRevision() throws Exception {
        var overlap = interruptedUpgrade(false,false);
        overlap.notice.run();
        reconcile(overlap.snapshot,overlap.tier);
        assertEquals(Tier.T1,gear.getEffectiveLoadout(owner).weapon().orElseThrow().tier());
        assertEquals(1,input.revision());
    }

    @Test void int04ReopenBeforeUpgradeCas() throws Exception {
        var overlap = interruptedUpgrade(true,true);
        var old = key;
        var oldPlan = plan(input.live(old,slot));
        input.retire(old);
        f.restart();
        bind();
        reload();
        assertNotEquals(old,key);
        assertFalse(input.retained(oldPlan.before(),key,slot));
        overlap.notice.run();
        measure("oldCallbackIgnored",false);
        evidence(overlap.snapshot,1,140,1);
        reconcile(overlap.snapshot,overlap.tier);
    }

    @Test void int03CompetingWriterBlocksRecovery() throws Exception {
        var overlap = interruptedUpgrade(false,true);
        f.db.forGeneration(owner,1,c -> {
            var r = f.ledger.findByTxId(c,overlap.tx).orElseThrow();
            assertTrue(f.ledger.recordPendingDelivery(c,UUID.randomUUID(),owner,r.action(),r.payloadJson(),r.requestKey()));
            return null;
        }).join();
        assertThrows(CompletionException.class,() -> plan(input.live(key,slot)));
        assertEquals(0,input.writes());
        measure("ambiguous",false);
    }

    @Test void int04ChangedReceiptAfterCasBlocksActivation() throws Exception {
        var overlap = interruptedUpgrade(true,true);
        var first = plan(input.live(key,slot));
        assertTrue(first.advance());
        input.apply(first);
        f.db.forGeneration(owner,1,c -> {
            var r = f.ledger.findByTxId(c,overlap.tx).orElseThrow();
            String changed = r.payloadJson().replace("\"pityTriggered\":false","\"pityTriggered\":true");
            assertNotEquals(r.payloadJson(),changed);
            // Isolated fault injection. Even an internally consistent substitute must fail the pinned hash.
            try (var q = c.prepareStatement("UPDATE item_tx_ledger SET payload_json=?, payload_hash=? WHERE tx_id=?")) {
                q.setString(1,changed);
                q.setString(2,ItemTransactionLedger.sha256Hex(changed));
                q.setString(3,overlap.tx.toString());
                assertEquals(1,q.executeUpdate());
            }
            assertTrue(f.ledger.findByTxId(c,overlap.tx).orElseThrow().intact());
            return null;
        }).join();
        assertThrows(CompletionException.class,() -> plan(input.live(key,slot)));
        assertEquals(1,input.writes());
        measure("substitutedReceipt",false);
    }

    @Test void int03UnacknowledgedUpgradeDoesNotAdvance() throws Exception {
        var overlap = interruptedUpgrade(false,true);
        f.db.forGeneration(owner,1,c -> {
            try (var q = c.prepareStatement("UPDATE item_tx_ledger SET state='COMMITTED_PENDING_DELIVERY' WHERE tx_id=?")) {
                q.setString(1,overlap.tx.toString());
                assertEquals(1,q.executeUpdate());
            }
            return null;
        }).join();
        assertThrows(CompletionException.class,() -> plan(input.live(key,slot)));
        assertEquals(0,input.writes());
        measure("unacknowledged",false);
    }

    @Test void int03AbsentTransactionCannotBindLaterUpgrade() {
        var tx = UUID.randomUUID();
        var original = gear.getLoadout(owner).weapon().orElseThrow();
        input.beginUpgrade(new TransactionCoordinator.Operation(owner,1,key.sessionEpoch(),tx),new WeaponCustody.Change(tx,"TIER_UPGRADE",id+"/0",admitted));
        admitted = null;
        var s = input.interrupted(key,original,true);
        assertEquals(-1,deaths.submit(s).join().revision());
        evidence(s,0,140,1);
        assertFalse(plan(input.live(key,slot)).advance());
        f.db.forGeneration(owner,1,c -> {
            assertTrue(f.items.updateWithRevision(c,original.withNextRevision(),0));
            String payload = "{\"instanceId\":\""+id+"\",\"succeeded\":false,\"pityTriggered\":false,"
                    + "\"tierBefore\":\"T1\",\"tierAfter\":\"T1\",\"pityCount\":1,\"revision\":1}";
            assertTrue(f.ledger.recordPendingDelivery(c,tx,owner,"TIER_UPGRADE",payload,id+"/0"));
            assertTrue(f.ledger.markDelivered(c,tx));
            return null;
        }).join();
        assertThrows(CompletionException.class,() -> plan(input.live(key,slot)));
        assertEquals(0,input.writes());
        measure("futureReceiptRejected",false);
    }

    @Test void int05RetireSessionBeforePlanConsumption() {
        var s=committed(true,true);
        var old=plan(input.live(key,slot));
        var retired=key;
        assertTrue(f.manager.sessions().endSession(owner,key.sessionEpoch()));
        input.retire(key);
        key=f.manager.sessions().beginSession(owner);
        assertFalse(f.manager.sessions().isCurrent(owner,retired.sessionEpoch()));
        assertFalse(input.retained(old.before(),key,slot));
        assertEquals(0,input.writes());
        evidence(s,1,130,2);
        measure("oldEpochRejected",false);
    }

    @Test void int06OwnerReturnsInAnotherSlot() {
        var s=committed(false,false);
        input.retire(key);
        var prior=plan(input.live(key,slot));
        slot=12;
        assertFalse(input.retained(prior.before(),key,slot));
        measure("moved",false);
        reconcile(s);
    }

    @Test void int07ForeignGenerationScopeCannotReadOrAdmit() {
        var s=committed(false,false);
        var stranger=UUID.randomUUID();
        var data=f.fresh(stranger);
        assertTrue(f.db.forCharacter(stranger,c->f.players.insert(c,data)).join());
        var other=f.manager.sessions().beginSession(stranger);
        var physical=input.live(other,slot);
        assertFalse(input.retained(physical,other,slot));
        assertThrows(CompletionException.class,()->f.db.forGeneration(stranger,1,c->deaths.plan(c,physical)).join());
        assertTrue(gear.getEffectiveLoadout(stranger).weapon().isEmpty());
        var actor=new SkillPorts.Actor(new SkillPorts.Life(other,1,UUID.randomUUID()),
                PlayerClass.VANGUARD.getId(),"human",1,90,346,0,Map.of());
        double power=new WeaponPowerBridge(gear,registry).resolve(actor,null).weaponPower();
        assertEquals(10.0,power);
        assertTrue(new EquipmentStatProvider(gear).getStatModifiers(data).isEmpty());
        emit("foreign",Map.of("uuid",stranger,"epoch",other.sessionEpoch(),"power",power,"modifiers",0));
        assertEquals(0,input.writes());
        evidence(s,1,130,2);
        measure("notInOwnerCustody",false);
    }

    @Test void int08ReplayAfterCas() {
        var s=committed(true,true);
        var old=plan(input.live(key,slot));
        reconcile(s);
        assertFalse(input.retained(old.before(),key,slot));
        assertEquals(1,deaths.submit(s).join().deathId());
        reconcile(s);
        assertEquals(1,input.writes());
        evidence(s,1,130,2);
    }

    @Test void int09IndeterminateCommitFreezesEffects() throws Exception {
        var s=capture(false,true);
        var future=f.db.forGeneration(owner,1,c->{
            var proxy=(Connection)Proxy.newProxyInstance(getClass().getClassLoader(),new Class<?>[]{Connection.class},
                    (object,method,args)->{
                        if (method.getName().equals("commit")) throw new SQLException("injected missing commit ACK");
                        try { return method.invoke(c,args); }
                        catch (InvocationTargetException ex) { throw ex.getCause(); }
                    });
            return deaths.apply(proxy,s);
        });
        var error=assertThrows(CompletionException.class,future::join);
        assertTrue(error.getCause().getMessage().contains("injected missing commit ACK"));
        assertTrue(f.db.requiresReconciliation());
        assertThrows(CompletionException.class,()->plan(input.live(key,slot)));
        measure("frozen",false);
        assertEquals(0,input.writes());
        f.restart();
        bind();
        reload();
        evidence(s,0,140,0);
        measure("noAutomaticCredit",false);
    }

    @Test void int10ReconnectWithOldStack() throws Exception {
        var s=committed(true,true);
        var original=key;
        input.retire(key);
        f.restart();
        bind();
        reload();
        assertNotEquals(original,key);
        measure("rehydrated",false);
        evidence(s,1,130,2);
        reconcile(s);
    }

    private UUID standaloneUpgrade(Tier tier, int revision, boolean success) throws Exception {
        var config = CraftingConfigLoader.loadEnhancement(Path.of("src/main/resources/config/enhancement.yml"));
        var rule = config.findUpgradeRule(tier).orElseThrow();
        var stone = registry.findStone(rule.stoneTier()).orElseThrow().id();
        f.db.forGeneration(owner,1,c -> {
            f.wallet.credit(c,owner,stone,rule.stoneCost());
            f.players.creditGold(c,owner,rule.goldCost(),1234).orElseThrow();
            return null;
        }).join();
        var tx = UUID.randomUUID();
        admitted = null;
        var outcome = new TierUpgradeEngine(f.coordinator(),registry,config,() -> success ? 0.0 : 0.999)
                .upgrade(tx,owner,id,revision).get(10,TimeUnit.SECONDS);
        assertEquals(TransactionCoordinator.TxStatus.COMMITTED_DELIVERED,outcome.status(),outcome.message());
        assertEquals(success ? tier.next().orElseThrow() : tier,outcome.updatedItem().tier());
        assertEquals(revision+1,outcome.updatedItem().revision());
        return tx;
    }

    private Plan recheck(Plan prior) {
        return f.db.forGeneration(owner,1,c -> deaths.recheck(c,input.live(key,slot),prior)).join();
    }

    @Test void standaloneUpgradeAfterDeathRestoresT3OnlyAfterRecheck() throws Exception {
        // Mirror 3U: T1 -> T2, death damage, independent T2 -> T3. Persist only the old stack.
        var firstTx = standaloneUpgrade(Tier.T1,0,true);
        var tierTwo = plan(input.live(key,slot));
        assertEquals(firstTx,tierTwo.upgrade().tx());
        input.apply(tierTwo);
        var checked = recheck(tierTwo);
        gear.syncUpdatedItemInLoadout(owner,checked.target());
        admitted=checked.after();
        var death=capture(true,true);
        assertEquals(2,deaths.submit(death).join().revision());
        var damage=plan(input.live(key,slot));
        input.apply(damage);
        admitted=recheck(damage).after();
        var upgrade=standaloneUpgrade(Tier.T2,2,true);
        var old = key;
        input.retire(old);
        f.restart();
        bind();
        reload();
        assertNotEquals(old,key);
        measure("beforeStandalone",false);
        int writes=input.writes();
        var prior=plan(input.live(key,slot));
        assertEquals(2,prior.before().revision());
        assertEquals(3,prior.after().revision());
        assertEquals(upgrade,prior.upgrade().tx());
        assertNull(prior.claim());
        assertFalse(input.retained(prior.before(),old,slot));
        input.apply(prior);
        measure("beforeSecondRead",false);
        var aligned=recheck(prior);
        assertFalse(aligned.advance());
        assertEquals(prior.target(),aligned.target());
        assertEquals(Tier.T3,aligned.target().tier());
        assertEquals(130,aligned.target().durability().current());
        assertEquals(writes+1,input.writes());
        assertFalse(plan(input.live(key,slot)).advance());
        gear.syncUpdatedItemInLoadout(owner,aligned.target());
        admitted=aligned.after();
        var actor=new SkillPorts.Actor(new SkillPorts.Life(key,1,UUID.randomUUID()),
                "vanguard","human",1,90,346,0,Map.of());
        assertEquals(23.76,new WeaponPowerBridge(gear,registry).resolve(actor,null).weaponPower(),1e-9);
        var mods=new EquipmentStatProvider(gear).getStatModifiers(player);
        assertEquals(7.92,mods.stream().filter(m->m.statType()==StatType.STR).mapToDouble(m->m.value()).sum(),1e-9);
        f.db.forGeneration(owner,1,c -> {
            assertEquals(0,f.players.findByUuid(c,owner).orElseThrow().getGold());
            assertEquals(0,f.wallet.getBalance(c,owner,"stone_t2"));
            assertEquals(5,f.ledger.findDeliveredByOwner(c,owner).size());
            return null;
        }).join();
    }

    @Test void standaloneMissPreservesTierAndRechecksRevision() throws Exception {
        var tx=standaloneUpgrade(Tier.T1,0,false);
        var first=plan(input.live(key,slot));
        assertEquals(tx,first.upgrade().tx());
        input.apply(first);
        assertEquals(Tier.T1,recheck(first).target().tier());
        assertEquals(1,input.writes());
    }

    @Test void standaloneCannotSkipRevisionOrUseForeignScope() throws Exception {
        standaloneUpgrade(Tier.T1,0,true);
        standaloneUpgrade(Tier.T2,1,true);
        assertThrows(CompletionException.class,()->plan(input.live(key,slot)));
        var live=input.live(key,slot);
        assertThrows(CompletionException.class,()->plan(new WeaponCustody(owner,2,live.epoch(),slot,id,live.template(),1)));
        assertThrows(CompletionException.class,()->plan(new WeaponCustody(UUID.randomUUID(),1,live.epoch(),slot,id,live.template(),1)));
        assertEquals(0,input.writes());
    }

    @Test void standaloneConflictingWriterBlocksCas() throws Exception {
        standaloneUpgrade(Tier.T1,0,true);
        f.db.forGeneration(owner,1,c -> {
            assertTrue(f.ledger.recordPendingDelivery(c,UUID.randomUUID(),owner,"INFUSE_RUNE","{}",id+"/0/rune"));
            return null;
        }).join();
        assertThrows(CompletionException.class,()->plan(input.live(key,slot)));
        assertEquals(0,input.writes());
    }

    @Test void standaloneSubstitutionAfterCasDoesNotActivate() throws Exception {
        var tx=standaloneUpgrade(Tier.T1,0,true);
        var first=plan(input.live(key,slot));
        input.apply(first);
        f.db.forGeneration(owner,1,c -> {
            var r=f.ledger.findByTxId(c,tx).orElseThrow();
            var changed=r.payloadJson().replace("\"pityTriggered\":false","\"pityTriggered\":true");
            assertNotEquals(r.payloadJson(),changed);
            try (var q=c.prepareStatement("UPDATE item_tx_ledger SET payload_json=?,payload_hash=? WHERE tx_id=?")) {
                q.setString(1,changed);
                q.setString(2,ItemTransactionLedger.sha256Hex(changed));
                q.setString(3,tx.toString());
                assertEquals(1,q.executeUpdate());
            }
            return null;
        }).join();
        assertThrows(CompletionException.class,()->recheck(first));
        measure("withheld",false);
    }

    @Test void standaloneRequiresDeliveredHashAndExactRequest() throws Exception {
        var tx=standaloneUpgrade(Tier.T1,0,true);
        for (var fault:List.of("state='COMMITTED_PENDING_DELIVERY'","request_key='stale'",
                "payload_hash='invalid'","action='EQUIP_REPAIR'")) {
            f.db.forGeneration(owner,1,c -> {
                c.setAutoCommit(false);
                try (var q=c.prepareStatement("UPDATE item_tx_ledger SET "+fault+" WHERE tx_id=?")) {
                    q.setString(1,tx.toString());
                    assertEquals(1,q.executeUpdate());
                    assertThrows(SQLException.class,()->deaths.plan(c,input.live(key,slot)));
                } finally { c.rollback(); c.setAutoCommit(true); }
                return null;
            }).join();
        }
        assertEquals(0,input.writes());
    }
}

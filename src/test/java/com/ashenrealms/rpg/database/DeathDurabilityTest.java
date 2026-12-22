package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.database.DeathDurability.*;
import com.ashenrealms.rpg.items.*;
import com.ashenrealms.rpg.skills.SkillPorts;
import com.ashenrealms.rpg.skills.WeaponPowerBridge;
import com.ashenrealms.rpg.stats.StatType;
import java.lang.reflect.*;
import java.nio.file.Path;
import java.sql.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

class DeathDurabilityTest {
    private final GenerationIdentityTest f = new GenerationIdentityTest();
    private final UUID owner = f.u, id = UUID.randomUUID(), world = UUID.randomUUID();
    private final EquipmentRepository slots = new EquipmentRepository();
    private ItemRegistry registry;
    private EquipmentManager gear;
    private WeaponTransactions store;
    private DeathDurability deaths;
    private CharacterData player;
    private WeaponCustody proof;
    private static final String TEMPLATE = "wpn_vanguard_greatsword";

    @BeforeEach void open(@TempDir Path dir) throws Exception {
        f.dir = dir;
        f.open();
        registry = ItemConfigLoader.loadFromPaths(Path.of("src/main/resources/config/items.yml"),
                Path.of("src/main/resources/config/runes.yml"));
        bind();
        var data = f.fresh(owner);
        data.setPlayerClass(PlayerClass.VANGUARD);
        assertTrue(f.db.forCharacter(owner,c -> f.players.insert(c,data)).join());
        player = f.row();
    }

    private void bind() {
        gear = new EquipmentManager(registry);
        gear.bindGeneration(f.db::generation);
        gear.bindWeaponGate((i,e) -> proof != null && proof.matches(i,e == 0 ? proof.epoch() : e,1));
        store = new WeaponTransactions(gear,slots,f.items,f.ledger,f.players,f.db);
        deaths = new DeathDurability(f.db,store,f.items,f.ledger);
    }

    @AfterEach void close() { f.close(); }

    private WeaponCustody held(int rev) { return new WeaponCustody(owner,1,11,7,id,TEMPLATE,rev); }

    private Snapshot damage(int dur, int rev) {
        return new Snapshot(owner,1,11,UUID.randomUUID(),world,"FALL",false,true,
                dur == 0 ? State.BROKEN : State.EFFECTIVE,held(rev),dur);
    }

    private Snapshot none(long life, State state) {
        return new Snapshot(owner,life,11,UUID.randomUUID(),world,"ENTITY_ATTACK",true,false,state,null,-1);
    }

    private void issue(int dur, int rev) {
        var item = ItemInstance.createNew(id,owner,registry.requireTemplate(TEMPLATE),Rarity.COMMON)
                .issuedFor(1).withDurability(new DurabilityState(dur,140)).withRevision(rev);
        f.db.forGeneration(owner,1,c -> {
            f.items.insert(c,item);
            var tx = UUID.randomUUID();
            String json = com.ashenrealms.rpg.crafting.DualMaterialCraftingEngine.craftPayload("recipe_wpn_vanguard_greatsword",item);
            f.ledger.recordPendingDelivery(c,tx,owner,"CRAFT_T1",json,"recipe_wpn_vanguard_greatsword");
            assertTrue(f.ledger.attempt(c,f.ledger.findByTxId(c,tx).orElseThrow(),null,"delivery",false));
            assertTrue(f.ledger.attempt(c,f.ledger.findByTxId(c,tx).orElseThrow(),"delivery",null,true));
            slots.equip(c,owner,EquipmentSlot.WEAPON,id);
            return null;
        }).join();
        gear.equip(player,EquipmentSlot.WEAPON,item);
    }

    private Armor issueArmor(EquipmentSlot slot) {
        String name = "armor_ashen_"+slot.name().toLowerCase(Locale.ROOT);
        var item = ItemInstance.createNew(UUID.randomUUID(),owner,registry.requireTemplate(name),Rarity.COMMON).issuedFor(1);
        f.db.forGeneration(owner,1,c -> {
            f.items.insert(c,item);
            UUID tx = UUID.randomUUID();
            var key = "recipe_" + name;
            var json = com.ashenrealms.rpg.crafting.DualMaterialCraftingEngine.craftPayload(key,item);
            assertTrue(f.ledger.recordPendingDelivery(c,tx,owner,"CRAFT_T1",json,key));
            assertTrue(f.ledger.attempt(c,f.ledger.findByTxId(c,tx).orElseThrow(),null,"delivery",false));
            assertTrue(f.ledger.attempt(c,f.ledger.findByTxId(c,tx).orElseThrow(),"delivery",null,true));
            slots.equip(c,owner,slot,item.instanceId());
            return null;
        }).join();
        return new Armor(slot,new WeaponCustody(owner,1,11,Armor.index(slot),item.instanceId(),name,0),
                item.durability().current());
    }

    private List<Armor> suit() {
        return Arrays.stream(EquipmentSlot.values()).filter(EquipmentSlot::isArmor).map(this::issueArmor).toList();
    }

    private Snapshot dropped(int dur,int rev) {
        return new Snapshot(owner,1,11,UUID.randomUUID(),world,"FALL",false,false,
                State.EFFECTIVE,held(rev),dur);
    }

    private ItemInstance savedWeapon() {
        return f.db.forGeneration(owner,1,c->f.items.findById(c,id).orElseThrow()).join();
    }

    private boolean allowsOff(ItemInstance saved) {
        return f.db.forGeneration(owner,1,c->deaths.allowsUnarmedJoin(c,owner,1,saved)).join();
    }

    @Test void lostAfterDropMayJoinOffAndRecoverOnlyOnRealPickup() throws Exception {
        issue(140,0);
        var before=savedWeapon();
        var receipt=deaths.submit(dropped(140,0)).join();
        f.restart();
        bind();
        var after=savedWeapon();
        assertFalse(allowsOff(before));
        assertTrue(allowsOff(after));
        assertTrue(allowsOff(after));
        assertEquals(after,savedWeapon());
        assertEquals(130,after.durability().current());
        assertEquals(1,after.revision());
        assertEquals(id,f.db.forGeneration(owner,1,c->store.saved(c,owner)).join());
        var pickup=plan(new WeaponCustody(owner,1,25,9,id,TEMPLATE,0));
        assertEquals(receipt.snapshot().token(),pickup.claim());
        assertTrue(pickup.advance());
        assertFalse(plan(pickup.after()).advance());
        assertEquals(3,f.scalar("SELECT count(*) FROM item_tx_ledger"));
    }

    @Test void offReceiptCannotGrantStatsBeforePickupReconciliation() {
        issue(140,0);
        deaths.submit(dropped(140,0)).join();
        var item=savedWeapon();
        gear.syncUpdatedItemInLoadout(owner,item);
        assertTrue(allowsOff(item));
        assertGate(0,10);
        proof=held(0);
        assertGate(0,10);
        var edge=plan(proof);
        var confirmed=f.db.forGeneration(owner,1,c->deaths.recheck(c,edge.after(),edge)).join();
        proof=confirmed.after();
        assertGate(6,18);
        assertFalse(plan(proof).advance());
        assertGate(6,18);
    }

    @Test void absenceWithoutDropDoesNotProveOff() {
        issue(140,0);
        assertFalse(allowsOff(savedWeapon()));
        deaths.submit(damage(140,0)).join();
        assertFalse(allowsOff(savedWeapon()));
    }

    @Test void laterKeepInventorySupersedesEarlierDrop() {
        issue(140,0);
        deaths.submit(dropped(140,0)).join();
        assertTrue(allowsOff(savedWeapon()));
        deaths.submit(damage(130,1)).join();
        assertFalse(allowsOff(savedWeapon()));
    }

    @Test void missingSavedSlotOrDifferentLifeCannotUseReceipt() {
        issue(140,0);
        deaths.submit(dropped(140,0)).join();
        var item=savedWeapon();
        assertFalse(allowsOff(new ItemInstance(id,owner,TEMPLATE,item.rarity(),item.tier(),
                item.durability(),item.revision(),0,item.sockets(),2)));
        assertTrue(f.db.forGeneration(owner,1,c->slots.unequip(c,owner,EquipmentSlot.WEAPON)).join());
        assertFalse(allowsOff(item));
    }

    @Test void deadJoinRechecksReceiptAcrossRestartAndNewSession() throws Exception {
        issue(140,0);
        var snapshot = damage(140,0);
        deaths.submit(snapshot).join();
        f.restart();
        bind();
        var stack = new WeaponCustody(owner,1,13,9,id,TEMPLATE,0);
        var edge = plan(stack);
        assertTrue(edge.advance());
        assertEquals(snapshot.token(),edge.claim());
        assertThrows(CompletionException.class, () -> f.db.forGeneration(owner,1,
                c -> deaths.recheck(c,stack,edge)).join());
        var verified = f.db.forGeneration(owner,1,c -> deaths.recheck(c,edge.after(),edge)).join();
        assertFalse(verified.advance());
        assertEquals(1,verified.target().revision());
        assertEquals(130,verified.target().durability().current());
        assertEquals(2,f.scalar("SELECT count(*) FROM item_tx_ledger WHERE action='DEATH_DURABILITY_V1'"));
    }

    @Test void suitAndWeaponReplayAndRestart() throws Exception {
        issue(140,0);
        var pieces=suit();
        assertEquals(4,pieces.size());
        var s=damage(140,0).withArmor(pieces);
        var receipt=deaths.submit(s).join();
        assertEquals(receipt,deaths.submit(s).join());
        assertEquals(6,f.scalar("SELECT count(*) FROM item_tx_ledger WHERE action='DEATH_DURABILITY_V1'"));
        f.restart();
        bind();
        assertTrue(plan(held(0)).advance());
        assertEquals(receipt,deaths.submit(s).join());
        for (var a:pieces) {
            var live=a.proof();
            var recovered=new WeaponCustody(owner,1,13,9,live.id(),live.template(),0);
            var edge=f.db.forGeneration(owner,1,c->deaths.armorPlan(c,a.slot(),recovered)).join();
            assertEquals(s.token(),edge.claim());
            assertEquals(1,edge.after().revision());
            assertEquals(a.durability()-10,edge.target().durability().current());
            assertFalse(f.db.forGeneration(owner,1,c->deaths.armorPlan(c,a.slot(),edge.after())).join().advance());
        }
    }

    @Test void armorOnlyBrokenAndConsecutiveDeaths() throws Exception {
        var piece=issueArmor(EquipmentSlot.BOOTS);
        var original=piece;
        for(int n=1;n<=12;n++) {
            var a=piece;
            var claim=none(1,State.NO_WEAPON).withArmor(List.of(a));
            assertEquals(n,deaths.submit(claim).join().deathId());
            var plan=f.db.forGeneration(owner,1,c->deaths.armorPlan(c,a.slot(),a.proof())).join();
            assertEquals(Math.min(n,11),plan.after().revision());
            assertEquals(Math.max(0,110-10*n),plan.target().durability().current());
            piece=new Armor(a.slot(),plan.after(),plan.target().durability().current());
        }
        assertThrows(CompletionException.class,()->f.db.forGeneration(owner,1,
                c->deaths.armorPlan(c,original.slot(),original.proof())).join());
    }

    @Test void armorDuplicateForeignOrStaleRejected() {
        var s=none(1,State.NO_WEAPON);
        var a=issueArmor(EquipmentSlot.HELMET);
        assertThrows(IllegalArgumentException.class,()->s.withArmor(List.of(a,a)));
        assertThrows(IllegalArgumentException.class,()->none(2,State.NO_WEAPON).withArmor(List.of(a)));
        assertThrows(IllegalArgumentException.class,()->new Armor(EquipmentSlot.BOOTS,a.proof(),120));
        assertThrows(CompletionException.class,()->deaths.submit(s.withArmor(List.of(
                new Armor(a.slot(),a.proof(),119)))).join());
    }

    @Test void lastArmorFailureRollsBackEverySlot() throws Exception {
        issue(140,0);
        var pieces=suit();
        var s=damage(140,0).withArmor(pieces);
        f.db.forGeneration(owner,1,c->{
            try(var st=c.createStatement()) {
                st.execute("CREATE TEMP TRIGGER stop_boot BEFORE UPDATE ON item_instances WHEN OLD.template_id='armor_ashen_boots' BEGIN SELECT RAISE(ABORT,'last slot'); END");
            }
            return null;
        }).join();
        assertThrows(CompletionException.class,()->deaths.submit(s).join());
        assertEquals(5,f.scalar("SELECT count(*) FROM item_instances WHERE revision=0 AND durability=max_durability"));
        assertEquals(0,f.scalar("SELECT count(*) FROM item_tx_ledger WHERE action='DEATH_DURABILITY_V1'"));
        assertEquals(0,f.scalar("SELECT count(*) FROM durability_death_ledger"));
    }

    private Plan plan(WeaponCustody w) {
        return f.db.forGeneration(owner,1,c -> deaths.plan(c,w)).join();
    }

    private void checkRows(int dur, int rev, int receipts) throws Exception {
        assertEquals(1,f.scalar("SELECT count(*) FROM item_instances"));
        assertEquals(dur,f.scalar("SELECT durability FROM item_instances"));
        assertEquals(rev,f.scalar("SELECT revision FROM item_instances"));
        assertEquals(receipts,f.scalar("SELECT count(*) FROM item_tx_ledger WHERE action='DEATH_DURABILITY_V1'"));
        assertEquals(0,f.scalar("SELECT count(*) FROM item_tx_ledger WHERE delivery_attempt IS NOT NULL OR state!='DELIVERED'"));
        assertEquals(1,f.scalar("SELECT count(*) FROM item_tx_ledger WHERE action='CRAFT_T1'"));
        assertEquals(receipts == 0 ? 0 : 1,f.scalar("SELECT count(*) FROM durability_death_ledger"));
    }

    @Test void duplicateClaimAndRestartBeforePdc() throws Exception {
        issue(140,0);
        var s = damage(140,0);
        var first = deaths.submit(s);
        var replay = deaths.submit(s);
        assertEquals(first.join(),replay.join());
        checkRows(130,1,2);
        f.restart();
        bind();
        assertEquals(first.join(),deaths.submit(s).join());
        var rejoined = new WeaponCustody(owner,1,17,8,id,TEMPLATE,0);
        var step = plan(rejoined);
        assertEquals(17,step.after().epoch());
        assertEquals(s.token(),step.claim());
        assertTrue(step.advance());
        assertFalse(plan(step.after()).advance());
        assertEquals(2,deaths.submit(damage(130,1)).join().deathId());
        assertThrows(CompletionException.class,() -> plan(rejoined));
        assertTrue(plan(step.after()).advance());
        checkRows(120,2,4);
    }

    @Test void noDeathInferredOnRestartBeforeReceipt() throws Exception {
        issue(140,0);
        var ignored = damage(140,0);
        f.restart();
        bind();
        assertFalse(plan(ignored.weapon()).advance());
        checkRows(140,0,0);
    }

    @Test void noWeaponResetAndSameUuidNewGeneration() {
        var s = none(1,State.NO_WEAPON);
        assertEquals(1,deaths.submit(s).join().deathId());
        assertTrue(f.manager.reviewReset(owner,1).thenCompose(r -> f.manager.resetConfirmed(owner,1,r)).join());
        f.create();
        assertEquals(2,f.db.generation(owner));
        assertThrows(CompletionException.class,() -> deaths.submit(s).join());
        var next = none(2,State.NO_WEAPON);
        assertEquals(1,deaths.submit(next).join().deathId());
        assertNotEquals(s.key(),next.key());
    }

    @Test void pendingAndAmbiguousCustodyCannotConsumeOrDeliver() throws Exception {
        issue(140,0);
        deaths.submit(none(1,State.MUTATION_PENDING)).join();
        deaths.submit(none(1,State.UNPROVEN)).join();
        checkRows(140,0,2);
        assertTrue(f.coordinator().reconcilePendingDeliveries(owner,(u,r) -> {
            throw new AssertionError("Death must never deliver");
        }).join().isEmpty());
        assertThrows(IllegalArgumentException.class,() -> f.coordinator().executeAsync(UUID.randomUUID(),
                owner,DeathDurability.ACTION,c -> {throw new AssertionError();},null));
        assertFalse(WeaponCustody.MUTATIONS.contains(DeathDurability.ACTION));
    }

    @Test void sequenceRewindCannotReuseDurableId() throws Exception {
        issue(140,0);
        deaths.submit(damage(140,0)).join();
        f.db.forGeneration(owner,1,c -> {
            try (var st = c.createStatement()) {
                return st.executeUpdate("UPDATE durability_death_ledger SET last_death_id=0");
            }
        }).join();
        assertThrows(CompletionException.class,()->deaths.submit(damage(130,1)).join());
        checkRows(130,1,2);
    }

    @Test void brokenCanBeDetached() throws Exception {
        issue(10,0);
        var result = deaths.submit(damage(10,0)).join();
        assertEquals(0,result.durability());
        var broken = plan(held(0));
        assertTrue(broken.target().isBroken());
        assertThrows(CompletionException.class,()->f.db.forGeneration(owner,1,c ->
                store.change(c,player,held(1),()->held(1),false)).join());
        f.db.forGeneration(owner,1,c -> store.change(c,player,held(1),()->held(1),true)).join();
        assertEquals(0,f.scalar("SELECT count(*) FROM player_equipment"));
        checkRows(0,1,2);
    }

    @Test void clampAtOneThenBrokenNoRevision() throws Exception {
        issue(1,0);
        assertEquals(0,deaths.submit(damage(1,0)).join().durability());
        var zero = deaths.submit(damage(0,1)).join();
        assertEquals(1,zero.revision());
        assertEquals(0,zero.durability());
        assertFalse(plan(held(1)).advance());
        checkRows(0,1,4);
    }

    @Test void revisionOverflowRollsBackMarker() throws Exception {
        issue(140,Integer.MAX_VALUE);
        assertThrows(CompletionException.class,()->deaths.submit(damage(140,Integer.MAX_VALUE)).join());
        checkRows(140,Integer.MAX_VALUE,0);
    }

    @Test void competingMutationAndStaleCallbacksCannotOverwrite() throws Exception {
        issue(140,0);
        var upgrade = f.db.forGeneration(owner,1,c -> {
            var current = f.items.findById(c,id).orElseThrow();
            return f.items.updateWithRevision(c,current.withNextRevision(),0);
        });
        var stale = deaths.submit(damage(140,0));
        assertTrue(upgrade.join());
        assertThrows(CompletionException.class,stale::join);
        assertThrows(CompletionException.class,()->plan(held(0)));
        checkRows(140,1,0);
        var wrong = new WeaponCustody(UUID.randomUUID(),1,11,7,id,TEMPLATE,1);
        assertThrows(CompletionException.class,()->plan(wrong));
        assertThrows(CompletionException.class,()->plan(new WeaponCustody(owner,1,11,7,id,"wrong",1)));
        assertThrows(IllegalArgumentException.class,()->new Snapshot(owner,1,11,UUID.randomUUID(),world,
                "FALL",false,false,State.EFFECTIVE,wrong,140));
    }

    @Test void malformedReceiptAndConflictingClaimFailClosed() {
        issue(140,0);
        var s = damage(140,0);
        deaths.submit(s).join();
        var other = new Snapshot(owner,1,11,s.token(),world,"VOID",false,true,State.EFFECTIVE,held(0),140);
        assertThrows(CompletionException.class,()->deaths.submit(other).join());
        f.db.forGeneration(owner,1,c -> {
            try (var st = c.createStatement()) {
                return st.executeUpdate("UPDATE item_tx_ledger SET payload_hash='invalid' WHERE action='DEATH_DURABILITY_V1'");
            }
        }).join();
        assertThrows(CompletionException.class,()->plan(held(0)));
        assertThrows(CompletionException.class,()->plan(held(1)));
    }

    private void assertGate(double str, double power) {
        var actor = new SkillPorts.Actor(new SkillPorts.Life(new SessionKey(owner,11),1,UUID.randomUUID()),
                PlayerClass.VANGUARD.getId(),"human",1,90,346,0,Map.of());
        assertEquals(power,new WeaponPowerBridge(gear,registry).resolve(actor,null).weaponPower());
        assertEquals(str,new EquipmentStatProvider(gear).getStatModifiers(player).stream()
                .filter(m->m.statType()==StatType.STR).mapToDouble(m->m.value()).sum());
    }

    @Test void powerAndStatsUseOnlyCurrentCustody() {
        issue(140,0);
        proof=held(0);
        assertGate(6,18);
        proof=null;
        var op=deaths.submit(damage(140,0));
        assertGate(0,10);
        op.join();
        var verified=plan(held(0));
        gear.syncUpdatedItemInLoadout(owner,verified.target());
        proof=held(0);
        assertGate(0,10);
        proof=verified.after();
        assertGate(6,18);
        proof=null;
        assertGate(0,10);
    }

    enum Fault { LOST_UPDATE, CHILD_INSERT, ACK_LOST, COMMIT_REJECTED, ROLLBACK }
    private Connection inject(Connection actual, Fault fault, AtomicInteger auto) {
        var inserts = new AtomicInteger();
        return (Connection) Proxy.newProxyInstance(getClass().getClassLoader(),new Class<?>[]{Connection.class},
                (proxy,method,args)->{
                    String name=method.getName();
                    if (name.equals("setAutoCommit") && Boolean.TRUE.equals(args[0])) auto.incrementAndGet();
                    if (name.equals("rollback") && fault==Fault.ROLLBACK) throw new SQLException("rollback failed");
                    if (name.equals("commit") && fault==Fault.COMMIT_REJECTED) throw new SQLException("commit refused");
                    if (name.equals("prepareStatement")) {
                        String sql=((String)args[0]).stripLeading();
                        if (fault==Fault.CHILD_INSERT && sql.startsWith("INSERT INTO item_tx_ledger")
                                && inserts.incrementAndGet()==2) throw new SQLException("child failed");
                        if (sql.startsWith("UPDATE item_instances") &&
                                (fault==Fault.LOST_UPDATE || fault==Fault.ROLLBACK)) {
                            PreparedStatement ps=actual.prepareStatement(sql);
                            return Proxy.newProxyInstance(getClass().getClassLoader(),
                                    new Class<?>[]{PreparedStatement.class},(p,m,a)->{
                                if (m.getName().equals("executeUpdate")) return 0;
                                return m.invoke(ps,a);
                            });
                        }
                    }
                    try {
                        Object result=method.invoke(actual,args);
                        if (name.equals("commit") && fault==Fault.ACK_LOST) throw new SQLException("lost ACK");
                        return result;
                    } catch (InvocationTargetException ex) { throw ex.getCause(); }
                });
    }

    @Test void lostUpdateAndChildFailureLeaveNoPartialRows() throws Exception {
        issue(140,0);
        for (var fault : List.of(Fault.LOST_UPDATE,Fault.CHILD_INSERT)) {
            var auto=new AtomicInteger();
            f.db.forGeneration(owner,1,c->{
                var ex=assertThrows(SQLException.class,()->deaths.apply(inject(c,fault,auto),damage(140,0)));
                assertEquals(fault==Fault.LOST_UPDATE ? "Durability CAS failed" : "child failed",ex.getMessage());
                return null;
            }).join();
            assertEquals(1,auto.get());
            checkRows(140,0,0);
        }
    }

    @Test void lostCommitAckReadsExactReceiptWithoutRetry() throws Exception {
        issue(140,0);
        var claim=damage(140,0);
        var result=f.db.forGeneration(owner,1,c ->
                deaths.apply(inject(c,Fault.ACK_LOST,new AtomicInteger()),claim)).join();
        assertEquals(1,result.deathId());
        assertEquals(claim.token(),plan(held(0)).claim());
        checkRows(130,1,2);
    }

    @Test void unknownCommitFreezesAndDoesNotRetry() {
        issue(140,0);
        assertThrows(CompletionException.class,()->f.db.forGeneration(owner,1,c ->
                deaths.apply(inject(c,Fault.COMMIT_REJECTED,new AtomicInteger()),damage(140,0))).join());
        assertTrue(f.db.requiresReconciliation());
        assertThrows(CompletionException.class,()->deaths.submit(damage(140,0)).join());
    }

    @Test void rollbackFailureNeverEnablesAutoCommit() {
        issue(140,0);
        var auto=new AtomicInteger();
        assertThrows(CompletionException.class,()->f.db.forGeneration(owner,1,c ->
                deaths.apply(inject(c,Fault.ROLLBACK,auto),damage(140,0))).join());
        assertTrue(f.db.requiresReconciliation());
        assertEquals(0,auto.get());
    }
}

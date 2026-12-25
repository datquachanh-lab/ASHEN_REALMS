package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.database.DeathDurability.*;
import com.ashenrealms.rpg.items.*;
import com.ashenrealms.rpg.skills.SkillPorts;
import com.ashenrealms.rpg.skills.WeaponPowerBridge;
import com.ashenrealms.rpg.stats.StatType;
import com.ashenrealms.rpg.listeners.OperationProbeTest;
import java.nio.file.Path;
import java.sql.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

class DuplicateDeathTest {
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
        data.setXp(100);
        data.setPlayerClass(PlayerClass.VANGUARD);
        assertTrue(f.db.forCharacter(owner,c -> f.players.insert(c,data)).join());
        player = f.row();
        issue(140,0);
        armor=suit();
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


    private List<Armor> armor;
    private final SessionKey session = new SessionKey(owner,11);

    private Snapshot snapshot(UUID token, boolean routed, boolean keep) {
        return new Snapshot(owner,1,11,token,world,"ENTITY_ATTACK",routed,keep,
                State.EFFECTIVE,held(0),140).withArmor(armor);
    }
    private Receipt commit(Snapshot s) {
        return deaths.submitConfirmed(s,false,f.manager).join();
    }
    private ItemInstance item(UUID i) {
        return f.db.forGeneration(owner,1,c->f.items.findById(c,i).orElseThrow()).join();
    }
    private void verify(Snapshot s,int count) throws Exception {
        assertEquals(count,f.scalar("SELECT count(*) FROM item_tx_ledger WHERE action='DEATH_XP_V1' AND state='DELIVERED'"));
        assertEquals(count*6,f.scalar("SELECT count(*) FROM item_tx_ledger WHERE action='DEATH_DURABILITY_V1'"));
        assertEquals(0,f.scalar("SELECT count(*) FROM item_tx_ledger WHERE action LIKE 'DEATH_%' AND state!='DELIVERED'"));
        assertEquals(count==1?90:81,f.row().getXp());
        assertEquals(count,item(id).revision());
        assertEquals(140-count*10,item(id).durability().current());
        for (Armor a:s.pieces()) {
            var current=item(a.proof().id());
            assertEquals(count,current.revision());
            assertEquals(a.durability()-10,current.durability().current());
        }
    }

    private void dispatch(int n) throws Exception {
        var life = new com.ashenrealms.rpg.character.SessionRegistry();
        var key = life.beginSession(owner);
        var resources=new com.ashenrealms.rpg.resources.ResourceManager(com.ashenrealms.rpg.resources.ResourceMaxChangePolicy.CLAMP_CURRENT);
        var stats = new com.ashenrealms.rpg.stats.StatManager(null,null,null);
        resources.initializeOrSync(owner,stats.recalculate(player,key.sessionEpoch()));
        var combat = new com.ashenrealms.rpg.combat.CombatLife(life,resources,
                com.ashenrealms.rpg.combat.CombatClock.system());
        assertTrue(combat.enter(key));
        boolean nativeFirst=n==4;
        var gate=new OperationProbeTest(session,world,!nativeFirst);
        if (nativeFirst) gate.arrive();
        for (var type:com.ashenrealms.rpg.resources.ResourceType.values()) {
            switch(type) {
                case HP, POISE -> resources.applyLossUpToCurrent(owner,type,Double.MAX_VALUE);
                case MP, STA -> assertTrue(resources.consume(owner,type,resources.getCurrent(owner,type)).isSuccess());
            }
            assertEquals(0,resources.getCurrent(owner,type),1e-8);
        }
        long claim=combat.claim(key);
        assertTrue(claim>0);
        if (n==3 || n==4 || n==6) assertEquals(0,combat.claim(key));
        if (!nativeFirst) gate.arrive();
        if (n==6 || n==5) gate.nested();
        gate.confirm();
        if (n==2) gate.duplicate();
        var s=snapshot(gate.token(),!nativeFirst,n!=10&&n!=19);
        CompletableFuture<Receipt> pending;
        if (n==13 || n==14) {
            var entered = new CountDownLatch(1);
            var hold = new CountDownLatch(1);
            var barrier=f.db.runAsync(c->{
                entered.countDown();
                try { if(!hold.await(5,TimeUnit.SECONDS)) throw new AssertionError(); }
                catch(InterruptedException ex) { throw new AssertionError(ex); }
            });
            try {
                assertTrue(entered.await(3,TimeUnit.SECONDS));
                pending=deaths.submitConfirmed(s,false,f.manager);
                assertFalse(pending.isDone());
                combat.quit(key);
                gate.end();
                if(n==14) {
                    assertTrue(combat.enter(life.beginSession(owner)));
                    gate.stale();
                }
            } finally { hold.countDown(); }
            barrier.join();
        } else pending=deaths.submitConfirmed(s,false,f.manager);
        var r=pending.join();
        assertEquals(gate.token(),r.snapshot().token());
        assertEquals(s.keepInventory(),r.snapshot().keepInventory());
        assertEquals(!nativeFirst,r.snapshot().routed());
        if (n==7) assertEquals(r,commit(s));
        if (n==8) { assertEquals(90,f.row().getXp());assertEquals(r,commit(s)); }
        if (n==10) { gate.duplicate();assertEquals(r,commit(s)); }
        combat.settle(key,claim,true);
        if (n==13 || n==14) {
            assertFalse(combat.current(key));
            assertFalse(combat.recover(key,()->fail("old resource callback")));
        } else {
            gate.respawn();
            var calls=new AtomicInteger();
            assertTrue(combat.recover(key,calls::incrementAndGet));
            for (var type:com.ashenrealms.rpg.resources.ResourceType.values())
                assertEquals(resources.getMax(owner,type),resources.getCurrent(owner,type),1e-8);
            if (n==9) {
                gate.duplicate();
                var hp=com.ashenrealms.rpg.resources.ResourceType.HP;
                resources.applyLossUpToCurrent(owner,hp,1);
                assertFalse(combat.recover(key,calls::incrementAndGet));
                assertEquals(resources.getMax(owner,hp)-1,resources.getCurrent(owner,hp),1e-8);
            }
            assertEquals(1,calls.get());
            gate.end();
        }
        if (n==17 || n==18) { f.restart();bind();assertEquals(r,commit(s)); }
        if (n==19) {
            var foreign=new WeaponCustody(UUID.randomUUID(),1,11,8,id,TEMPLATE,0);
            assertThrows(CompletionException.class,()->f.db.forGeneration(owner,1,c->deaths.plan(c,foreign)).join());
        }
        verify(s,1);
    }

    @Test void dup01Lethal() throws Exception { dispatch(1); }
    @Test void dup02PaperReplay() throws Exception { dispatch(2); }
    @Test void dup03CoreReplay() throws Exception { dispatch(3); }
    @Test void dup04NativeFirst() throws Exception { dispatch(4); }
    @Test void dup05CoreFirst() throws Exception { dispatch(5); }
    @Test void dup06Nested() throws Exception { dispatch(6); }
    @Test void dup07CommittedReplay() throws Exception { dispatch(7); }
    @Test void dup08XpReplay() throws Exception { dispatch(8); }
    @Test void dup09ResourceGate() throws Exception { dispatch(9); }
    @Test void dup10AfterDrops() throws Exception { dispatch(10); }
    @Test void dup11UpgradePending() throws Exception {
        var s=none(1,State.MUTATION_PENDING).withArmor(armor)
                .captureUpgrade(new WeaponCustody.Change(UUID.randomUUID(),"TIER_UPGRADE",id+"/0",held(0)),item(id));
        assertNotNull(s.upgrade());
        assertEquals(commit(s),commit(s));
        assertEquals(0,item(id).revision());
        assertEquals(5,f.scalar("SELECT count(*) FROM item_tx_ledger WHERE action='DEATH_DURABILITY_V1'"));
        assertEquals(90,f.row().getXp());
    }
    @Test void dup12ArmorWithoutProof() throws Exception {
        var s=damage(140,0).withArmor(armor.subList(1,4));
        assertEquals(commit(s),commit(s));
        assertEquals(0,item(armor.getFirst().proof().id()).revision());
        assertEquals(5,f.scalar("SELECT count(*) FROM item_tx_ledger WHERE action='DEATH_DURABILITY_V1'"));
        assertEquals(90,f.row().getXp());
    }
    @Test void dup13RetireBeforeSettlement() throws Exception { dispatch(13); }
    @Test void dup14OldEpoch() throws Exception { dispatch(14); }
    @Test void dup15Generation() throws Exception {
        var gate=new OperationProbeTest(session,world,true);
        gate.stale();
        assertThrows(CompletionException.class,()->commit(none(2,State.NO_WEAPON)));
        assertEquals(100,f.row().getXp());
        assertEquals(0,item(id).revision());
    }
    @Test void dup16DistinctLives() throws Exception {
        var first=damage(140,0).withArmor(armor);
        var a=commit(first);
        var updated=armor.stream().map(x->new Armor(x.slot(),new WeaponCustody(owner,1,11,
                Armor.index(x.slot()),x.proof().id(),x.proof().template(),1),x.durability()-10)).toList();
        var second=damage(130,1).withArmor(updated);
        var b=commit(second);
        assertEquals(a.deathId()+1,b.deathId());
        assertNotEquals(first.token(),second.token());
        assertEquals(a,commit(first));
        verify(second,2);
    }
    @Test void dup17ReopenAfterCommit() throws Exception { dispatch(17); }
    @Test void dup18Keep() throws Exception { dispatch(18); }
    @Test void xpReceiptFailureRollsBackAllFiveItems() throws Exception {
        f.db.forGeneration(owner,1,c->{
            try(var st=c.createStatement()) {
                st.execute("CREATE TEMP TRIGGER reject_xp BEFORE INSERT ON item_tx_ledger WHEN NEW.action='DEATH_XP_V1' BEGIN SELECT RAISE(ABORT,'fixture'); END");
            }
            return null;
        }).join();
        assertThrows(CompletionException.class,()->commit(damage(140,0).withArmor(armor)));
        assertEquals(100,f.row().getXp());
        assertEquals(0,f.scalar("SELECT count(*) FROM item_tx_ledger WHERE action LIKE 'DEATH_%'"));
        assertEquals(0,item(id).revision());
        for(var a:armor) assertEquals(0,item(a.proof().id()).revision());
    }
    @Test void dup19Drop() throws Exception { dispatch(19); }
}

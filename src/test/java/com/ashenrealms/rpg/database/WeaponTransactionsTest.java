package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.items.*;
import com.ashenrealms.rpg.skills.SkillPorts;
import com.ashenrealms.rpg.skills.WeaponPowerBridge;
import com.ashenrealms.rpg.stats.StatType;
import java.nio.file.Path;
import java.sql.*;
import java.util.*;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

class WeaponTransactionsTest {
    private final GenerationIdentityTest f = new GenerationIdentityTest();
    private final UUID owner = f.u;
    private EquipmentManager gear;
    private WeaponTransactions store;
    private CharacterData player;
    private WeaponCustody first, second, proof;
    private ItemRegistry registry;
    private final EquipmentRepository slots = new EquipmentRepository();

    @BeforeEach void init(@TempDir Path dir) throws Exception {
        f.dir = dir;
        f.open();
        registry = ItemConfigLoader.loadFromPaths(Path.of("src/main/resources/config/items.yml"),
                Path.of("src/main/resources/config/runes.yml"));
        gear = new EquipmentManager(registry);
        gear.bindGeneration(f.db::generation);
        gear.bindWeaponGate((item, epoch) -> proof != null && proof.matches(item, epoch == 0 ? 11 : epoch, 1));
        store = new WeaponTransactions(gear, slots, f.items, f.ledger, f.players, f.db);
        var data = f.fresh(owner);
        data.setPlayerClass(PlayerClass.VANGUARD);
        assertTrue(f.db.forCharacter(owner, c -> f.players.insert(c, data)).join());
        player = f.row();
        first = issue(7);
        second = issue(8);
    }

    @AfterEach void close() { f.close(); }

    private WeaponCustody issue(int index) throws SQLException {
        UUID id = UUID.randomUUID(), tx = UUID.randomUUID();
        var template = registry.requireTemplate("wpn_vanguard_greatsword");
        var item = ItemInstance.createNew(id, owner, template, Rarity.COMMON).issuedFor(1);
        return f.db.executeSync(c -> {
            try (var scope = GenerationFence.bind(c, owner, 1)) {
                f.items.insert(c, item);
                String json = com.ashenrealms.rpg.crafting.DualMaterialCraftingEngine.craftPayload("recipe_wpn_vanguard_greatsword",item);
                f.ledger.recordPendingDelivery(c, tx, owner, "CRAFT_T1", json, "recipe_wpn_vanguard_greatsword");
                assertTrue(f.ledger.attempt(c, f.ledger.findByTxId(c,tx).orElseThrow(), null, "claim", false));
                assertTrue(f.ledger.attempt(c, f.ledger.findByTxId(c,tx).orElseThrow(), "claim", null, true));
                return new WeaponCustody(owner, 1, 11, index, id, item.templateId(), 0);
            }
        });
    }

    @Test void labelBatchReadsOneLedgerAndKeepsIndependentFences() throws Exception {
        f.db.executeSync(c -> {
            try (var scope = GenerationFence.bind(c, owner, 1)) {
                var reads = new AtomicInteger();
                var counted = (Connection) java.lang.reflect.Proxy.newProxyInstance(getClass().getClassLoader(),
                        new Class<?>[]{Connection.class}, (proxy,method,args) -> {
                            if (method.getName().equals("prepareStatement") && args[0].toString().contains("FROM item_tx_ledger"))
                                reads.incrementAndGet();
                            try { return method.invoke(c,args); }
                            catch (java.lang.reflect.InvocationTargetException e) { throw e.getCause(); }
                        });
                var refused = new ArrayList<String>();
                var id = first.id();
                var key = first.template();
                var labels = store.storedLabels(counted,owner,1,11,List.of(first,second,
                        new WeaponCustody(owner,2,11,7,id,key,0),
                        new WeaponCustody(owner,1,12,7,id,key,0),
                        new WeaponCustody(owner,1,11,7,id,key,1),
                        new WeaponCustody(owner,1,11,36,id,key,0),
                        new WeaponCustody(UUID.randomUUID(),1,11,7,id,key,0)),refused::add);
                assertEquals(1,reads.get());
                assertEquals(5,refused.size());
                assertEquals(Set.of(first,second),labels.keySet());
                assertEquals(id,labels.get(first).instanceId());
                assertEquals(second.id(),labels.get(second).instanceId());
                assertThrows(SQLException.class,()->store.storedLabels(c,owner,2,11,List.of(first),refused::add));
                var tx = UUID.randomUUID();
                var row = f.ledger.findDeliveredByOwner(c,owner).stream()
                        .filter(r->r.payloadJson().contains(id.toString())).findFirst().orElseThrow();
                f.ledger.recordPendingDelivery(c,tx,owner,"CRAFT_T1",row.payloadJson(),"duplicate-proof");
                assertTrue(f.ledger.attempt(c,f.ledger.findByTxId(c,tx).orElseThrow(),null,"dup",false));
                assertTrue(f.ledger.attempt(c,f.ledger.findByTxId(c,tx).orElseThrow(),"dup",null,true));
                assertEquals(Set.of(second),store.storedLabels(counted,owner,1,11,
                        List.of(first,second),refused::add).keySet());
                assertEquals(2,reads.get());
            }
            return null;
        });
    }

    private void change(WeaponCustody held, boolean remove) throws SQLException {
        f.db.executeSync(c -> {
            try (var scope = GenerationFence.bind(c, owner, 1)) {
                var item = store.change(c, player, held, () -> held, remove);
                assertTrue(c.getAutoCommit());
                assertEquals(remove ? null : held.id(), store.saved(c,owner));
                if (remove) gear.unequip(owner, EquipmentSlot.WEAPON);
                else gear.equip(player, EquipmentSlot.WEAPON, item);
                proof = remove ? null : held;
            }
            return null;
        });
    }

    private double power(long session) {
        var life = new SkillPorts.Life(new SessionKey(owner,session), 1, UUID.randomUUID());
        var actor = new SkillPorts.Actor(life, PlayerClass.VANGUARD.getId(),"human",1,90,346,0,Map.of());
        return new WeaponPowerBridge(gear,registry).resolve(actor,null).weaponPower();
    }

    private double bonus(StatType key) {
        return new EquipmentStatProvider(gear).getStatModifiers(player).stream()
                .filter(m -> m.statType() == key).mapToDouble(m -> m.value()).sum();
    }

    @Test void equipRepeatReplaceAndRemoveDoNotStack() throws Exception {
        assertEquals(10.0,power(11));
        for (var w : List.of(first, first, second)) {
            change(w,false);
            assertEquals(18.0,power(11));
            assertEquals(6.0,bonus(StatType.STR));
            assertEquals(3.0,bonus(StatType.VIT));
            assertEquals(1,f.scalar("SELECT count(*) FROM player_equipment"));
        }
        change(second,true);
        assertEquals(10.0,power(11));
        assertEquals(0.0,bonus(StatType.STR));
        assertEquals(2,f.scalar("SELECT count(*) FROM item_instances"));
    }

    @Test void savedSlotAloneNeverGrantsBonusesOnRejoinOrLoss() throws Exception {
        change(first,false);
        assertEquals(10.0,power(12));
        proof = null;
        assertEquals(10.0,power(11));
        assertEquals(0.0,bonus(StatType.VIT));
        assertEquals(1,f.scalar("SELECT count(*) FROM player_equipment"));
        proof = second;
        assertEquals(10.0,power(11));
        assertEquals(0.0,bonus(StatType.STR));
    }

    @Test void rollbackWhenPhysicalProofDisappearsBeforeCommit() throws Exception {
        var calls = new AtomicInteger();
        f.db.executeSync(c -> {
            try (var scope = GenerationFence.bind(c,owner,1)) {
                assertThrows(SQLException.class, () -> store.change(c,player,first,
                        () -> calls.incrementAndGet() == 3 ? null : first,false));
                assertEquals(3,calls.get());
                assertNull(store.saved(c,owner));
                assertTrue(c.getAutoCommit());
            }
            return null;
        });
        assertEquals(0.0,bonus(StatType.STR));
        assertEquals(10.0,power(11));
    }

    @Test void staleOwnerGenerationRevisionAndWrongClass() throws Exception {
        for (var wrong : List.of(
                new WeaponCustody(UUID.randomUUID(),1,11,7,first.id(),first.template(),0),
                new WeaponCustody(owner,2,11,7,first.id(),first.template(),0),
                new WeaponCustody(owner,1,11,7,first.id(),first.template(),1)))
            assertThrows(SQLException.class, () -> change(wrong,false));
        player.setPlayerClass(PlayerClass.ARCANIST);
        assertThrows(IllegalArgumentException.class, () -> change(first,false));
        assertEquals(0,f.scalar("SELECT count(*) FROM player_equipment"));
    }

    @Test void committedMissAndSuccessUseSeparateRealReceipts() throws Exception {
        // Synthetic SQLite transition fixtures. Do not alter RNG or any upgrade rule.
        for (boolean success : List.of(false,true)) {
            var w = success ? second : first;
            change(w,false);
            proof = null;
            var tx = UUID.randomUUID();
            var step = new WeaponCustody.Change(tx,"TIER_UPGRADE",w.id()+"/0",w);
            var result = f.coordinator().executeAsync(tx,owner,step.action(),step.request(),c -> {
                var old = f.items.findById(c,w.id()).orElseThrow();
                var next = (success ? old.withTier(Tier.T2) : old).withNextRevision();
                assertTrue(f.items.updateWithRevision(c,next,0));
                var body = "{\"instanceId\":\""+w.id()+"\",\"succeeded\":"+success+",\"revision\":1}";
                return new com.ashenrealms.rpg.crafting.TransactionCoordinator.WorkResult(body,null,next);
            },null).join();
            assertTrue(result.isCommitted(),result.message());
            var receipt = f.db.forCharacter(owner,c -> f.ledger.findByTxId(c,tx).orElseThrow()).join();
            var updated = f.db.forCharacter(owner,c -> f.items.findById(c,w.id()).orElseThrow()).join();
            assertTrue(step.permits(receipt,w,updated,11,1));
            assertFalse(step.permits(receipt,w,updated,12,1));
            assertFalse(step.permits(receipt,null,updated,11,1));
            assertFalse(step.permits(receipt,w,updated,11,2));
            assertFalse(step.permits(receipt,w,updated.withNextRevision(),11,1));
            assertFalse(step.permits(null,w,updated,11,1));
            assertEquals(10.0,power(11));
            assertThrows(SQLException.class, () -> change(w,false));
        }
    }
}

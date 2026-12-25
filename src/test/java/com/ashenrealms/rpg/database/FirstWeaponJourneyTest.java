package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.crafting.*;
import com.ashenrealms.rpg.items.*;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.skills.SkillPorts;
import com.ashenrealms.rpg.skills.WeaponPowerBridge;
import com.ashenrealms.rpg.stats.StatType;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;
import static com.ashenrealms.rpg.crafting.TransactionCoordinator.TxStatus.*;

/** Synthetic balances and custody only. No Paper inventory or live reward grants. */
class FirstWeaponJourneyTest {
    @TempDir Path root;
    private record Starter(PlayerClass job, String template, int gold, int shards, double power,
                           Map<StatType, Double> stats) {}

    @TestFactory List<DynamicTest> firstWeapons() throws Exception {
        Path cfg = Path.of("src/main/resources/config");
        var registry = ItemConfigLoader.loadFromPaths(cfg.resolve("items.yml"),cfg.resolve("runes.yml"));
        var recipes = CraftingConfigLoader.loadRecipes(cfg.resolve("recipes.yml"));
        var starters = List.of(
                new Starter(PlayerClass.VANGUARD,"wpn_vanguard_greatsword",150,4,18,Map.of(StatType.STR,6d,StatType.VIT,3d)),
                new Starter(PlayerClass.ARCANIST,"wpn_arcanist_staff",160,3,16,Map.of(StatType.INT,7d,StatType.WIS,3d)),
                new Starter(PlayerClass.RANGER,"wpn_ranger_longbow",155,3,16,Map.of(StatType.DEX,6d,StatType.CRIT,3d)),
                new Starter(PlayerClass.WARDEN,"wpn_warden_tower_mace",165,3,15,Map.of(StatType.WIS,5d,StatType.VIT,4d)));
        var cases = new ArrayList<DynamicTest>();
        for (var race : Race.values()) for (var starter : starters) {
            String name = race.name()+"_"+starter.job();
            cases.add(DynamicTest.dynamicTest(name, () -> {
                var f = new GenerationIdentityTest();
                f.dir = Files.createDirectory(root.resolve(name));
                try {
                    f.open();
                    check(f,race,starter,registry,new DualMaterialCraftingEngine(f.coordinator(),registry,recipes));
                } finally { f.close(); }
            }));
        }
        assertEquals(28,cases.size());
        return cases;
    }

    private void check(GenerationIdentityTest f, Race race, Starter s, ItemRegistry registry,
                       DualMaterialCraftingEngine forge) throws Exception {
        UUID owner = f.u;
        var data = f.fresh(owner);
        data.setRace(race);
        data.setPlayerClass(s.job());
        assertTrue(f.db.forCharacter(owner,c -> f.players.insert(c,data)).join());
        f.db.forGeneration(owner,1,c -> {
            f.players.creditGold(c,owner,150,1000).orElseThrow();
            f.wallet.credit(c,owner,"mat_floor_01",4);
            f.wallet.credit(c,owner,"mat_floor_02",2);
            return true;
        }).join();
        String key = "recipe_"+s.template();
        if (s.gold()>150) {
            assertEquals(REJECTED_INSUFFICIENT_RESOURCES,
                    forge.craft(UUID.randomUUID(),owner,key,Tier.T1,(id,row)->fail("unpaid delivery")).join().status());
            assertEquals(0,f.scalar("SELECT count(*) FROM item_instances"));
            assertEquals(0,f.scalar("SELECT count(*) FROM item_tx_ledger"));
            f.db.forGeneration(owner,1,c -> {
                assertEquals(150L,f.players.findGold(c,owner).orElseThrow());
                assertEquals(4L,f.wallet.getBalance(c,owner,"mat_floor_01"));
                assertEquals(2L,f.wallet.getBalance(c,owner,"mat_floor_02"));
                return f.players.creditGold(c,owner,s.gold()-150,1001).orElseThrow();
            }).join();
        }
        var tx = UUID.randomUUID();
        var delivered = new AtomicInteger();
        var result = forge.craft(tx,owner,key,Tier.T1,(id,row)->{
            assertEquals(owner,id);
            assertEquals(tx,row.txId());
            assertEquals(1,row.generation());
            assertNotNull(row.attempt());
            return delivered.incrementAndGet()==1;
        }).join();
        assertEquals(COMMITTED_DELIVERED,result.status());
        var item = result.updatedItem();
        assertEquals(s.template(),item.templateId());
        assertEquals(Tier.T1,item.tier());
        assertEquals(Rarity.COMMON,item.rarity());
        assertEquals(0,item.revision());
        assertEquals(1,item.generation());
        assertTrue(item.isOwnedBy(owner));
        assertEquals(IDEMPOTENT_REPLAY,forge.craft(tx,owner,key,Tier.T1,
                (id,row)->delivered.incrementAndGet()==1).join().status());
        assertEquals(1,delivered.get());
        f.restart();
        var row = f.row();
        assertEquals(race,row.getRace());
        assertEquals(s.job(),row.getPlayerClass());
        assertEquals(1,f.scalar("SELECT count(*) FROM item_instances"));
        assertEquals(1,f.scalar("SELECT count(*) FROM item_tx_ledger"));
        var held = new WeaponCustody(owner,1,21,7,item.instanceId(),s.template(),0);
        var gear = new EquipmentManager(registry);
        gear.bindGeneration(f.db::generation);
        gear.bindWeaponGate((candidate,epoch)->held.matches(candidate,epoch==0?21:epoch,1));
        var store = new WeaponTransactions(gear,new EquipmentRepository(),f.items,f.ledger,f.players,f.db);
        var provider = new EquipmentStatProvider(gear);
        var bridge = new WeaponPowerBridge(gear,registry);
        var life = new SkillPorts.Life(new SessionKey(owner,21),1,UUID.randomUUID());
        var actor = new SkillPorts.Actor(life,s.job().getId(),race.getId(),row.getLevel(),90,346,0,Map.of());
        assertEquals(WeaponPowerBridge.WeaponState.UNEQUIPPED,bridge.resolve(actor,null).state());
        f.db.forGeneration(owner,1,c -> {
            assertEquals(0L,f.players.findGold(c,owner).orElseThrow());
            assertEquals(4L-s.shards(),f.wallet.getBalance(c,owner,"mat_floor_01"));
            assertEquals(0L,f.wallet.getBalance(c,owner,"mat_floor_02"));
            assertEquals(item,store.storedLabels(c,owner,1,21,List.of(held),reason->fail(reason)).get(held));
            assertNull(store.saved(c,owner));
            assertEquals(item,store.change(c,row,held,()->held,false));
            assertEquals(item.instanceId(),store.saved(c,owner));
            return true;
        }).join();
        gear.equip(row,EquipmentSlot.WEAPON,item);
        var hit = bridge.resolve(actor,null);
        assertEquals(WeaponPowerBridge.WeaponState.EQUIPPED_VALID,hit.state());
        assertEquals(s.power(),hit.weaponPower(),1e-9);
        var actual = new EnumMap<StatType,Double>(StatType.class);
        for (var mod : provider.getStatModifiers(row)) assertNull(actual.put(mod.statType(),mod.value()));
        assertEquals(s.stats(),actual);
        f.db.forGeneration(owner,1,c -> {
            assertEquals(item,store.change(c,row,held,()->held,true));
            assertNull(store.saved(c,owner));
            return true;
        }).join();
        gear.unequip(owner,EquipmentSlot.WEAPON);
        assertTrue(provider.getStatModifiers(row).isEmpty());
        assertEquals(WeaponPowerBridge.WeaponState.UNEQUIPPED,bridge.resolve(actor,null).state());
    }
}

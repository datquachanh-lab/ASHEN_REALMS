package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.crafting.*;
import com.ashenrealms.rpg.items.*;
import java.nio.file.Path;
import java.sql.SQLException;
import java.util.*;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.*;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

/** Live armor proof on synthetic SQLite. No Paper or inventory writes. */
class ArmorDeathOrderTest {
    static java.util.stream.Stream<Arguments> orders() {
        return Arrays.stream(EquipmentSlot.values()).filter(EquipmentSlot::isWearable)
                .flatMap(slot->java.util.stream.Stream.of(Arguments.of(slot,true),Arguments.of(slot,false)));
    }
    @ParameterizedTest
    @MethodSource("orders")
    void bindDeathToExactWriter(EquipmentSlot slot,boolean commitFirst,@TempDir Path dir) throws Exception {
        var f=new GenerationIdentityTest();
        f.dir=dir;
        f.open();
        try {
            var data=f.fresh(f.u);
            data.setPlayerClass(PlayerClass.VANGUARD);
            assertTrue(f.db.forCharacter(f.u,c->f.players.insert(c,data)).join());
            long session=f.manager.sessions().beginSession(f.u).sessionEpoch();
            var registry=ItemConfigLoader.loadFromPaths(Path.of("src/main/resources/config/items.yml"),
                    Path.of("src/main/resources/config/runes.yml"));
            var config=CraftingConfigLoader.loadEnhancement(Path.of("src/main/resources/config/enhancement.yml"));
            var rule=config.findUpgradeRule(Tier.T1).orElseThrow();
            var stone=registry.findStone(rule.stoneTier()).orElseThrow().id();
            var gear=new EquipmentManager(registry);
            gear.bindGeneration(f.db::generation);
            var slots=new EquipmentRepository();
            var weapons=new WeaponTransactions(gear,slots,f.items,f.ledger,f.players,f.db);
            var deaths=new DeathDurability(f.db,weapons,f.items,f.ledger);
            String name=(slot.isAccessory() ? "acc_ashen_" : "armor_ashen_")+slot.name().toLowerCase(Locale.ROOT);
            var item=ItemInstance.createNew(UUID.randomUUID(),f.u,registry.requireTemplate(name),Rarity.COMMON).issuedFor(1);
            UUID id=item.instanceId();
            var live=new WeaponCustody(f.u,1,session,DeathDurability.Armor.index(slot),id,name,0);
            f.db.forGeneration(f.u,1,c->{
                f.items.insert(c,item);
                var issued=UUID.randomUUID();
                var recipe="recipe_"+name;
                assertTrue(f.ledger.recordPendingDelivery(c,issued,f.u,"CRAFT_T1",DualMaterialCraftingEngine.craftPayload(recipe,item),recipe));
                assertTrue(f.ledger.attempt(c,f.ledger.findByTxId(c,issued).orElseThrow(),null,"delivery",false));
                assertTrue(f.ledger.attempt(c,f.ledger.findByTxId(c,issued).orElseThrow(),"delivery",null,true));
                slots.equip(c,f.u,slot,id);
                assertFalse(deaths.armorPlan(c,slot,live).advance());
                f.wallet.credit(c,f.u,stone,rule.stoneCost());
                f.players.creditGold(c,f.u,rule.goldCost(),1234).orElseThrow();
                return null;
            }).join();
            UUID tx=UUID.randomUUID();
            var other=new WeaponCustody(f.u,1,session,7,UUID.randomUUID(),"wpn_vanguard_greatsword",0);
            assertFalse(new WeaponCustody.Change(tx,"TIER_UPGRADE",id+"/0",other).validRequest());
            var change=new WeaponCustody.Change(tx,"TIER_UPGRADE",id+"/0",live);
            assertTrue(change.validRequest());
            var tickets=f.db.forGeneration(f.u,1,c->{
                assertThrows(SQLException.class,()->deaths.captureArmor(c,slot,change,live,session,2));
                assertThrows(SQLException.class,()->deaths.captureArmor(c,slot,change,live,session+1,1));
                var wrongSlot=slot==EquipmentSlot.BOOTS?EquipmentSlot.HELMET:EquipmentSlot.BOOTS;
                assertThrows(SQLException.class,()->deaths.captureArmor(c,wrongSlot,change,live,session,1));
                return List.of(deaths.captureArmor(c,slot,change,live,session,1),
                        deaths.captureArmor(c,slot,new WeaponCustody.Change(tx,"EQUIP_REPAIR",id+"/0",live),live,session,1),
                        deaths.captureArmor(c,slot,new WeaponCustody.Change(UUID.randomUUID(),"TIER_UPGRADE",id+"/0",live),live,session,1));
            }).join();
            var piece=new DeathDurability.Armor(slot,live,item.durability().current());
            var snapshot=new DeathDurability.Snapshot(f.u,1,session,UUID.randomUUID(),UUID.randomUUID(),
                    "ENTITY_ATTACK",true,false,DeathDurability.State.NO_WEAPON,null,-1).withArmor(List.of(piece));
            var engine=new TierUpgradeEngine(f.coordinator(),registry,config,()->0.0);
            if(commitFirst) {
                var result=engine.upgrade(tx,f.u,id,0).join();
                assertEquals(TransactionCoordinator.TxStatus.COMMITTED_DELIVERED,result.status());
                f.db.forGeneration(f.u,1,c->{
                    assertThrows(SQLException.class,()->deaths.apply(c,snapshot,null,false,tickets.get(1)));
                    assertThrows(SQLException.class,()->deaths.apply(c,snapshot,null,false,tickets.get(2)));
                    assertEquals(result.updatedItem(),f.items.findById(c,id).orElseThrow());
                    return null;
                }).join();
            }
            var first=f.db.forGeneration(f.u,1,c->deaths.apply(c,snapshot,null,false,tickets.getFirst())).join();
            assertEquals(snapshot,first.snapshot());
            if(!commitFirst) assertFalse(engine.upgrade(tx,f.u,id,0).join().isCommitted());
            var reopened=new DeathDurability(f.db,weapons,f.items,f.ledger);
            f.db.forGeneration(f.u,1,c->{
                assertEquals(first,reopened.apply(c,snapshot));
                var target=f.items.findById(c,id).orElseThrow();
                assertEquals(commitFirst?2:1,target.revision());
                assertEquals(commitFirst?Tier.T2:Tier.T1,target.tier());
                assertEquals(piece.durability()-10,target.durability().current());
                var pickup=new WeaponCustody(f.u,1,session+1,9,id,name,0);
                var plan=reopened.armorPlan(c,slot,pickup);
                assertEquals(snapshot.token(),plan.claim());
                assertEquals(target,plan.target());
                assertEquals(target.revision(),plan.after().revision());
                assertFalse(reopened.armorPlan(c,slot,plan.after()).advance());
                if(commitFirst) {
                    var intermediate=new WeaponCustody(f.u,1,session+1,9,id,name,1);
                    assertEquals(target,reopened.armorPlan(c,slot,intermediate).target());
                }
                return null;
            }).join();
        } finally { f.close(); }
    }
}

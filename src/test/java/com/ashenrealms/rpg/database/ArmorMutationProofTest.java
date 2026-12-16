package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.crafting.*;
import com.ashenrealms.rpg.items.*;
import java.nio.file.Path;
import java.sql.SQLException;
import java.util.*;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.EnumSource;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

/** Live armor proof on synthetic SQLite. No Paper or inventory writes. */
class ArmorMutationProofTest {
    @ParameterizedTest
    @EnumSource(value=EquipmentSlot.class,names={"HELMET","CHESTPLATE","LEGGINGS","BOOTS"})
    void bindReceiptToWornSlotAndRecheck(EquipmentSlot slot,@TempDir Path dir) throws Exception {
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
            String name="armor_ashen_"+slot.name().toLowerCase(Locale.ROOT);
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
            var result=new TierUpgradeEngine(f.coordinator(),registry,config,()->0.0).upgrade(tx,f.u,id,0).join();
            assertEquals(TransactionCoordinator.TxStatus.COMMITTED_DELIVERED,result.status(),result.message());
            var target=result.updatedItem();
            assertEquals(Tier.T2,target.tier());
            assertEquals(1,target.revision());
            f.db.forGeneration(f.u,1,c->{
                var row=f.ledger.findByTxId(c,tx).orElseThrow();
                var after=new WeaponCustody(f.u,1,session,live.slot(),id,name,1);
                var ticket=tickets.getFirst();
                var verified=deaths.verifyArmorMutation(c,ticket,result,live,session,1);
                assertEquals(after,verified.after());
                assertEquals(target,verified.target());
                deaths.recheckArmorMutation(c,ticket,result,verified,after,session,1);
                for(var otherTicket:tickets.subList(1,3))
                    assertThrows(SQLException.class,()->deaths.verifyArmorMutation(c,otherTicket,result,live,session,1));
                for(int n:new int[]{0,2}) {
                    assertThrows(SQLException.class,()->deaths.verifyArmorMutation(c,ticket,result,live,session,n));
                    assertThrows(SQLException.class,()->deaths.recheckArmorMutation(c,ticket,result,verified,after,session,n));
                }
                for(var wrong:List.of(after,other,new WeaponCustody(f.u,2,session,live.slot(),id,name,0),
                        new WeaponCustody(UUID.randomUUID(),1,session,live.slot(),id,name,0),
                        new WeaponCustody(f.u,1,session,live.slot(),UUID.randomUUID(),name,0)))
                    assertThrows(SQLException.class,()->deaths.verifyArmorMutation(c,ticket,result,wrong,session,1));
                assertThrows(SQLException.class,()->deaths.verifyArmorMutation(c,ticket,result,live,session+1,1));
                assertThrows(SQLException.class,()->deaths.recheckArmorMutation(c,ticket,result,verified,live,session,1));
                assertThrows(SQLException.class,()->deaths.recheckArmorMutation(c,ticket,result,verified,after,session+1,1));
                var corrupted=new TransactionCoordinator.TxOutcome(tx,result.status(),"{}",null,target,"");
                assertThrows(SQLException.class,()->deaths.verifyArmorMutation(c,ticket,corrupted,live,session,1));
                var replay=new TransactionCoordinator.TxOutcome(tx,TransactionCoordinator.TxStatus.IDEMPOTENT_REPLAY,result.payloadJson(),null,target,"");
                assertThrows(SQLException.class,()->deaths.verifyArmorMutation(c,ticket,replay,live,session,1));
                assertTrue(after.matchesEquipment(target,session,1));
                assertFalse(after.matches(target,session,1));
                assertFalse(change.permits(row,live,target,session,1));
                var reason=assertThrows(SQLException.class,()->deaths.armorPlan(c,slot,live));
                assertEquals("Unproven armor revision",reason.getMessage());
                assertFalse(deaths.armorPlan(c,slot,after).advance());
                assertEquals(target,f.items.findById(c,id).orElseThrow());
                return null;
            }).join();
        } finally { f.close(); }
    }
}

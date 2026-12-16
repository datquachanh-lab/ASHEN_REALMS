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
class ArmorResumeTest {
    @ParameterizedTest
    @EnumSource(value=EquipmentSlot.class,names={"HELMET","CHESTPLATE","LEGGINGS","BOOTS","RING","AMULET"})
    void restartAfterCommitBeforeArmorCas(EquipmentSlot slot,@TempDir Path dir) throws Exception {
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
                if (slot.isAccessory()) {
                    assertEquals(slot==EquipmentSlot.RING ? 34 : 35, live.slot());
                    var moved = new WeaponCustody(f.u,1,session,9,id,name,0);
                    assertThrows(SQLException.class,()->weapons.registerWorn(c,data,slot,moved,()->moved));
                    assertThrows(SQLException.class,()->weapons.registerWorn(c,data,slot,live,()->moved));
                    assertTrue(slots.findEquippedSlot(c,f.u,slot).isEmpty());
                }
                return null;
            }).join();
            f.db.forGeneration(f.u,1,c->{
                assertEquals(item,weapons.registerWorn(c,data,slot,live,()->live));
                assertEquals(id,slots.findEquippedSlot(c,f.u,slot).orElseThrow());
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
            f.db.forGeneration(f.u,1,c->deaths.captureArmor(c,slot,change,live,session,1)).join();
            var result=new TierUpgradeEngine(f.coordinator(),registry,config,()->0.0).upgrade(tx,f.u,id,0).join();
            assertEquals(TransactionCoordinator.TxStatus.COMMITTED_DELIVERED,result.status());
            var target=result.updatedItem();
            assertEquals(Tier.T2,target.tier());
            assertEquals(1,target.revision());
            int count=f.scalar("SELECT count(*) FROM item_tx_ledger");
            var repo=new ResourceRepository();
            f.db.forGeneration(f.u,1,c->{
                repo.upsert(c,new com.ashenrealms.rpg.resources.StoredResources(f.u,82,20,20,20,54321,1));
                return null;
            }).join();
            f.restart();
            var profile=f.row();
            var reloaded=new EquipmentManager(registry);
            reloaded.bindGeneration(f.db::generation);
            var store=new WeaponTransactions(reloaded,slots,f.items,f.ledger,f.players,f.db);
            var resumed=new DeathDurability(f.db,store,f.items,f.ledger);
            long epoch=session+1;
            var resources=new com.ashenrealms.rpg.resources.ResourceManager(
                    com.ashenrealms.rpg.resources.ResourceMaxChangePolicy.CLAMP_CURRENT,f.db,repo,f.logger);
            var gate=resources.beginCustody(f.u,1,epoch);
            var raw=f.db.forGeneration(f.u,1,c->resources.readCustody(c,gate)).join();
            assertEquals(82,raw.stored().currentHp());
            assertFalse(resources.hasActiveEntry(f.u));
            var stale=new WeaponCustody(f.u,1,epoch,live.slot(),id,name,0);
            var after=new WeaponCustody(f.u,1,epoch,live.slot(),id,name,1);
            f.db.forGeneration(f.u,1,c->{
                assertThrows(SQLException.class,()->resumed.armorPlan(c,slot,stale));
                assertThrows(SQLException.class,()->resumed.wornJoinPlan(c,slot,stale,session,1));
                assertThrows(SQLException.class,()->resumed.wornJoinPlan(c,slot,stale,epoch,2));
                assertThrows(SQLException.class,()->resumed.wornJoinPlan(c,slot,stale,epoch,0));
                var stored=new WeaponCustody(f.u,1,epoch,9,id,name,0);
                assertThrows(SQLException.class,()->resumed.wornJoinPlan(c,slot,stored,epoch,1));
                var wrongSlot=slot==EquipmentSlot.HELMET ? EquipmentSlot.BOOTS : EquipmentSlot.HELMET;
                assertThrows(SQLException.class,()->resumed.wornJoinPlan(c,wrongSlot,stale,epoch,1));
                var wrongLife=new WeaponCustody(f.u,2,epoch,live.slot(),id,name,0);
                assertThrows(SQLException.class,()->resumed.wornJoinPlan(c,slot,wrongLife,epoch,1));
                var plan=resumed.wornJoinPlan(c,slot,stale,epoch,1);
                assertEquals(stale,plan.before());
                assertEquals(after,plan.after());
                assertEquals(target,plan.target());
                assertNull(plan.claim());
                assertEquals(tx,plan.upgrade().tx());
                assertEquals(f.ledger.findByTxId(c,tx).orElseThrow().payloadHash(),plan.upgrade().hash());
                assertThrows(SQLException.class,()->resumed.recheckWornJoin(c,slot,stale,epoch,1,plan));
                assertThrows(SQLException.class,()->resumed.recheckWornJoin(c,slot,after,epoch,2,plan));
                assertThrows(SQLException.class,()->resumed.recheckWornJoin(c,slot,after,session,1,plan));
                resumed.recheckWornJoin(c,slot,after,epoch,1,plan);
                assertFalse(resumed.wornJoinPlan(c,slot,after,epoch,1).advance());
                assertEquals(target,f.items.findById(c,id).orElseThrow());
                // matches checks storage and identity, not template category. Accessories use storage 34/35.
                if (slot.isAccessory()) {
                    assertTrue(after.matches(target,epoch,1));
                    assertThrows(IllegalArgumentException.class,()->reloaded.validateEquip(profile,EquipmentSlot.WEAPON,target));
                    assertNull(store.saved(c,f.u));
                } else {
                    assertFalse(after.matches(target,epoch,1));
                }
                // Corrupt only the synthetic ledger inside a rolled-back test transaction.
                c.setAutoCommit(false);
                try(var q=c.prepareStatement("UPDATE item_tx_ledger SET payload_hash='invalid' WHERE tx_id=?")){
                    q.setString(1,tx.toString());
                    assertEquals(1,q.executeUpdate());
                    assertThrows(SQLException.class,()->resumed.recheckWornJoin(c,slot,after,epoch,1,plan));
                    assertThrows(SQLException.class,()->resumed.wornJoinPlan(c,slot,stale,epoch,1));
                } finally {c.rollback();c.setAutoCommit(true);}
                resumed.recheckWornJoin(c,slot,after,epoch,1,plan);
                return null;
            }).join();
            assertTrue(resources.isCustodyPending(f.u));
            assertFalse(resources.hasActiveEntry(f.u));
            reloaded.equip(profile,slot,target);
            assertTrue(reloaded.getLoadout(f.u).weapon().isEmpty());
            var stats=new com.ashenrealms.rpg.stats.StatManager(null,null,null);
            stats.registerProvider(new EquipmentStatProvider(reloaded));
            var snapshot=reloaded.previewWithLoadout(profile,reloaded.getLoadout(f.u),stats);
            assertFalse(resources.completeCustody(raw,session,snapshot));
            assertFalse(resources.hasActiveEntry(f.u));
            assertTrue(resources.completeCustody(raw,epoch,snapshot));
            assertFalse(resources.completeCustody(raw,epoch,snapshot));
            assertEquals(82,resources.getCurrent(f.u,com.ashenrealms.rpg.resources.ResourceType.HP));
            assertEquals(count,f.scalar("SELECT count(*) FROM item_tx_ledger"));
        } finally {f.close();}
    }
}

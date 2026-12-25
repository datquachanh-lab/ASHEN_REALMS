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
class WornRegistrationTest {
    @ParameterizedTest
    @EnumSource(value=EquipmentSlot.class,names={"HELMET","CHESTPLATE","LEGGINGS","BOOTS"})
    void explicitRegistrationChecksPhysicalSlotReceiptAndCommitBoundary(EquipmentSlot slot,@TempDir Path dir) throws Exception {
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
                var row=f.players.findByUuid(c,f.u).orElseThrow();
                assertThrows(SQLException.class,()->weapons.registerWorn(c,row,slot,live,()->live));
                var issued=UUID.randomUUID();
                var recipe="recipe_"+name;
                assertTrue(f.ledger.recordPendingDelivery(c,issued,f.u,"CRAFT_T1",DualMaterialCraftingEngine.craftPayload(recipe,item),recipe));
                assertTrue(f.ledger.attempt(c,f.ledger.findByTxId(c,issued).orElseThrow(),null,"delivery",false));
                assertTrue(f.ledger.attempt(c,f.ledger.findByTxId(c,issued).orElseThrow(),"delivery",null,true));
                var bag=new WeaponCustody(f.u,1,session,7,id,name,0);
                var stale=new WeaponCustody(f.u,2,session,live.slot(),id,name,0);
                var revision=new WeaponCustody(f.u,1,session,live.slot(),id,name,1);
                var foreign=new WeaponCustody(UUID.randomUUID(),1,session,live.slot(),id,name,0);
                for (var invalid:List.of(bag,stale,revision,foreign))
                    assertThrows(SQLException.class,()->weapons.registerWorn(c,row,slot,invalid,()->invalid));
                assertThrows(SQLException.class,()->weapons.registerWorn(c,row,EquipmentSlot.WEAPON,live,()->live));
                var checks=new java.util.concurrent.atomic.AtomicInteger();
                assertThrows(SQLException.class,()->weapons.registerWorn(c,row,slot,live,
                        () -> checks.incrementAndGet()==3 ? null : live));
                assertEquals(3,checks.get());
                assertTrue(c.getAutoCommit());
                assertTrue(slots.findEquippedSlot(c,f.u,slot).isEmpty());
                for(int i=0;i<2;i++) {
                    assertEquals(item,weapons.registerWorn(c,row,slot,live,()->live));
                    assertEquals(id,slots.findEquippedSlot(c,f.u,slot).orElseThrow());
                    assertFalse(deaths.armorPlan(c,slot,live).advance());
                    assertTrue(weapons.saved(c,f.u)==null);
                    gear.equip(row,slot,item);
                    assertEquals(Map.of(slot,item),gear.getLoadout(f.u).slots());
                }
                assertEquals(item,f.items.findById(c,id).orElseThrow());
                assertEquals(1,f.ledger.findDeliveredByOwner(c,f.u).size());
                return null;
            }).join();
        } finally { f.close(); }
    }
}

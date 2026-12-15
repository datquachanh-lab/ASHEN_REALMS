package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.database.DeathDurability;
import com.ashenrealms.rpg.gui.EquipmentLabel;
import com.ashenrealms.rpg.items.*;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.EnumSource;
import org.junit.jupiter.api.*;
import java.nio.file.Path;
import java.sql.SQLException;
import java.util.*;
import static org.junit.jupiter.api.Assertions.*;

class ArmorPaperBoundaryTest {
    final WeaponMetadataTest mock=new WeaponMetadataTest();
    ItemRegistry registry;
    @BeforeEach void setup() throws Exception {
        mock.setup();
        registry=ItemConfigLoader.loadFromPaths(Path.of("src/main/resources/config/items.yml"),
                Path.of("src/main/resources/config/runes.yml"));
    }
    WeaponCustody proof(EquipmentSlot slot,int revision) {
        return new WeaponCustody(mock.owner,1,2,DeathDurability.Armor.index(slot),mock.id,
                "armor_ashen_"+slot.name().toLowerCase(Locale.ROOT),revision);
    }
    DeathDurability.Plan plan(EquipmentSlot slot,int end,UUID claim) {
        var before=proof(slot,0);
        mock.tags.put("item_template_id",before.template());
        var template=registry.requireTemplate(before.template());
        var target=ItemInstance.createNew(mock.id,mock.owner,template,Rarity.COMMON)
                .issuedFor(1).withTier(Tier.T2).withRevision(end);
        if(end==2) target=target.withDurability(target.durability().withDamage(10));
        return new DeathDurability.Plan(before,proof(slot,end),target,claim);
    }
    @ParameterizedTest
    @EnumSource(value=EquipmentSlot.class,names={"HELMET","CHESTPLATE","LEGGINGS","BOOTS"})
    void normalAndDeathCasWithKnownText(EquipmentSlot slot) throws Exception {
        for(int end:List.of(1,2)) {
            mock.tags.put("item_revision",0);
            var plan=plan(slot,end,end==2 ? UUID.randomUUID() : null);
            var writes=new ArrayList<Integer>();
            PaperWeapons.applyArmorSteps(plan,()->proof(slot,(int)mock.tags.get("item_revision")),live->{
                PaperAssetResolver.compareAndSet(mock.pdc,live,live.revision()+1);
                writes.add(live.revision()+1);
            });
            assertEquals(end==2 ? List.of(1,2):List.of(1),writes);
            assertEquals(end,mock.tags.get("item_revision"));
            assertEquals("unchanged",mock.tags.get("other"));
            assertThrows(SQLException.class,()->PaperWeapons.applyArmorSteps(plan,plan::after,w->fail()));
            var template=registry.requireTemplate(plan.before().template());
            var label=EquipmentLabel.of(template,Tier.T1,Rarity.COMMON);
            assertTrue(label.update(template,plan.target(),plan.after(),2).isEmpty());
            assertTrue(label.updateArmor(template,plan.target(),plan.before(),2).isEmpty());
            assertTrue(label.updateArmor(template,plan.target(),plan.after(),3).isEmpty());
            assertEquals(EquipmentLabel.of(template,Tier.T2,Rarity.COMMON),
                    label.updateArmor(template,plan.target(),plan.after(),2).orElseThrow());
        }
    }
    @Test void rejectsGapsAndUnboundSecondStep() {
        for(var bad:List.of(plan(EquipmentSlot.BOOTS,2,null),plan(EquipmentSlot.BOOTS,3,UUID.randomUUID())))
            assertThrows(SQLException.class,()->PaperWeapons.applyArmorSteps(bad,bad::before,w->fail()));
    }
    @Test void stopsWhenStackMovesBetweenSteps() {
        var plan=plan(EquipmentSlot.HELMET,2,UUID.randomUUID());
        assertThrows(SQLException.class,()->PaperWeapons.applyArmorSteps(plan,
                ()->mock.tags.get("item_revision").equals(0)?plan.before():null,
                w->PaperAssetResolver.compareAndSet(mock.pdc,w,w.revision()+1)));
        assertEquals(1,mock.tags.get("item_revision"));
    }
}

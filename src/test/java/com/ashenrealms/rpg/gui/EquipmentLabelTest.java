package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.items.*;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.format.NamedTextColor;
import net.kyori.adventure.text.format.TextColor;
import net.kyori.adventure.text.format.TextDecoration;
import java.nio.file.Path;
import java.util.*;
import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

class EquipmentLabelTest {
    private final UUID owner = UUID.randomUUID(), id = UUID.randomUUID();
    private final WeaponCustody live = new WeaponCustody(owner,1,2,7,id,"wpn_vanguard_greatsword",1);
    private ItemTemplate template;
    private ItemInstance upgraded;
    private EquipmentLabel old;

    @BeforeEach void load() throws Exception {
        template = ItemConfigLoader.loadFromPaths(Path.of("src/main/resources/config/items.yml"),
                Path.of("src/main/resources/config/runes.yml")).requireTemplate(live.template());
        upgraded = ItemInstance.createNew(id,owner,template,Rarity.COMMON).issuedFor(1)
                .withNextRevision().withTier(Tier.T2);
        old = EquipmentLabel.of(template,Tier.T1,Rarity.COMMON);
    }

    @Test void correctsBothLegacyComponentsOnce() {
        var label = old.update(template,upgraded,live,2).orElseThrow();
        assertEquals(Component.text("Ashen Greatsword [T2]",TextColor.color(0xD4AF37),TextDecoration.BOLD)
                .decoration(TextDecoration.ITALIC,false),label.name());
        assertEquals(Component.text("Tier: T2 | Rarity: COMMON", NamedTextColor.GRAY)
                .decoration(TextDecoration.ITALIC,false),label.lore().getFirst());
        assertEquals(old.lore().get(1),label.lore().get(1));
        assertTrue(label.update(template,upgraded,live,2).isEmpty());
    }

    @Test void failedRollAndDurabilityRevisionNeverImplyHigherTier() {
        var miss = upgraded.withTier(Tier.T1);
        assertTrue(old.update(template,miss,live,2).isEmpty());
        assertTrue(old.update(template,miss.withDurability(miss.durability().withDamage(10)),live,2).isEmpty());
    }

    @Test void keepsRenamedWeaponAndAdditionalLore() {
        var rename = Component.text("My sword [T1]");
        var extra = Component.text("Keepsake");
        var source = new EquipmentLabel(rename,List.of(old.lore().getFirst(),old.lore().get(1),extra));
        var updated = source.update(template,upgraded,live,2).orElseThrow();
        assertEquals(rename,updated.name());
        assertEquals(EquipmentLabel.of(template,Tier.T2,Rarity.COMMON).lore().getFirst(),updated.lore().getFirst());
        assertEquals(source.lore().subList(1,3),updated.lore().subList(1,3));
    }

    @Test void leavesCustomOrAbsentLoreUntouched() {
        var lore = List.<Component>of(Component.text("Tier: T1 | Rarity: COMMON",NamedTextColor.RED));
        var updated = new EquipmentLabel(old.name(),lore).update(template,upgraded,live,2).orElseThrow();
        assertEquals(lore,updated.lore());
        assertEquals(EquipmentLabel.of(template,Tier.T2,Rarity.COMMON).name(),updated.name());
        assertTrue(new EquipmentLabel(null,List.of()).update(template,upgraded,live,2).isEmpty());
    }

    @Test void rejectsWrongIdentityOrRevision() {
        assertTrue(old.update(template,upgraded,live,3).isEmpty());
        assertTrue(old.update(template,upgraded.withOwner(UUID.randomUUID()),live,2).isEmpty());
        assertTrue(old.update(template,upgraded.withNextRevision(),live,2).isEmpty());
        assertTrue(old.update(template,upgraded,new WeaponCustody(owner,2,2,7,id,live.template(),1),2).isEmpty());
        assertTrue(old.update(template,upgraded,new WeaponCustody(owner,1,2,7,UUID.randomUUID(),live.template(),1),2).isEmpty());
    }

    @Test void followsActualTierBeyondT2() {
        var rare = ItemInstance.createNew(id,owner,template,Rarity.RARE).issuedFor(1)
                .withTier(Tier.T3).withRevision(4);
        var proof = new WeaponCustody(owner,1,2,8,id,live.template(),4);
        var previous = EquipmentLabel.of(template,Tier.T2,Rarity.RARE);
        assertEquals(EquipmentLabel.of(template,Tier.T3,Rarity.RARE),
                previous.update(template,rare,proof,2).orElseThrow());
    }
}

package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.items.*;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.EnumSource;
import static org.junit.jupiter.api.Assertions.*;
import java.util.*;
import java.nio.file.Path;

class ArmorJoinGateTest {
    @ParameterizedTest @EnumSource(value=EquipmentSlot.class,names={"HELMET","CHESTPLATE","LEGGINGS","BOOTS","RING","AMULET"})
    void admissionWithAndWithoutWeapon(EquipmentSlot slot) throws Exception {
        var registry=ItemConfigLoader.loadFromPaths(Path.of("src/main/resources/config/items.yml"),
                Path.of("src/main/resources/config/runes.yml"));
        var owner=UUID.randomUUID();
        var piece=ItemInstance.createNew(UUID.randomUUID(),owner,
                registry.requireTemplate((slot.isAccessory() ? "acc_ashen_" : "armor_ashen_")+slot.name().toLowerCase(Locale.ROOT)),Rarity.COMMON).issuedFor(1);
        var sword=ItemInstance.createNew(UUID.randomUUID(),owner,
                registry.requireTemplate("wpn_vanguard_greatsword"),Rarity.COMMON).issuedFor(1);
        var empty=EquipmentLoadout.empty(owner);
        assertFalse(PaperWeapons.needsCustody(empty));
        var armor=empty.withEquipped(slot,piece);
        assertTrue(PaperWeapons.needsCustody(armor));
        var both=armor.withEquipped(EquipmentSlot.WEAPON,sword);
        assertTrue(PaperWeapons.needsCustody(both));
        assertTrue(PaperWeapons.needsCustody(both.withUnequipped(slot)));
    }
}

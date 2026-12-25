package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.items.Tier;
import com.ashenrealms.rpg.race.Race;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class SentinelArtTest {
    @Test void distinctKeysAcrossEquipmentAndIdentity() {
        var keys=new HashSet<String>();
        for (String slot : List.of("helmet","chestplate","leggings","boots","ring","amulet")) {
            String template=(slot.equals("ring")||slot.equals("amulet")?"acc_":"armor_")+"ashen_"+slot;
            for (Race race : Race.values()) for (PlayerClass role : PlayerClass.values()) for (Tier tier : Tier.values()) {
                var key=WeaponArt.key(race,role,template,tier);
                assertEquals(("ashen:sentinel/"+race.name()+"_"+role.name()+"_"+slot+"_"+tier.name())
                        .toLowerCase(Locale.ROOT),key);
                assertTrue(keys.add(key));
            }
        }
        assertEquals(1176,keys.size());
    }

    @Test void noGuessOrForeignOverride() {
        var race=Race.HUMAN;
        var role=PlayerClass.RANGER;
        var template="acc_ashen_ring";
        assertNull(WeaponArt.key(race,null,template,Tier.T1));
        assertNull(WeaponArt.key(null,role,template,Tier.T1));
        assertNull(WeaponArt.key(race,role,"acc_ashen_unknown",Tier.T1));
        assertNull(WeaponArt.key(race,role,template,null));
        var first=WeaponArt.key(race,role,template,Tier.T1);
        var next=WeaponArt.key(race,role,template,Tier.T2);
        assertTrue(WeaponArt.replace(List.of(),first));
        assertTrue(WeaponArt.replace(List.of(first),next));
        assertFalse(WeaponArt.replace(List.of(next),next));
        assertFalse(WeaponArt.replace(List.of("other:skin"),first));
        var weapon=WeaponArt.key(race,null,"wpn_ranger_longbow",Tier.T1);
        assertEquals("ashen:atelier/human_ranger_longbow_t1",weapon);
        assertFalse(WeaponArt.replace(List.of(weapon),first));
        assertFalse(WeaponArt.replace(List.of(first),weapon));
    }

    @Test void oldPackRemainsSelectable() {
        var old=RoyalUi.atelier("weapons",null);
        assertSame(old,RoyalUi.sentinel(null,old));
        assertSame(old,RoyalUi.sentinel(" ",old));
        var pack=RoyalUi.sentinel("all",old);
        assertEquals(old.id(),pack.id());
        assertEquals("all",pack.url());
        assertNotEquals(old.sha1(),pack.sha1());
    }
}

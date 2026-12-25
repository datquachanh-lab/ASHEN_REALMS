package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.items.Tier;
import com.ashenrealms.rpg.race.Race;
import java.util.HashSet;
import java.util.List;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class WeaponArtTest {
    @Test void allVariantsAreDistinct() {
        var keys = new HashSet<String>();
        for (var type : ("vanguard_greatsword vanguard_longsword vanguard_warhammer arcanist_staff "
                + "arcanist_grimoire arcanist_wand ranger_longbow ranger_crossbow ranger_twin_daggers "
                + "warden_tower_mace warden_halberd warden_runic_blade").split(" "))
            for (Race race : Race.values()) for (Tier tier : Tier.values()) {
                var key = WeaponArt.key(race,"wpn_" + type,tier);
                assertNotNull(key);
                assertTrue(keys.add(key));
            }
        assertEquals(588, keys.size());
        assertEquals("ashen:atelier/high_elf_warden_runic_blade_t7",
                WeaponArt.key(Race.HIGH_ELF,"wpn_warden_runic_blade",Tier.T7));
    }

    @Test void committedTierOnlyAndNoForeignOverwrite() {
        var two = WeaponArt.key(Race.HUMAN,"wpn_vanguard_greatsword",Tier.T2);
        var three = WeaponArt.key(Race.HUMAN,"wpn_vanguard_greatsword",Tier.T3);
        assertTrue(WeaponArt.replace(List.of(),two));
        assertTrue(WeaponArt.replace(List.of(two),three));
        assertFalse(WeaponArt.replace(List.of(two),two));
        assertFalse(WeaponArt.replace(List.of("foreign:id"),three));
        assertNull(WeaponArt.key(null,"wpn_vanguard_greatsword",Tier.T2));
        assertNull(WeaponArt.key(Race.HUMAN,"armor_ashen_helmet",Tier.T2));
    }

    @Test void optionalAndCompatibleWithCompact() {
        var old = RoyalUi.archive("compact",null,null,null,null);
        assertSame(old,RoyalUi.atelier(null, old));
        assertSame(old,RoyalUi.atelier(" ",old));
        var combined = RoyalUi.atelier("atelier", old);
        assertEquals(old.id(),combined.id());
        assertNotEquals(old.sha1(),combined.sha1());
    }
}
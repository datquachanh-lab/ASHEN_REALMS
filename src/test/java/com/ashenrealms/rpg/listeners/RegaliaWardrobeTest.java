package com.ashenrealms.rpg.listeners;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.items.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import java.util.*;

class RegaliaWardrobeTest {
    @Test void rejectStaleForeignAndRemovedArmor() {
        var owner=UUID.randomUUID();
        var instance=UUID.randomUUID();
        var snap=new com.ashenrealms.rpg.character.IdentitySnapshot(owner,2,9,1,Race.HUMAN,
                PlayerClass.VANGUARD,com.ashenrealms.rpg.character.CharacterGender.MALE);
        String template="armor_ashen_helmet";
        var item=new ItemInstance(instance,owner,template,Rarity.COMMON,Tier.T2,
                new DurabilityState(80,80),4,0,SocketState.EMPTY,2);
        var slot=EquipmentSlot.HELMET;
        var live=new WeaponCustody(owner,2,9,39,instance,template,4);
        assertEquals("sentinel/human_vanguard_t2",PaperWeapons.verifiedLayer(slot,snap,item,live));
        assertNull(PaperWeapons.verifiedLayer(slot,null,item,live));
        assertNull(PaperWeapons.verifiedLayer(slot,snap,null,live));
        assertNull(PaperWeapons.verifiedLayer(slot,snap,item,null));
        for(var wrong:List.of(
                new WeaponCustody(UUID.randomUUID(),2,9,39,instance,template,4),
                new WeaponCustody(owner,1,9,39,instance,template,4),
                new WeaponCustody(owner,2,8,39,instance,template,4),
                new WeaponCustody(owner,2,9,7,instance,template,4),
                new WeaponCustody(owner,2,9,39,UUID.randomUUID(),template,4),
                new WeaponCustody(owner,2,9,39,instance,template,3))) {
            assertNull(PaperWeapons.verifiedLayer(slot,snap,item,wrong));
        }
    }

    @Test void onlyTheFourSentinelArmorTemplatesHaveLayers() {
        var ids=new HashSet<String>();
        for(var race:Race.values()) for(var role:PlayerClass.values()) for(var tier:Tier.values()) {
            for(var slot:EquipmentSlot.values()) {
                var template="armor_ashen_"+slot.name().toLowerCase(Locale.ROOT);
                var layer=PaperWeapons.wardrobe(slot,template,race,role,tier);
                if (!slot.isArmor()) assertNull(layer);
                else {
                    assertEquals("sentinel/"+race.getId()+"_"+role.getId()+"_t"+tier.getValue(),layer);
                    ids.add(layer);
                }
                assertNull(PaperWeapons.wardrobe(slot,"iron_helmet",race,role,tier));
                assertNull(PaperWeapons.wardrobe(slot,template,race,null,tier));
            }
        }
        assertEquals(196,ids.size());
    }
}

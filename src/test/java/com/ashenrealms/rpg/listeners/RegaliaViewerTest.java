package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.items.EquipmentSlot;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.items.Tier;
import org.junit.jupiter.api.Test;
import java.util.*;
import static org.junit.jupiter.api.Assertions.*;

class RegaliaViewerTest {
    @Test void eachSlotHasOnePhysicalPosition() {
        var seen=EnumSet.noneOf(org.bukkit.inventory.EquipmentSlot.class);
        for (var slot:EquipmentSlot.values()) {
            var pos=RegaliaViews.position(slot);
            if (slot.isArmor()) assertTrue(seen.add(pos));
            else assertNull(pos);
        }
        assertEquals(4,seen.size());
        for (var pos:org.bukkit.inventory.EquipmentSlot.values())
            assertEquals(seen.contains(pos),RegaliaViews.armor(pos));
    }

    @Test void wearerAndObserverAreIndependentEvenAtMixedTiers() {
        boolean[] states={true,false};
        for (boolean owner:states) for (boolean viewer:states) {
            int tier=0;
            for (var slot:EquipmentSlot.values()) if (slot.isArmor()) {
                String layer=PaperWeapons.wardrobe(slot,"armor_ashen_"+slot.name().toLowerCase(Locale.ROOT),
                        Race.HUMAN,PlayerClass.VANGUARD,Tier.values()[tier++]);
                assertNotNull(layer);
                assertEquals(owner?layer:null,RegaliaViews.layer(true,owner,layer,null));
                assertEquals(viewer?layer:"iron",RegaliaViews.layer(true,viewer,layer,"iron"));
                assertEquals("iron",RegaliaViews.layer(false,viewer,layer,"iron"));
                assertNull(RegaliaViews.layer(true,owner,null,null));
            }
        }
    }
}
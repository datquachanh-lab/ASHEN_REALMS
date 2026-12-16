package com.ashenrealms.rpg.commands;

import com.ashenrealms.rpg.items.EquipmentSlot;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class ArmorCommandTest {
    @Test void acceptsOnlyWearableSlots() {
        for (var slot : EquipmentSlot.values())
            assertEquals(slot.isArmor() || slot.isAccessory() ? slot : null, AshenCommand.wearableSlot(slot.name()));
        assertEquals(EquipmentSlot.HELMET, AshenCommand.wearableSlot("helmet"));
        assertNull(AshenCommand.wearableSlot("unknown"));
    }
}

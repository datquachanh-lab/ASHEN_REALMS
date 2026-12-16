package com.ashenrealms.rpg.commands;

import com.ashenrealms.rpg.items.EquipmentSlot;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class ArmorCommandTest {
    @Test void acceptsOnlyArmorSlots() {
        for (var slot : EquipmentSlot.values())
            assertEquals(slot.isArmor() ? slot : null, AshenCommand.armorSlot(slot.name()));
        assertEquals(EquipmentSlot.HELMET, AshenCommand.armorSlot("helmet"));
        assertNull(AshenCommand.armorSlot("unknown"));
    }
}

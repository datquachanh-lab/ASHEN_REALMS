package com.ashenrealms.rpg.items;

/**
 * Accessory types supported by M3-Q07 Option B.
 */
public enum AccessoryType {

    RING(EquipmentSlot.RING),
    AMULET(EquipmentSlot.AMULET);

    private final EquipmentSlot slot;

    AccessoryType(EquipmentSlot slot) {
        this.slot = slot;
    }

    public EquipmentSlot getSlot() {
        return slot;
    }
}

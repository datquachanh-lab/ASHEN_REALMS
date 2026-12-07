package com.ashenrealms.rpg.items;

/**
 * Equipment slots supported by Milestone 3 (Weapon, 4 Armor, 2 Accessories).
 */
public enum EquipmentSlot {

    WEAPON,
    HELMET,
    CHESTPLATE,
    LEGGINGS,
    BOOTS,
    RING,
    AMULET;

    public boolean isWeapon() {
        return this == WEAPON;
    }

    public boolean isArmor() {
        return this == HELMET || this == CHESTPLATE || this == LEGGINGS || this == BOOTS;
    }

    public boolean isAccessory() {
        return this == RING || this == AMULET;
    }
}

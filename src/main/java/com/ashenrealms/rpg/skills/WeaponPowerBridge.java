package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.items.EquipmentCategory;
import com.ashenrealms.rpg.items.EquipmentLoadout;
import com.ashenrealms.rpg.items.EquipmentManager;
import com.ashenrealms.rpg.items.EquipmentSlot;
import com.ashenrealms.rpg.items.ItemInstance;
import com.ashenrealms.rpg.items.ItemRegistry;
import com.ashenrealms.rpg.items.ItemTemplate;

import java.util.Objects;
import java.util.Optional;

/**
 * Pure-Java bridge resolving slot-1 weapon power across the 6 canonical states:
 * {@code LEGACY}, {@code TUTORIAL}, {@code UNEQUIPPED}, {@code EQUIPPED_VALID},
 * {@code BROKEN}, and {@code INVALID} (M3-Q05 Option A).
 */
public final class WeaponPowerBridge {

    public enum WeaponState {
        LEGACY,
        TUTORIAL,
        UNEQUIPPED,
        EQUIPPED_VALID,
        BROKEN,
        INVALID
    }

    public record Resolution(
            WeaponState state,
            double weaponPower,
            boolean allowed,
            String denialReason
    ) {
        public Resolution {
            Objects.requireNonNull(state, "state must not be null");
            if (!Double.isFinite(weaponPower) || weaponPower < 0.0) {
                throw new IllegalArgumentException("weaponPower must be finite and >= 0, got: " + weaponPower);
            }
        }
    }

    private static final WeaponPowerBridge LEGACY_BRIDGE = new WeaponPowerBridge(null, null);

    private final EquipmentManager equipmentManager;
    private final ItemRegistry registry;

    public WeaponPowerBridge(EquipmentManager equipmentManager, ItemRegistry registry) {
        this.equipmentManager = equipmentManager;
        this.registry = registry;
    }

    public static WeaponPowerBridge legacy() {
        return LEGACY_BRIDGE;
    }

    public Resolution resolve(SkillPorts.Actor actor, SkillDefinition skill) {
        Objects.requireNonNull(actor, "actor must not be null");
        int level = Math.max(1, actor.level());
        double unequippedPower = BasicAttackRules.weaponPower(level);

        if (skill != null && "tutorial_blade".equals(skill.id())) {
            return new Resolution(WeaponState.TUTORIAL, unequippedPower, true, null);
        }

        if (equipmentManager == null || registry == null) {
            return new Resolution(WeaponState.LEGACY, unequippedPower, true, null);
        }

        EquipmentLoadout loadout = equipmentManager.forAttack(actor.life().id(), actor.life().session().sessionEpoch());
        Optional<ItemInstance> maybeWeapon = loadout.weapon();
        if (maybeWeapon.isEmpty()) {
            return new Resolution(WeaponState.UNEQUIPPED, unequippedPower, true, null);
        }

        ItemInstance weapon = maybeWeapon.get();
        if (!weapon.isOwnedBy(actor.life().id())) {
            return new Resolution(WeaponState.INVALID, 0.0, false, "Weapon ownership mismatch");
        }

        ItemTemplate template = registry.findTemplate(weapon.templateId()).orElse(null);
        if (template == null) {
            return new Resolution(WeaponState.INVALID, 0.0, false, "Unknown weapon template: " + weapon.templateId());
        }
        if (template.slot() != EquipmentSlot.WEAPON) {
            return new Resolution(WeaponState.INVALID, 0.0, false, "Equipped item is not a WEAPON: " + template.slot());
        }
        if (template.category() != EquipmentCategory.UNIVERSAL
                && !template.isAllowedForClass(actor.profession())) {
            return new Resolution(WeaponState.INVALID, 0.0, false,
                    "Class " + actor.profession() + " cannot wield " + template.templateId());
        }

        if (weapon.isBroken()) {
            // Strictly <= UNEQUIPPED so players never gain an advantage by breaking a weapon
            return new Resolution(WeaponState.BROKEN, 0.0, true, null);
        }

        double scaledPower = template.scaledWeaponPower(weapon.tier(), weapon.rarity());
        return new Resolution(WeaponState.EQUIPPED_VALID, scaledPower, true, null);
    }
}

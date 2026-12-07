package com.ashenrealms.r5harness;

import java.util.*;

/**
 * R5.4.3 Layered Visibility Composer (R543-AUDIT-05).
 * Composes bone visibility deterministically across:
 * 1. BASE_MODEL (head, ears, neck_base, hair_*)
 * 2. EQUIPMENT (head/chest/legs/feet armor bones)
 * 3. ENTITY_SCOPED_DEBUG_HIDEHEAD (entity-scoped head-group suppression preserving non-head armor)
 */
public final class VisibilityComposer {

    public enum Layer {
        BASE_MODEL,
        EQUIPMENT,
        ENTITY_SCOPED_DEBUG_HIDEHEAD
    }

    public static final List<String> HAIR_BONES = List.of(
            "hair_crown", "hair_fringe", "hair_side_r", "hair_side_l", "hair_back"
    );

    public static final List<String> EXACT_BONES = List.of(
            "head", "ear_r", "ear_l", "neck_base"
    );

    public static final class VisibilityPlan {
        private final Map<String, Boolean> exactBones;
        private final Map<String, Boolean> subtreeBones;

        public VisibilityPlan(Map<String, Boolean> exactBones, Map<String, Boolean> subtreeBones) {
            this.exactBones = Collections.unmodifiableMap(exactBones);
            this.subtreeBones = Collections.unmodifiableMap(subtreeBones);
        }

        public Map<String, Boolean> exactBones() {
            return exactBones;
        }

        public Map<String, Boolean> subtreeBones() {
            return subtreeBones;
        }
    }

    private VisibilityComposer() {}

    public static VisibilityPlan compose(EquipmentLoadout loadout, boolean entityScopedHideHead) {
        String headPiece = loadout.getEquipped(EquipmentLoadout.Slot.HEAD);
        boolean hasT1Helmet = "helmet_t1".equals(headPiece);
        boolean hasT7Helmet = "helmet_t7".equals(headPiece);
        boolean anyHelmet = hasT1Helmet || hasT7Helmet;

        boolean hasChest = "chest_t1".equals(loadout.getEquipped(EquipmentLoadout.Slot.CHEST));
        boolean hasLegs = "leggings_t1".equals(loadout.getEquipped(EquipmentLoadout.Slot.LEGS));
        boolean hasBoots = "boots_t1".equals(loadout.getEquipped(EquipmentLoadout.Slot.FEET));

        Map<String, Boolean> exact = new LinkedHashMap<>();
        exact.put("head", !entityScopedHideHead);
        exact.put("ear_r", !entityScopedHideHead);
        exact.put("ear_l", !entityScopedHideHead);
        exact.put("neck_base", true);

        Map<String, Boolean> subtree = new LinkedHashMap<>();
        subtree.put("armor_t1_helmet", !entityScopedHideHead && hasT1Helmet);
        subtree.put("armor_t7_helmet", !entityScopedHideHead && hasT7Helmet);

        boolean showHair = !entityScopedHideHead && !anyHelmet;
        for (String hBone : HAIR_BONES) {
            subtree.put(hBone, showHair);
        }

        subtree.put("armor_t1_chest", hasChest);
        subtree.put("armor_t1_arm_l", hasChest);
        subtree.put("armor_t1_arm_r", hasChest);
        subtree.put("armor_t1_leg_l", hasLegs);
        subtree.put("armor_t1_leg_r", hasLegs);
        subtree.put("armor_t1_boot_l", hasBoots);
        subtree.put("armor_t1_boot_r", hasBoots);

        VisibilityPlan plan = new VisibilityPlan(exact, subtree);
        assertInvariants(plan, loadout, entityScopedHideHead);
        return plan;
    }

    public static void assertInvariants(VisibilityPlan plan, EquipmentLoadout loadout, boolean entityScopedHideHead) {
        boolean t1 = Boolean.TRUE.equals(plan.subtreeBones().get("armor_t1_helmet"));
        boolean t7 = Boolean.TRUE.equals(plan.subtreeBones().get("armor_t7_helmet"));
        if (t1 && t7) {
            throw new IllegalStateException("Mutual exclusivity violated: both armor_t1_helmet and armor_t7_helmet visible");
        }
        if (entityScopedHideHead) {
            if (Boolean.TRUE.equals(plan.exactBones().get("head")) || t1 || t7) {
                throw new IllegalStateException("HideHead invariant violated: head or helmet still visible");
            }
            for (String h : HAIR_BONES) {
                if (Boolean.TRUE.equals(plan.subtreeBones().get(h))) {
                    throw new IllegalStateException("HideHead invariant violated: hair bone visible: " + h);
                }
            }
        }
        boolean hasChest = "chest_t1".equals(loadout.getEquipped(EquipmentLoadout.Slot.CHEST));
        if (hasChest != Boolean.TRUE.equals(plan.subtreeBones().get("armor_t1_chest"))) {
            throw new IllegalStateException("Chest equipment layer invariant violated");
        }
    }
}

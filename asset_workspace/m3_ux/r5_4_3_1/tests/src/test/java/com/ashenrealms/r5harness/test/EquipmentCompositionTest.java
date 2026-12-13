package com.ashenrealms.r5harness.test;

import com.ashenrealms.r5harness.EquipmentLoadout;
import com.ashenrealms.r5harness.VisibilityComposer;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import static org.junit.jupiter.api.Assertions.*;

final class EquipmentCompositionTest {
    @ParameterizedTest(name = "{0} then {1} yields {2}, entity hidehead {3}")
    @CsvSource({
        "helmet_t1, helmet_t7, helmet_t7, false",
        "helmet_t7, helmet_t1, helmet_t1, false",
        "helmet_t7, all, helmet_t1, false",
        "helmet_t7, all, helmet_t1, true",
        "helmet_t1, helmet_t1, helmet_t1, false",
        "helmet_t7, helmet_t7, helmet_t7, true"
    })
    void swapAndRecompose(String before, String after, String expected, boolean hideHead) {
        var loadout = new EquipmentLoadout();
        assertTrue(loadout.equip(before));
        assertTrue(loadout.equip(after));
        var plan = VisibilityComposer.compose(loadout, hideHead);
        assertEquals(expected, loadout.getEquipped(EquipmentLoadout.Slot.HEAD));
        assertEquals(!hideHead && expected.equals("helmet_t1"), plan.subtreeBones().get("armor_t1_helmet"));
        assertEquals(!hideHead && expected.equals("helmet_t7"), plan.subtreeBones().get("armor_t7_helmet"));
        VisibilityComposer.HAIR_BONES.forEach(name -> assertFalse(plan.subtreeBones().get(name)));
        assertEquals(!hideHead, plan.exactBones().get("head"));
        assertEquals(after.equals("all"), plan.subtreeBones().get("armor_t1_chest"));
    }

    @Test void removingHiddenHelmetRestoresAllHairOnlyAfterDebugHideEnds() {
        var loadout = new EquipmentLoadout();
        loadout.equip("all");
        assertTrue(loadout.unequip("helmet"));
        assertFalse(loadout.unequip("helmet"));
        for (boolean hide : new boolean[]{true,false}) {
            var bones = VisibilityComposer.compose(loadout, hide).subtreeBones();
            VisibilityComposer.HAIR_BONES.forEach(name -> assertEquals(!hide, bones.get(name)));
            for (String name : new String[]{"armor_t1_helmet","armor_t7_helmet"}) assertFalse(bones.get(name));
            for (String name : new String[]{"armor_t1_chest","armor_t1_arm_l","armor_t1_arm_r",
                    "armor_t1_leg_l","armor_t1_leg_r","armor_t1_boot_l","armor_t1_boot_r"}) assertTrue(bones.get(name));
        }
    }

    @Test void invalidOrInactivePieceLeavesEquippedHelmetAlone() {
        var loadout = new EquipmentLoadout();
        loadout.equip("helmet_t7");
        var before = loadout.activePieces();
        assertFalse(loadout.equip("helmet_t2"));
        assertFalse(loadout.equip(null));
        assertFalse(loadout.unequip("helmet_t1"));
        assertEquals(before,loadout.activePieces());
    }
}

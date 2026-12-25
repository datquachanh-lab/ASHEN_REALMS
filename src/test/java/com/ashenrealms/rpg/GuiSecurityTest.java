package com.ashenrealms.rpg;

import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.gui.ClassSelectionGui;
import com.ashenrealms.rpg.gui.RaceSelectionGui;
import com.ashenrealms.rpg.listeners.GuiListener;
import com.ashenrealms.rpg.race.Race;
import org.bukkit.event.inventory.ClickType;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * Verifies authoritative GUI slot mappings and strict click-type filtering.
 */
class GuiSecurityTest {

    @Test
    void raceGuiMapsExactSevenSlotsAndRejectsBorderSlots() {
        assertEquals(Race.HUMAN, RaceSelectionGui.getRaceForSlot(10).orElseThrow());
        assertEquals(Race.HIGH_ELF, RaceSelectionGui.getRaceForSlot(12).orElseThrow());
        assertEquals(Race.DWARF, RaceSelectionGui.getRaceForSlot(14).orElseThrow());
        assertEquals(Race.DRAKARI, RaceSelectionGui.getRaceForSlot(31).orElseThrow());
        assertEquals(Race.BEASTFOLK, RaceSelectionGui.getRaceForSlot(16).orElseThrow());
        assertEquals(Race.UMBRAKIN, RaceSelectionGui.getRaceForSlot(29).orElseThrow());
        assertEquals(Race.SERAPHIM, RaceSelectionGui.getRaceForSlot(33).orElseThrow());

        assertTrue(RaceSelectionGui.getRaceForSlot(-1).isEmpty());
        assertTrue(RaceSelectionGui.getRaceForSlot(0).isEmpty());
        assertTrue(RaceSelectionGui.getRaceForSlot(9).isEmpty());
        assertTrue(RaceSelectionGui.getRaceForSlot(17).isEmpty());
        assertTrue(RaceSelectionGui.getRaceForSlot(26).isEmpty());
    }

    @Test
    void classGuiMapsExactFourSlotsAndRejectsBorderSlots() {
        assertEquals(PlayerClass.VANGUARD, ClassSelectionGui.getClassForSlot(10).orElseThrow());
        assertEquals(PlayerClass.ARCANIST, ClassSelectionGui.getClassForSlot(12).orElseThrow());
        assertEquals(PlayerClass.RANGER, ClassSelectionGui.getClassForSlot(14).orElseThrow());
        assertEquals(PlayerClass.WARDEN, ClassSelectionGui.getClassForSlot(16).orElseThrow());

        assertTrue(ClassSelectionGui.getClassForSlot(11).isEmpty());
        assertTrue(ClassSelectionGui.getClassForSlot(13).isEmpty());
        assertTrue(ClassSelectionGui.getClassForSlot(15).isEmpty());
        assertTrue(ClassSelectionGui.getClassForSlot(-999).isEmpty());
    }

    @Test
    void guiClickFilterBlocksShiftDoubleNumberKeySwapAndDropClicks() {
        assertTrue(GuiListener.isAllowedSelectionClick(ClickType.LEFT));
        assertTrue(GuiListener.isAllowedSelectionClick(ClickType.RIGHT));

        assertFalse(GuiListener.isAllowedSelectionClick(ClickType.SHIFT_LEFT));
        assertFalse(GuiListener.isAllowedSelectionClick(ClickType.SHIFT_RIGHT));
        assertFalse(GuiListener.isAllowedSelectionClick(ClickType.DOUBLE_CLICK));
        assertFalse(GuiListener.isAllowedSelectionClick(ClickType.NUMBER_KEY));
        assertFalse(GuiListener.isAllowedSelectionClick(ClickType.SWAP_OFFHAND));
        assertFalse(GuiListener.isAllowedSelectionClick(ClickType.DROP));
        assertFalse(GuiListener.isAllowedSelectionClick(ClickType.CONTROL_DROP));
        assertFalse(GuiListener.isAllowedSelectionClick(ClickType.MIDDLE));
        assertFalse(GuiListener.isAllowedSelectionClick(ClickType.CREATIVE));
    }
}

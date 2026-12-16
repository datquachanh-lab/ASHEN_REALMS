package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.gui.AshenGuiHolder.GuiType;
import com.ashenrealms.rpg.gui.BlacksmithGui;
import org.bukkit.event.EventHandler;
import org.bukkit.event.inventory.ClickType;
import org.bukkit.event.inventory.InventoryClickEvent;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

class MenuClickOwnershipTest {
    @Test void onlySmithReceivesSmithClicksAndBothRespectCancellation() throws Exception {
        for (var type : GuiType.values())
            assertEquals(type != GuiType.BLACKSMITH, GuiListener.handlesClick(type));
        for (var listener : java.util.List.of(GuiListener.class, BlacksmithMenuListener.class)) {
            var handler = listener.getMethod("onInventoryClick", InventoryClickEvent.class);
            assertTrue(handler.getAnnotation(EventHandler.class).ignoreCancelled());
        }
    }

    @Test void balanceAndFrameCannotDispatchActions() {
        for (int slot=0; slot<54; slot++) {
            assertEquals(slot < 6, BlacksmithGui.getTabForSlot(slot).isPresent());
            assertEquals(slot == 40, BlacksmithGui.isActionSlot(slot));
        }
        for (var click : ClickType.values()) {
            boolean allowed = click == ClickType.LEFT || click == ClickType.RIGHT;
            assertEquals(allowed, BlacksmithGui.isAllowedClick(click));
            assertEquals(allowed, GuiListener.isAllowedSelectionClick(click));
        }
    }
}

package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.gui.AshenGuiHolder;
import com.ashenrealms.rpg.gui.BlacksmithGui;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.inventory.InventoryClickEvent;
import org.bukkit.event.inventory.InventoryCloseEvent;
import org.bukkit.event.inventory.InventoryDragEvent;
import org.bukkit.event.player.PlayerQuitEvent;
import org.bukkit.inventory.Inventory;

import java.util.Objects;

/**
 * Protects {@link BlacksmithGui} from item duping, drag/swap, shift-click, double-click,
 * and cleans up session state on close or disconnect.
 */
public final class BlacksmithMenuListener implements Listener {

    private final BlacksmithGui blacksmithGui;

    public BlacksmithMenuListener(BlacksmithGui blacksmithGui) {
        this.blacksmithGui = Objects.requireNonNull(blacksmithGui, "blacksmithGui must not be null");
    }

    @EventHandler(priority = EventPriority.HIGHEST, ignoreCancelled = true)
    public void onInventoryClick(InventoryClickEvent event) {
        Inventory topInventory = event.getView().getTopInventory();
        if (!(topInventory.getHolder() instanceof AshenGuiHolder holder)
                || GuiListener.handlesClick(holder.getGuiType())) {
            return;
        }

        event.setCancelled(true);

        if (!(event.getWhoClicked() instanceof Player player)) {
            return;
        }
        if (!BlacksmithGui.isAllowedClick(event.getClick())) {
            return;
        }
        if (event.getClickedInventory() == null || !event.getClickedInventory().equals(topInventory)) {
            return;
        }
        int rawSlot = event.getRawSlot();
        if (rawSlot < 0 || rawSlot >= topInventory.getSize()) {
            return;
        }

        blacksmithGui.handleClick(player, holder, rawSlot, event.getCurrentItem());
    }

    @EventHandler(priority = EventPriority.HIGHEST, ignoreCancelled = false)
    public void onInventoryDrag(InventoryDragEvent event) {
        if (event.getView().getTopInventory().getHolder() instanceof AshenGuiHolder holder
                && holder.getGuiType() == AshenGuiHolder.GuiType.BLACKSMITH) {
            event.setCancelled(true);
        }
    }

    @EventHandler(priority = EventPriority.NORMAL)
    public void onInventoryClose(InventoryCloseEvent event) {
        if (event.getInventory().getHolder() instanceof AshenGuiHolder holder
                && holder.getGuiType() == AshenGuiHolder.GuiType.BLACKSMITH
                && event.getPlayer() instanceof Player player) {
            blacksmithGui.onClose(player, holder);
        }
    }

    @EventHandler(priority = EventPriority.NORMAL)
    public void onPlayerQuit(PlayerQuitEvent event) {
        blacksmithGui.onQuit(event.getPlayer());
    }
}

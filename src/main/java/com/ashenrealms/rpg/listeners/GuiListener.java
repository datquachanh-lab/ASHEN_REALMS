package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.character.CharacterManager;
import com.ashenrealms.rpg.gui.AshenGuiHolder;
import com.ashenrealms.rpg.gui.GuiManager;
import com.ashenrealms.rpg.utils.MessageUtils;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.inventory.ClickType;
import org.bukkit.event.inventory.InventoryClickEvent;
import org.bukkit.event.inventory.InventoryCloseEvent;
import org.bukkit.event.inventory.InventoryDragEvent;
import org.bukkit.inventory.Inventory;

import java.util.Optional;
import java.util.UUID;

/**
 * Protects Race/Class selection GUIs from item manipulation, hotbar swaps, shift-clicks,
 * double-clicks, and drags while routing valid clicks to {@link GuiManager}.
 */
public final class GuiListener implements Listener {

    private final CharacterManager characterManager;
    private final GuiManager guiManager;

    public GuiListener(CharacterManager characterManager, GuiManager guiManager) {
        this.characterManager = characterManager;
        this.guiManager = guiManager;
    }

    /**
     * Allows only single left/right clicks for GUI choices; blocks shift-clicks,
     * number-key swaps, double-clicks, offhand swaps, and item drops.
     */
    public static boolean isAllowedSelectionClick(ClickType clickType) {
        return clickType == ClickType.LEFT || clickType == ClickType.RIGHT;
    }

    static boolean handlesClick(AshenGuiHolder.GuiType type) {
        return type != AshenGuiHolder.GuiType.BLACKSMITH;
    }

    @EventHandler(priority=EventPriority.MONITOR)
    public void onPack(org.bukkit.event.player.PlayerResourcePackStatusEvent event){
        if(event.getStatus()==org.bukkit.event.player.PlayerResourcePackStatusEvent.Status.SUCCESSFULLY_LOADED
                && guiManager.isRegaliaPack(event.getID()) && com.ashenrealms.rpg.gui.RoyalUi.regalia(event.getPlayer()))
            guiManager.upgradeRacePanel(event.getPlayer());
    }

    @EventHandler(priority = EventPriority.HIGHEST, ignoreCancelled = true)
    public void onInventoryClick(InventoryClickEvent event) {
        Inventory topInventory = event.getView().getTopInventory();
        if (!(topInventory.getHolder() instanceof AshenGuiHolder holder)) {
            return;
        }

        // BlacksmithMenuListener owns both cancellation and dispatch for its inventory.
        if (!handlesClick(holder.getGuiType())) return;
        event.setCancelled(true);

        if (!(event.getWhoClicked() instanceof Player player)) {
            return;
        }
        if (!isAllowedSelectionClick(event.getClick())) {
            return;
        }
        if (event.getClickedInventory() == null || !event.getClickedInventory().equals(topInventory)) {
            return;
        }
        int rawSlot = event.getRawSlot();
        if (rawSlot < 0 || rawSlot >= topInventory.getSize()) {
            return;
        }

        switch (holder.getGuiType()) {
            case TOWER -> guiManager.pointTower(player,holder,rawSlot);
            case HUNT -> guiManager.pointHunt(player,holder,rawSlot);
            case PROFILE -> guiManager.pointProfile(player,holder,rawSlot,event.isRightClick());
            case RACE_SELECTION -> guiManager.handleRaceClick(player, rawSlot, event.getCurrentItem());
            case GENDER_SELECTION -> guiManager.handleGenderClick(player, rawSlot, event.getCurrentItem());
            case CLASS_SELECTION -> guiManager.handleClassClick(player, rawSlot, event.getCurrentItem());
        }
    }

    @EventHandler(priority = EventPriority.HIGHEST, ignoreCancelled = false)
    public void onInventoryDrag(InventoryDragEvent event) {
        if (event.getView().getTopInventory().getHolder() instanceof AshenGuiHolder) {
            event.setCancelled(true);
        }
    }

    @EventHandler(priority = EventPriority.NORMAL)
    public void onInventoryClose(InventoryCloseEvent event) {
        if (!(event.getInventory().getHolder() instanceof AshenGuiHolder holder)) {
            return;
        }
        if (!(event.getPlayer() instanceof Player player)) {
            return;
        }

        UUID uuid = player.getUniqueId();
        guiManager.onGuiClosed(uuid);

        if (holder.getGuiType() != AshenGuiHolder.GuiType.RACE_SELECTION || holder.switchingPanel()) {
            return;
        }
        if (guiManager.isSelectionPending(uuid) || characterManager.isLoading(uuid)) {
            return;
        }

        Optional<CharacterData> cached = characterManager.getCached(uuid);
        if (cached.isEmpty() || !cached.get().hasRace()) {
            player.sendMessage(MessageUtils.warn(
                    "Bạn chưa chọn Chủng tộc. Hãy gõ /ashen race để mở lại giao diện chọn Chủng tộc."));
        }
    }
}

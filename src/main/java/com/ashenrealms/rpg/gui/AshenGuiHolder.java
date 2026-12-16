package com.ashenrealms.rpg.gui;

import org.bukkit.entity.Player;
import org.bukkit.inventory.Inventory;
import org.bukkit.inventory.InventoryHolder;
import org.jetbrains.annotations.NotNull;

/**
 * Custom {@link InventoryHolder} identifying AshenRPG menus safely.
 */
public final class AshenGuiHolder implements InventoryHolder {

    public enum GuiType {
        RACE_SELECTION,
        GENDER_SELECTION,
        CLASS_SELECTION,
        PROFILE, SKILLS,
        BLACKSMITH
    }

    private final GuiType guiType;
    private Inventory inventory;

    private final boolean styled;
    public AshenGuiHolder(GuiType guiType) {
        this(guiType,false);
    }

    AshenGuiHolder(GuiType guiType, boolean styled) {
        this.guiType = guiType;
        this.styled = styled;
    }

    /** Only inspect the open view for players who actually loaded a covering pack. */
    public static boolean hasOpenPanel(Player player) {
        if (!RoyalUi.panel(player)) return false;
        return player.getOpenInventory().getTopInventory().getHolder(false) instanceof AshenGuiHolder menu
                && coversInventory(menu.guiType, menu.styled, true);
    }

    public boolean coversInventory(Player player) {
        return coversInventory(guiType, styled, RoyalUi.panel(player));
    }

    static boolean coversInventory(GuiType type, boolean styled, boolean panel) {
        return styled && panel && (type == GuiType.PROFILE || type == GuiType.BLACKSMITH);
    }

    boolean styled() { return styled; }

    public GuiType getGuiType() {
        return guiType;
    }

    void setInventory(Inventory inventory) {
        this.inventory = inventory;
    }

    @Override
    public @NotNull Inventory getInventory() {
        return inventory;
    }
}

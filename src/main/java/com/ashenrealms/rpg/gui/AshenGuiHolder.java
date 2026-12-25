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
        PROFILE, SKILLS, TOWER, HUNT, GEAR,
        BLACKSMITH
    }

    private final GuiType guiType;
    private Inventory inventory;
    private HuntDirectory hunt;
    private com.ashenrealms.rpg.world.valthera.ValtheraJournal.Directory tower;
    void tower(com.ashenrealms.rpg.world.valthera.ValtheraJournal.Directory snapshot){tower=snapshot;}
    com.ashenrealms.rpg.world.valthera.ValtheraJournal.Directory tower(){return tower;}
    private final java.util.EnumSet<TowerDirectory.Gate> lit=java.util.EnumSet.noneOf(TowerDirectory.Gate.class);
    void available(TowerDirectory.Gate gate){lit.add(gate);}
    boolean offers(TowerDirectory.Gate gate){return lit.contains(gate);}
    void hunt(HuntDirectory guide){hunt=guide;}
    public HuntDirectory hunt(){return hunt;}

    private final boolean styled;
    final RaceSelectionGui.Preview racePreview=new RaceSelectionGui.Preview();
    final OriginSteps.Choice stepChoice=new OriginSteps.Choice();
    private boolean refreshing;
    void refreshing(){refreshing=true;}
    public boolean switchingPanel(){return refreshing;}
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
        return styled && panel && (type == GuiType.PROFILE || type == GuiType.BLACKSMITH || type == GuiType.SKILLS
                || type == GuiType.RACE_SELECTION || type == GuiType.GENDER_SELECTION || type == GuiType.CLASS_SELECTION);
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

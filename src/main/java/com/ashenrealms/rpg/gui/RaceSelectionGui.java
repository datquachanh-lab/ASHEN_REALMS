package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.utils.ItemBuilder;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.format.NamedTextColor;
import net.kyori.adventure.text.format.TextDecoration;
import org.bukkit.Bukkit;
import org.bukkit.Material;
import org.bukkit.NamespacedKey;
import org.bukkit.inventory.Inventory;
import org.bukkit.inventory.ItemStack;

import java.util.List;
import java.util.Optional;

/**
 * Builds the 7-Race selection GUI per MASTER_BLUEPRINT.md (Phần II.6).
 */
public final class RaceSelectionGui {

    public static final int INVENTORY_SIZE = 27;
    private static final int[] RACE_SLOTS = {10, 11, 12, 13, 14, 15, 16};

    private RaceSelectionGui() {
    }

    /**
     * Authoritative server-side mapping from GUI slot index to {@link Race}.
     *
     * @param rawSlot clicked raw inventory slot
     * @return corresponding race, or {@link Optional#empty()} if slot is decorative/invalid
     */
    public static Optional<Race> getRaceForSlot(int rawSlot) {
        Race[] races = Race.values();
        for (int i = 0; i < RACE_SLOTS.length && i < races.length; i++) {
            if (RACE_SLOTS[i] == rawSlot) {
                return Optional.of(races[i]);
            }
        }
        return Optional.empty();
    }

    public static Inventory create(NamespacedKey raceKey) {
        return create(raceKey, false);
    }

    static Inventory create(NamespacedKey raceKey, boolean styled) {
        AshenGuiHolder holder = new AshenGuiHolder(AshenGuiHolder.GuiType.RACE_SELECTION);
        Inventory inventory = Bukkit.createInventory(
                holder,
                INVENTORY_SIZE,
                styled ? RoyalUi.page(0) : Component.text("AshenRPG - Chọn Chủng Tộc", NamedTextColor.GOLD, TextDecoration.BOLD)
        );
        holder.setInventory(inventory);

        ItemStack filler = ItemBuilder.of(Material.GRAY_STAINED_GLASS_PANE)
                .name(Component.text(" ", NamedTextColor.DARK_GRAY))
                .hideFlags()
                .build();
        if (!styled) for (int slot = 0; slot < INVENTORY_SIZE; slot++) {
            inventory.setItem(slot, filler);
        }

        Race[] races = Race.values();
        for (int i = 0; i < races.length && i < RACE_SLOTS.length; i++) {
            Race race = races[i];
            ItemStack icon = ItemBuilder.of(race.getIconMaterial())
                    .name(Component.text(race.getDisplayName(), NamedTextColor.AQUA, TextDecoration.BOLD))
                    .lore(List.of(
                            Component.text("Quê hương: " + race.homelandLabel(), NamedTextColor.GRAY),
                            Component.empty(),
                            Component.text("Nội tại:", NamedTextColor.GOLD),
                            Component.text("  " + race.getPassiveDescription(), NamedTextColor.WHITE),
                            Component.empty(),
                            Component.text("Kỹ năng chủng tộc (" + race.getSkillName() + "):", NamedTextColor.GOLD),
                            Component.text("  " + race.getSkillDescription(), NamedTextColor.WHITE),
                            Component.empty(),
                            Component.text("Nhấn để chọn chủng tộc này", NamedTextColor.GREEN)
                    ))
                    .hideFlags()
                    .persistentString(raceKey, race.getId())
                    .build();
            inventory.setItem(RACE_SLOTS[i], icon);
        }

        return inventory;
    }
}

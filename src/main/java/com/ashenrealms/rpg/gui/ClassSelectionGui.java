package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.utils.ItemBuilder;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.format.NamedTextColor;
import net.kyori.adventure.text.format.TextDecoration;
import org.bukkit.Bukkit;
import org.bukkit.Material;
import org.bukkit.NamespacedKey;
import org.bukkit.inventory.Inventory;
import org.bukkit.inventory.ItemStack;

import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

/**
 * Builds the 4-Class selection GUI per MASTER_BLUEPRINT.md (Phần II.5).
 */
public final class ClassSelectionGui {

    public static final int INVENTORY_SIZE = 27;
    private static final int[] CLASS_SLOTS = {10, 12, 14, 16};

    private ClassSelectionGui() {
    }

    /**
     * Authoritative server-side mapping from GUI slot index to {@link PlayerClass}.
     *
     * @param rawSlot clicked raw inventory slot
     * @return corresponding class, or {@link Optional#empty()} if slot is decorative/invalid
     */
    public static Optional<PlayerClass> getClassForSlot(int rawSlot) {
        PlayerClass[] classes = PlayerClass.values();
        for (int i = 0; i < CLASS_SLOTS.length && i < classes.length; i++) {
            if (CLASS_SLOTS[i] == rawSlot) {
                return Optional.of(classes[i]);
            }
        }
        return Optional.empty();
    }

    public static Inventory create(NamespacedKey classKey) {
        return create(classKey, null, 0);
    }

    static Inventory create(NamespacedKey classKey, BlacksmithGui smith, long gold) {
        AshenGuiHolder holder = new AshenGuiHolder(AshenGuiHolder.GuiType.CLASS_SELECTION);
        Inventory inventory = Bukkit.createInventory(
                holder,
                INVENTORY_SIZE,
                Component.text("AshenRPG - Chọn Class", NamedTextColor.GOLD, TextDecoration.BOLD)
        );
        holder.setInventory(inventory);

        ItemStack filler = ItemBuilder.of(Material.GRAY_STAINED_GLASS_PANE)
                .name(Component.text(" ", NamedTextColor.DARK_GRAY))
                .hideFlags()
                .build();
        for (int slot = 0; slot < INVENTORY_SIZE; slot++) {
            inventory.setItem(slot, filler);
        }

        PlayerClass[] classes = PlayerClass.values();
        for (int i = 0; i < classes.length && i < CLASS_SLOTS.length; i++) {
            PlayerClass playerClass = classes[i];
            List<Component> lore = new ArrayList<>();
            lore.add(Component.text("Phân loại: " + playerClass.getArchetype(), NamedTextColor.YELLOW));
            lore.add(Component.text("Chỉ số chính: " + String.join(", ", playerClass.getPrimaryStats()), NamedTextColor.GRAY));
            if (smith != null) lore.addAll(smith.classPreview(playerClass, gold));
            lore.add(Component.empty());
            lore.add(Component.text("Vai trò:", NamedTextColor.GOLD));
            for (String role : playerClass.getRoles()) {
                lore.add(Component.text("  - " + role, NamedTextColor.WHITE));
            }
            lore.add(Component.empty());
            lore.add(Component.text("Kỹ năng:", NamedTextColor.GOLD));
            for (String skill : playerClass.getSkills()) {
                lore.add(Component.text("  • " + skill, NamedTextColor.AQUA));
            }
            lore.add(Component.empty());
            lore.add(Component.text("Nhấn để chọn Class này", NamedTextColor.GREEN));

            ItemStack icon = ItemBuilder.of(playerClass.getIconMaterial())
                    .name(Component.text(playerClass.getDisplayName(), NamedTextColor.LIGHT_PURPLE, TextDecoration.BOLD))
                    .lore(lore)
                    .hideFlags()
                    .persistentString(classKey, playerClass.getId())
                    .build();
            inventory.setItem(CLASS_SLOTS[i], icon);
        }

        return inventory;
    }
}

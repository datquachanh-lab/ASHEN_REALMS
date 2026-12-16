package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.classes.PlayerClass;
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

    static List<Component> description(PlayerClass role, Race race, List<Component> prices) {
        List<Component> lines = new ArrayList<>();
        lines.add(Component.text(role.getArchetype(), NamedTextColor.YELLOW));
        lines.add(Component.text("Chỉ số chính: " + String.join(", ", role.getPrimaryStats()), NamedTextColor.GRAY));
        for (String task : role.getRoles()) {
            lines.add(Component.text("• " + task, NamedTextColor.WHITE));
        }
        lines.addAll(prices);
        lines.add(Component.text("Ô 1 chuột trái • Ô 2–7 chuột phải", NamedTextColor.GOLD));
        List<String> skills = role.getSkills();
        for (int slot = 2; slot <= 5; slot++) {
            lines.add(Component.text(slot + " • " + skills.get(slot - 2), NamedTextColor.AQUA));
        }
        String racial = race == null ? "Kỹ năng tộc" : race.getSkillName() + " (tộc)";
        lines.add(Component.text("6 • " + racial, NamedTextColor.LIGHT_PURPLE));
        lines.add(Component.text("7 • " + skills.getLast(), NamedTextColor.GOLD));
        lines.add(Component.text("Nhấn để chọn " + role.getDisplayName(), NamedTextColor.GREEN));
        return List.copyOf(lines);
    }

    public static Inventory create(NamespacedKey classKey) {
        return create(classKey, null, 0, null);
    }

    static Inventory create(NamespacedKey classKey, BlacksmithGui smith, long gold, Race race) {
        return create(classKey, smith, gold, race, false);
    }

    static Inventory create(NamespacedKey classKey, BlacksmithGui smith, long gold, Race race, boolean styled) {
        AshenGuiHolder holder = new AshenGuiHolder(AshenGuiHolder.GuiType.CLASS_SELECTION);
        Inventory inventory = Bukkit.createInventory(
                holder,
                INVENTORY_SIZE,
                styled ? RoyalUi.page(2) : Component.text("AshenRPG - Chọn Class", NamedTextColor.GOLD, TextDecoration.BOLD)
        );
        holder.setInventory(inventory);

        ItemStack filler = ItemBuilder.of(Material.GRAY_STAINED_GLASS_PANE)
                .name(Component.text(" ", NamedTextColor.DARK_GRAY))
                .hideFlags()
                .build();
        if (!styled) for (int slot = 0; slot < INVENTORY_SIZE; slot++) {
            inventory.setItem(slot, filler);
        }

        PlayerClass[] classes = PlayerClass.values();
        for (int i = 0; i < classes.length && i < CLASS_SLOTS.length; i++) {
            PlayerClass playerClass = classes[i];
            List<Component> prices = smith == null ? List.of() : smith.classPreview(playerClass, gold);
            List<Component> lore = description(playerClass, race, prices);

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

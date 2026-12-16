package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.utils.ItemBuilder;
import java.util.Set;
import org.bukkit.Material;
import org.bukkit.NamespacedKey;

/** Only for freshly built menu entries. Never decorate a physical or delivered item. */
final class ForgeIcon {
    private ForgeIcon() {}
    private static final Set<String> ART=Set.of(
            "wpn_vanguard_greatsword", "wpn_vanguard_longsword", "wpn_vanguard_warhammer",
            "wpn_arcanist_staff", "wpn_arcanist_grimoire", "wpn_arcanist_wand",
            "wpn_ranger_longbow", "wpn_ranger_crossbow", "wpn_ranger_twin_daggers",
            "wpn_warden_tower_mace", "wpn_warden_halberd", "wpn_warden_runic_blade",
            "armor_ashen_helmet", "armor_ashen_chestplate", "armor_ashen_leggings",
            "armor_ashen_boots", "acc_ashen_ring", "acc_ashen_amulet",
            "rune_ruby", "rune_sapphire", "rune_emerald", "rune_topaz", "rune_amethyst",
            "rune_diamond", "coins");

    // Only use the additional archive's exact, known keys on transient smith cards.
    static NamespacedKey supply(boolean loaded, String id, String model) {
        if (!loaded || id == null || model == null) return null;
        if (id.matches("mat_floor_(0[1-9]|1[0-4])") && model.equals("ashen:mat/"+id.substring(4))
                || id.matches("stone_t[1-7]") && model.equals("ashen:stone/"+id.substring(6)))
            return NamespacedKey.fromString(model);
        return null;
    }

    static NamespacedKey model(boolean loaded, String id) {
        return loaded && id!=null && ART.contains(id) ? NamespacedKey.fromString("ashen:smith/"+id) : null;
    }
    static org.bukkit.inventory.ItemStack preview(ItemBuilder builder) {
        // Default attributes belong to the vanilla icon material, not the RPG recipe.
        var icon = builder.hideFlags().build();
        icon.unsetData(io.papermc.paper.datacomponent.DataComponentTypes.ATTRIBUTE_MODIFIERS);
        return icon;
    }

    static ItemBuilder button(Material material, boolean loaded, String id) {
        return ItemBuilder.of(material).icon(model(loaded,id));
    }
}

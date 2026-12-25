package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.items.Tier;
import com.ashenrealms.rpg.classes.PlayerClass;
import java.util.Map;
import com.ashenrealms.rpg.race.Race;
import io.papermc.paper.datacomponent.DataComponentTypes;
import io.papermc.paper.datacomponent.item.CustomModelData;
import org.bukkit.inventory.ItemStack;

import java.util.List;
import java.util.Locale;
import java.util.Set;

/** Visual hint only. No reads from this component may authorize an item or determine tier. */
public final class WeaponArt {
    private WeaponArt() {}
    private static final String PREFIX = "ashen:atelier/";
    private static final Set<String> SUPPORTED = Set.of(
            "wpn_vanguard_greatsword", "wpn_vanguard_longsword", "wpn_vanguard_warhammer",
            "wpn_arcanist_staff", "wpn_arcanist_grimoire", "wpn_arcanist_wand",
            "wpn_ranger_longbow", "wpn_ranger_crossbow", "wpn_ranger_twin_daggers",
            "wpn_warden_tower_mace", "wpn_warden_halberd", "wpn_warden_runic_blade");

    private static final String SENTINEL = "ashen:sentinel/";
    private static final Map<String,String> GEAR = Map.of(
            "armor_ashen_helmet","helmet", "armor_ashen_chestplate","chestplate",
            "armor_ashen_leggings","leggings", "armor_ashen_boots","boots",
            "acc_ashen_ring","ring", "acc_ashen_amulet","amulet");

    static String key(Race race, PlayerClass role, String template, Tier tier) {
        if (race == null || template == null || tier == null) return null;
        String slot = GEAR.get(template);
        if (slot == null) return key(race,template,tier);
        if (role == null) return null;
        return SENTINEL + race.name().toLowerCase(Locale.ROOT) + "_" + role.getId() + "_" + slot + "_t" + tier.getValue();
    }

    static String key(Race race, String template, Tier tier) {
        if (race == null || tier == null || template == null || !SUPPORTED.contains(template)) return null;
        return PREFIX + race.name().toLowerCase(Locale.ROOT) + "_" + template.substring(4) + "_t" + tier.getValue();
    }

    static boolean replace(List<String> old, String next) {
        if (next == null) return false;
        String family = next.startsWith(SENTINEL) ? SENTINEL : PREFIX;
        return next.startsWith(family) && (old.isEmpty() ||
                (old.getFirst().startsWith(family) && !old.getFirst().equals(next)));
    }

    // Keep the default item model on real stacks. The pack selects the string locally for each viewer.
    public static void apply(ItemStack stack, Race race, String template, Tier tier) {
        apply(stack,race,null,template,tier);
    }

    public static void apply(ItemStack stack, Race race, PlayerClass role, String template, Tier tier) {
        String next = key(race,role,template,tier);
        if (next == null) return;
        var current = stack.getData(DataComponentTypes.CUSTOM_MODEL_DATA);
        var strings = current == null ? List.<String>of() : current.strings();
        if (!replace(strings, next)) return;
        var hint = CustomModelData.customModelData().addString(next);
        if (current != null) {
            hint.addFloats(current.floats()).addColors(current.colors()).addFlags(current.flags());
            if (strings.size() > 1) hint.addStrings(strings.subList(1, strings.size()));
        }
        stack.setData(DataComponentTypes.CUSTOM_MODEL_DATA, hint);
    }
}

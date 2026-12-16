package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.items.*;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.format.NamedTextColor;
import net.kyori.adventure.text.format.TextColor;
import net.kyori.adventure.text.format.TextDecoration;
import java.util.*;

/** Shared display format. Never infer the item's tier or identity from visible text. */
public record EquipmentLabel(Component name, List<Component> lore) {
    public static final TextColor GOLD = TextColor.color(0xD4AF37);

    private static Component name(ItemTemplate template, Tier tier) {
        return Component.text(template.displayName() + " [" + tier.name() + "]", GOLD, TextDecoration.BOLD)
                .decoration(TextDecoration.ITALIC, false);
    }

    private static Component tierLine(Tier tier, Rarity rarity) {
        return Component.text("Tier: " + tier.name() + " | Rarity: " + rarity.name(), NamedTextColor.GRAY)
                .decoration(TextDecoration.ITALIC, false);
    }

    public static EquipmentLabel of(ItemTemplate template, Tier tier, Rarity rarity) {
        return new EquipmentLabel(name(template,tier), List.of(tierLine(tier,rarity),
                Component.text("Slot: " + template.slot().name(), NamedTextColor.AQUA)
                        .decoration(TextDecoration.ITALIC, false)));
    }

    /** Only replace fields that still match the blacksmith format, independently of each other. */
    public Optional<EquipmentLabel> update(ItemTemplate template, ItemInstance item,
                                           WeaponCustody live, long epoch) {
        if (!template.slot().isWeapon() || !live.matches(item,epoch,1)
                || !template.templateId().equals(item.templateId())) return Optional.empty();
        return replaceKnown(template,item);
    }

    public Optional<EquipmentLabel> updateArmor(ItemTemplate template, ItemInstance item, WeaponCustody live,long epoch) {
        return matchesArmor(template,item,live,epoch) ? replaceKnown(template,item) : Optional.empty();
    }

    static boolean matchesArmor(ItemTemplate template, ItemInstance item, WeaponCustody live, long epoch) {
        return template.slot().isWearable() && live.matchesEquipment(item,epoch,1)
                && template.templateId().equals(item.templateId())
                && (live.slot()<36 || live.slot()==com.ashenrealms.rpg.database.DeathDurability.Armor.index(template.slot()));
    }

    private Optional<EquipmentLabel> replaceKnown(ItemTemplate template,ItemInstance item) {
        var target = of(template,item.tier(),item.rarity());
        boolean rename = name != null && !name.equals(target.name) &&
                Arrays.stream(Tier.values()).anyMatch(t -> name(template,t).equals(name));
        boolean rewrite = !lore.isEmpty() && !lore.getFirst().equals(target.lore.getFirst()) &&
                Arrays.stream(Tier.values()).anyMatch(t -> tierLine(t,item.rarity()).equals(lore.getFirst()));
        if (!rename && !rewrite) return Optional.empty();
        List<Component> lines = lore;
        if (rewrite) {
            lines = new ArrayList<>(lore);
            lines.set(0,target.lore.getFirst());
        }
        return Optional.of(new EquipmentLabel(rename ? target.name : name, List.copyOf(lines)));
    }
}

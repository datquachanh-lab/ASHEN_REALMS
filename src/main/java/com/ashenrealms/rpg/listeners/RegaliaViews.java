package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.gui.RoyalUi;
import com.ashenrealms.rpg.items.EquipmentSlot;
import io.papermc.paper.datacomponent.DataComponentTypes;
import net.kyori.adventure.key.Key;
import org.bukkit.Bukkit;
import org.bukkit.entity.Player;
import org.bukkit.inventory.ItemStack;

import java.util.EnumMap;
import java.util.logging.Logger;

/** One main-thread render. No Player or equipment references survive this call. */
final class RegaliaViews {
    private final EnumMap<org.bukkit.inventory.EquipmentSlot,ItemStack> vanilla =
            new EnumMap<>(org.bukkit.inventory.EquipmentSlot.class);
    private final EnumMap<org.bukkit.inventory.EquipmentSlot,ItemStack> custom =
            new EnumMap<>(org.bukkit.inventory.EquipmentSlot.class);

    static org.bukkit.inventory.EquipmentSlot position(EquipmentSlot slot) {
        return switch (slot) {
            case HELMET -> org.bukkit.inventory.EquipmentSlot.HEAD;
            case CHESTPLATE -> org.bukkit.inventory.EquipmentSlot.CHEST;
            case LEGGINGS -> org.bukkit.inventory.EquipmentSlot.LEGS;
            case BOOTS -> org.bukkit.inventory.EquipmentSlot.FEET;
            default -> null;
        };
    }

    static boolean armor(org.bukkit.inventory.EquipmentSlot slot) {
        return switch (slot) {
            case HEAD, CHEST, LEGS, FEET -> true;
            default -> false;
        };
    }

    static <T> T layer(boolean enabled,boolean loaded,T sentinel,T fallback) {
        return enabled && loaded ? sentinel : fallback;
    }

    boolean isEmpty() { return vanilla.isEmpty(); }

    void add(EquipmentSlot slot, ItemStack real, String verified) {
        var target=position(slot);
        if (target==null || real.getAmount()!=1 || !PaperAssetResolver.isSentinelArmor(real)) return;
        var eq=real.getData(DataComponentTypes.EQUIPPABLE);
        if (eq==null || eq.slot()!=target || eq.assetId()==null) return;
        var id=eq.assetId();
        if (!id.asString().equals("minecraft:iron")
                && !(id.namespace().equals("ashen") && id.value().startsWith("sentinel/"))) return;

        // Render-only values. Never copy ownership, lore, PDC, stats or inventory data.
        var plain=ItemStack.of(real.getType());
        plain.copyDataFrom(real,key -> key==DataComponentTypes.TRIM);
        var glint=real.getData(DataComponentTypes.ENCHANTMENT_GLINT_OVERRIDE);
        if (glint!=null || !real.getEnchantments().isEmpty())
            plain.setData(DataComponentTypes.ENCHANTMENT_GLINT_OVERRIDE,glint==null || glint);
        var styled=plain;
        if (verified!=null) {
            styled=plain.clone();
            var base=plain.getData(DataComponentTypes.EQUIPPABLE);
            styled.setData(DataComponentTypes.EQUIPPABLE,base.toBuilder().assetId(Key.key("ashen",verified)).build());
        }
        vanilla.put(target,plain);
        custom.put(target,styled);
    }

    void publish(Player wearer, boolean enabled, Logger logger) {
        for (var viewer:wearer.getTrackedBy()) {
            if (viewer==wearer || !viewer.isOnline() || Bukkit.getPlayer(viewer.getUniqueId())!=viewer
                    || viewer.getWorld()!=wearer.getWorld() || !viewer.canSee(wearer)) continue;
            try {
                viewer.sendEquipmentChange(wearer,layer(enabled,RoyalUi.regalia(viewer),custom,vanilla));
            } catch (RuntimeException unavailable) {
                logger.warning("Regalia viewer deferred "+unavailable.getClass().getSimpleName());
            }
        }
    }
}

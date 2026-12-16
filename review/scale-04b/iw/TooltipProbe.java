package com.ashenrealms.qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.gui.EquipmentLabel;
import com.ashenrealms.rpg.gui.WeaponTooltip;
import com.ashenrealms.rpg.items.*;
import com.ashenrealms.rpg.listeners.PaperAssetResolver;
import io.papermc.paper.datacomponent.DataComponentTypes;
import io.papermc.paper.datacomponent.item.ItemLore;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;
import org.bukkit.Bukkit;
import org.bukkit.Material;
import org.bukkit.inventory.ItemStack;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.UUID;

/** In-memory Paper serialization only. No player, inventory delivery, DB writes or gameplay transactions. */
public final class TooltipProbe extends JavaPlugin {
    @Override public void onEnable() {
        Bukkit.getScheduler().runTask(this, () -> {
            try { check(); }
            catch (Exception | AssertionError e) {
                getLogger().log(java.util.logging.Level.SEVERE, "IW failed", e);
            }
        });
    }

    private EquipmentLabel read(ItemStack stack) {
        return new EquipmentLabel(stack.getData(DataComponentTypes.CUSTOM_NAME),
                stack.getData(DataComponentTypes.LORE).lines());
    }

    private void check() throws Exception {
        if (!"127.0.0.1".equals(Bukkit.getIp()) || Bukkit.getPort()!=25719
                || !Bukkit.getOnlinePlayers().isEmpty()) throw new AssertionError("isolation");
        var core=(AshenRPG) Bukkit.getPluginManager().getPlugin("AshenRPG");
        int count=0;
        for (var t : core.getItemRegistry().getTemplates().values()) {
            if (!t.slot().isWeapon()) continue;
            var item=ItemInstance.createNew(UUID.randomUUID(),UUID.randomUUID(),t,Rarity.COMMON).issuedFor(1);
            var initial=EquipmentLabel.of(t,Tier.T1,Rarity.COMMON);
            var stack=new ItemStack(PaperAssetResolver.resolveMaterial(t.asset(),Material.IRON_SWORD));
            var meta=stack.getItemMeta();
            meta.displayName(initial.name());
            meta.lore(initial.lore());
            stack.setItemMeta(meta);
            stack=ItemStack.deserializeBytes(stack.serializeAsBytes());
            for (Tier tier : Tier.values()) {
                item=item.withTier(tier).withRevision(tier.ordinal());
                var proof=new WeaponCustody(item.ownerUuid(),1,2,7,item.instanceId(),t.templateId(),item.revision());
                var old=read(stack);
                var next=WeaponTooltip.refresh(old,t,item,proof,2).orElseThrow();
                stack.setData(DataComponentTypes.CUSTOM_NAME,next.name());
                stack.setData(DataComponentTypes.LORE, ItemLore.lore(next.lore()));
                stack=ItemStack.deserializeBytes(stack.serializeAsBytes());
                var restored=read(stack);
                var text=restored.lore().stream().map(PlainTextComponentSerializer.plainText()::serialize).toList();
                if (t.weaponType()==WeaponType.GREATSWORD && tier.ordinal()<3) getLogger().info("IW "+text);
                if (!next.equals(restored) || text.size()!=7 || !text.getFirst().contains("Tier: "+tier.name())
                        || WeaponTooltip.refresh(restored,t,item,proof,2).isPresent())
                    throw new AssertionError(t.templateId()+" "+tier+" "+text);
                count++;
            }
        }
        if (count!=84) throw new AssertionError("count="+count);
        getLogger().info("IW PASS count="+count);
    }
}

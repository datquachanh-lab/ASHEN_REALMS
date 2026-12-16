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
import java.util.*;

/** In-memory Paper serialization only. No player, inventory delivery, DB writes or gameplay transactions. */
public final class RuneProbe extends JavaPlugin {
    @Override public void onEnable() {
        Bukkit.getScheduler().runTask(this, () -> {
            try { check(); }
            catch (Exception | AssertionError e) {
                getLogger().log(java.util.logging.Level.SEVERE, "IY failed", e);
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
        var registry = core.getItemRegistry();
        int count = 0;
        for (var t : registry.getTemplates().values()) {
            if (!t.slot().isWeapon()) continue;
            for (Rarity rarity : Rarity.values()) {
                var item = ItemInstance.createNew(UUID.randomUUID(),UUID.randomUUID(),t,rarity).issuedFor(1);
                var label = EquipmentLabel.of(t,Tier.T1,rarity);
                var stack = new ItemStack(PaperAssetResolver.resolveMaterial(t.asset(), Material.IRON_SWORD));
                var note = net.kyori.adventure.text.Component.text("Kỷ vật");
                var lore = new ArrayList<>(label.lore());
                lore.add(note);
                var meta = stack.getItemMeta();
                meta.displayName(label.name());
                meta.lore(lore);
                var key = new org.bukkit.NamespacedKey(this,"sentinel");
                var type = org.bukkit.persistence.PersistentDataType.STRING;
                meta.getPersistentDataContainer().set(key,type,item.instanceId().toString());
                stack.setItemMeta(meta);
                stack = ItemStack.deserializeBytes(stack.serializeAsBytes());
                var full = item.durability();
                for (int step = 0; step < 7; step++) {
                    var runes = switch (step) {
                        case 0, 6 -> List.<String>of();
                        case 1 -> List.of("rune_ruby:2","rune_diamond");
                        case 2, 3, 4 -> List.of("rune_sapphire","rune_topaz");
                        default -> List.of("rune_amethyst","rune_emerald","missing");
                    };
                    item = item.withSockets(new SocketState(3,0,runes))
                            .withDurability(step==3 ? full.withDamage(full.max()) : full).withRevision(step);
                    var proof = new WeaponCustody(item.ownerUuid(),1,2,7,item.instanceId(),t.templateId(),step);
                    var before = read(stack);
                    if (WeaponTooltip.refresh(before,t,item,proof,3,registry).isPresent())
                        throw new AssertionError("stale session");
                    var next = WeaponTooltip.refresh(before,t,item,proof,2,registry).orElseThrow();
                    stack.setData(DataComponentTypes.LORE, ItemLore.lore(next.lore()));
                    stack = ItemStack.deserializeBytes(stack.serializeAsBytes());
                    var after = read(stack);
                    var text = after.lore().stream().map(PlainTextComponentSerializer.plainText()::serialize).toList();
                    var details = text.stream().filter(x->x.startsWith("◇ ")).toList();
                    if (!after.equals(next) || !after.lore().getLast().equals(note)
                            || !item.instanceId().toString().equals(stack.getPersistentDataContainer().get(key,type))
                            || details.size() != (step==3 ? 0 : runes.size())
                            || text.stream().filter(x->x.startsWith("Rune: ")).count()!=1
                            || (step==3) != text.stream().anyMatch(x->x.startsWith("Đã hỏng"))
                            || WeaponTooltip.refresh(after,t,item,proof,2,registry).isPresent())
                        throw new AssertionError(t.templateId()+" "+rarity+" step "+step);
                    if (step==1 && rarity==Rarity.RARE && (!details.getFirst().contains("STR +9,44")
                            || !details.getLast().contains("CRIT +1,77%") || !details.getLast().contains("DEF +4,72")))
                        throw new AssertionError("scaled stats");
                    if ((step==2 || step==4) && (!details.getFirst().contains("SAPPHIRE")
                            || !details.getLast().contains("TOPAZ"))) throw new AssertionError("replaced");
                    if (step==5 && !details.getLast().endsWith("Chưa xác định")) throw new AssertionError("unknown");
                    if (t.templateId().equals("wpn_vanguard_greatsword") && rarity==Rarity.RARE)
                        getLogger().info("IY step="+step+" "+text);
                    count++;
                }
            }
        }
        if (count!=504) throw new AssertionError("coverage "+count);
        getLogger().info("IY PASS "+count);
    }
}

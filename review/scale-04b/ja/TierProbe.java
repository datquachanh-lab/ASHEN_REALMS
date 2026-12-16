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
import com.ashenrealms.rpg.gui.BlacksmithGui;

/** In-memory Paper serialization only. No player, inventory delivery, DB writes or gameplay transactions. */
public final class TierProbe extends JavaPlugin {
    @Override public void onEnable() {
        Bukkit.getScheduler().runTask(this, () -> {
            try { check(); }
            catch (Exception | AssertionError e) {
                getLogger().log(java.util.logging.Level.SEVERE, "JA failed", e);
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

        var owner = UUID.randomUUID();

        var manager = new EquipmentManager(registry);
        var live = core.getBlacksmithGui();
        var constructor = BlacksmithGui.class.getConstructors()[0];
        var args = new ArrayList<>();
        for (var name: List.of("plugin","characterManager","itemRegistry","recipeRegistry","enhancementConfig",
                "equipmentManager","statManager","coordinator","craftingEngine","upgradeEngine","fusionEngine",
                "repairService","runeService")) {
            var f = BlacksmithGui.class.getDeclaredField(name);
            f.setAccessible(true);
            args.add(name.equals("equipmentManager") ? manager : f.get(live));
        }
        var gui = (BlacksmithGui)constructor.newInstance(args.toArray());
        var field = EquipmentManager.class.getDeclaredField("loadouts");
        field.setAccessible(true);
        @SuppressWarnings("unchecked")
        var local = (Map<UUID,EquipmentLoadout>)field.get(manager);
        var render = BlacksmithGui.class.getDeclaredMethod("renderUpgradeTab", org.bukkit.inventory.Inventory.class,
                UUID.class, BlacksmithGui.SessionState.class, boolean.class);
        render.setAccessible(true);
        var gen = BlacksmithGui.SessionState.class.getDeclaredField("generation");
        var token = BlacksmithGui.SessionState.class.getDeclaredField("selectedToken");
        gen.setAccessible(true);
        token.setAccessible(true);
        var plain = PlainTextComponentSerializer.plainText();
        var cards = new ArrayList<String>();
        for (var t : registry.getTemplates().values()) {
            for (var rarity : Rarity.values()) {
                var sample = ItemInstance.createNew(UUID.randomUUID(),owner,t,rarity).issuedFor(1);
                for (var tier : Tier.values()) {
                    var item = sample.withTier(tier);
                    local.put(owner,new EquipmentLoadout(owner,1,Map.of(t.slot(),item)));
                    var state = new BlacksmithGui.SessionState();
                    state.setActiveTab(BlacksmithGui.Tab.TIER_UPGRADE);
                    gen.setLong(state,1);
                    token.set(state,"item:"+item.instanceId()+":"+item.revision()+":1");
                    var inv = Bukkit.createInventory(null,54);
                    List<String> baseline = null;
                    for (boolean pack : new boolean[]{false,true}) {
                        inv.clear();
                        render.invoke(gui,inv,owner,state,pack);
                        var action = read(ItemStack.deserializeBytes(inv.getItem(BlacksmithGui.ACTION_SLOT).serializeAsBytes()));
                        var text = action.lore().stream().map(plain::serialize).toList();
                        if (!text.getFirst().startsWith(t.displayName()+" ["+tier+"]")
                                || !plain.serialize(action.name()).equals("Nâng bậc trang bị")
                                || (baseline!=null && !baseline.equals(text)))
                            throw new AssertionError(t.templateId()+" "+tier+" "+rarity);
                        if (tier.isMax()) {
                            if (text.size()!=2 || !text.getLast().equals("Đã đạt bậc tối đa"))
                                throw new AssertionError("T7");
                        } else if (text.stream().noneMatch(x->x.contains("vàng") && x.contains("Đá "))
                                || text.stream().noneMatch(x->x.startsWith("Tỉ lệ cơ bản: "))
                                || t.slot().isWeapon()!=text.stream().anyMatch(x->x.startsWith("Sức mạnh vũ khí: ")))
                            throw new AssertionError("Upgrade details "+text);
                        baseline = text;
                    }
                    cards.add(t.templateId()+"\t"+t.displayName()+"\t"+rarity+"\t"+tier+"\t"+String.join("\t",baseline));
                }
            }
        }
        if (cards.size()!=756) throw new AssertionError("coverage "+cards.size());
        java.nio.file.Files.write(java.nio.file.Path.of("cards.tsv"),cards,java.nio.file.StandardOpenOption.CREATE_NEW);
        getLogger().info("JA PASS "+cards.size());
    }
}

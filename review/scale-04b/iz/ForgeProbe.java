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
public final class ForgeProbe extends JavaPlugin {
    @Override public void onEnable() {
        Bukkit.getScheduler().runTask(this, () -> {
            try { check(); }
            catch (Exception | AssertionError e) {
                getLogger().log(java.util.logging.Level.SEVERE, "IZ failed", e);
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
        var t = registry.requireTemplate("wpn_vanguard_greatsword");
        var owner = UUID.randomUUID();
        var sample = ItemInstance.createNew(UUID.randomUUID(),owner,t,Rarity.RARE).issuedFor(1);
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
        var render = BlacksmithGui.class.getDeclaredMethod("renderRuneTab", org.bukkit.inventory.Inventory.class,
                UUID.class, BlacksmithGui.SessionState.class, boolean.class);
        render.setAccessible(true);
        var gen = BlacksmithGui.SessionState.class.getDeclaredField("generation");
        var token = BlacksmithGui.SessionState.class.getDeclaredField("selectedToken");
        gen.setAccessible(true);
        token.setAccessible(true);
        var plain = PlainTextComponentSerializer.plainText();
        var key = new org.bukkit.NamespacedKey(core,"blacksmith_action");
        int count = 0;
        for (boolean pack: new boolean[]{false,true}) {
            for (String mode: List.of("base","unlock","repair","infuse","stale")) {
                var item = sample.withSockets(switch(mode) {
                    case "unlock" -> SocketState.EMPTY;
                    case "repair" -> new SocketState(0,1,List.of());
                    default -> new SocketState(1,0,List.of());
                });
                local.put(owner,new EquipmentLoadout(owner,1,Map.of(t.slot(),item)));
                var state = new BlacksmithGui.SessionState();
                gen.setLong(state,1);
                if (!mode.equals("base")) token.set(state,"item:"+item.instanceId()+":"
                        +(mode.equals("stale")?1:0)+":1");
                state.setSelectedRuneId("rune_diamond");
                var inv = Bukkit.createInventory(null,54);
                render.invoke(gui,inv,owner,state,pack);
                var action = read(ItemStack.deserializeBytes(inv.getItem(BlacksmithGui.ACTION_SLOT).serializeAsBytes()));
                var text = action.lore().stream().map(plain::serialize).toList();
                String title = plain.serialize(action.name());
                getLogger().info("IZ "+pack+" "+mode+" "+title+" "+text);
                String expected = switch(mode) {
                    case "unlock" -> "Mở ô rune";
                    case "repair" -> "Sửa ô rune hỏng";
                    case "infuse" -> "Khảm rune";
                    default -> "Chọn trang bị";
                };
                if (!expected.equals(title)) throw new AssertionError(mode);
                boolean base = mode.equals("base") || mode.equals("stale");
                int slot = 28;
                for (var rune : registry.getRunes().values()) {
                    var icon = ItemStack.deserializeBytes(inv.getItem(slot++).serializeAsBytes());
                    var id = icon.getPersistentDataContainer().get(key,org.bukkit.persistence.PersistentDataType.STRING);
                    var lines = read(icon).lore().stream().map(plain::serialize).toList();
                    if (!("rune:"+rune.id()).equals(id) || !lines.get(0).contains(base?"Chỉ số gốc":"Rare")
                            || lines.get(1).isBlank() || (pack != icon.getItemMeta().hasItemModel()))
                        throw new AssertionError(rune.id()+" "+lines);
                    if (rune.id().equals("rune_diamond")) {
                        if (!lines.get(1).contains(base?"CRIT +1,5%":"CRIT +1,77%")
                                || text.contains(lines.get(1))!=mode.equals("infuse"))
                            throw new AssertionError(lines.toString());
                    }
                    count++;
                }
            }
        }
        if (count!=60) throw new AssertionError("coverage");
        getLogger().info("IZ PASS "+count);
    }
}

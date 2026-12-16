package com.ashenrealms.qa;

import com.mojang.authlib.GameProfile;
import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.gui.BlacksmithGui;
import com.ashenrealms.rpg.classes.PlayerClass;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;
import org.bukkit.inventory.Inventory;
import java.util.Arrays;
import java.util.UUID;
import net.minecraft.core.NonNullList;
import net.minecraft.core.component.DataComponents;
import net.minecraft.server.level.ClientInformation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ContainerSynchronizer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import org.bukkit.Bukkit;
import org.bukkit.craftbukkit.CraftWorld;
import org.bukkit.craftbukkit.inventory.CraftContainer;
import org.bukkit.event.inventory.InventoryOpenEvent;
import org.bukkit.event.inventory.InventoryCloseEvent;
import org.bukkit.plugin.java.JavaPlugin;

/** Sandbox only. No login, player registration, world insertion or packet transmission. */
public final class GuideProbe extends JavaPlugin implements ContainerSynchronizer {
    private NonNullList<ItemStack> full;
    private int slot;
    private ItemStack changed;

    @Override public void onEnable() {
        Bukkit.getScheduler().runTask(this, () -> {
            try { check(); }
            catch (Exception | AssertionError e) {
                getLogger().log(java.util.logging.Level.SEVERE, "IQ failed", e);
            }
        });
    }

    private static void require(boolean ok, String check) {
        if (!ok) throw new AssertionError(check);
    }

    private void check() throws Exception {
        require("127.0.0.1".equals(Bukkit.getIp()) && Bukkit.getOnlinePlayers().isEmpty(), "isolation");
        var plugin = Bukkit.getPluginManager().getPlugin("AshenPanelView");
        require(plugin != null && plugin.isEnabled(), "plugin");
        for (var handlers : java.util.List.of(InventoryOpenEvent.getHandlerList(), InventoryCloseEvent.getHandlerList()))
            require(Arrays.stream(handlers.getRegisteredListeners()).anyMatch(l -> l.getPlugin() == plugin), "listener");
        var level = ((CraftWorld) Bukkit.getWorlds().getFirst()).getHandle();
        var actor = new ServerPlayer(level.getServer(), level,
                new GameProfile(UUID.randomUUID(), "GuideProbe"), ClientInformation.createDefault());
        var inv = actor.getInventory();
        require(Bukkit.getPort()==25719,"sandbox");
        var core=(AshenRPG) Bukkit.getPluginManager().getPlugin("AshenRPG");
        var smith=core.getBlacksmithGui();
        var guide=BlacksmithGui.class.getDeclaredMethod("renderEquippedItems",Inventory.class,
                UUID.class,BlacksmithGui.SessionState.class,boolean.class);
        var craft=BlacksmithGui.class.getDeclaredMethod("renderCraftTab",Inventory.class,
                BlacksmithGui.SessionState.class,boolean.class,PlayerClass.class);
        guide.setAccessible(true);
        craft.setAccessible(true);
        // Resolve the exact adapter in the loaded sandbox plugin, not a second copy.
        var factory = plugin.getClass().getClassLoader().loadClass("com.ashenrealms.panel.PanelSync")
                .getDeclaredConstructor(AbstractContainerMenu.class, int.class, ContainerSynchronizer.class);
        factory.setAccessible(true);
        for(boolean styled : new boolean[]{false,true}) {
            var panel=Bukkit.createInventory(null,54);
            var state=new BlacksmithGui.SessionState();
            var menu=new CraftContainer(panel,actor,41);
            require(menu.slots.size()==90,"size");
            for(int i=0;i<90;i++)
                require((menu.slots.get(i).container == inv) == (i >= 54),"slot mapping "+i);
            var helmet=new ItemStack(Items.IRON_HELMET);
            inv.setItem(7,helmet);
            guide.invoke(smith,panel,actor.getUUID(),state,styled);
            var sync=(ContainerSynchronizer) factory.newInstance(menu,54,this);
            menu.setSynchronizer(styled?sync:this);
            require(full.get(13).is(Items.PAPER) && !full.get(13).has(DataComponents.HIDE_TOOLTIP),"guide");
            var label=full.get(13).asBukkitCopy().getItemMeta().lore();
            var text=label.stream().map(PlainTextComponentSerializer.plainText()::serialize).toList();
            for(String suffix:java.util.List.of(""," helmet"," chestplate"," leggings"," boots"))
                require(text.stream().filter(line->line.endsWith("/ashen equip"+suffix)).count()==1,"missing "+suffix);
            require(full.get(88).is(Items.IRON_HELMET) && full.get(88).has(DataComponents.HIDE_TOOLTIP)==styled,"helmet");
            require(!helmet.has(DataComponents.HIDE_TOOLTIP),"mutation");
            panel.clear();
            craft.invoke(smith,panel,state,styled,PlayerClass.RANGER);
            menu.broadcastFullState();
            require(full.get(40).is(Items.ANVIL) && !full.get(40).has(DataComponents.HIDE_TOOLTIP),"action");
            int recipes=0;
            for(int i=0;i<54;i++) {
                if(i==40 || full.get(i).isEmpty()) continue;
                var button=full.get(i);
                require(!button.has(DataComponents.HIDE_TOOLTIP),"recipe hidden");
                var meta=button.asBukkitCopy().getItemMeta();
                require(meta.lore().stream().map(PlainTextComponentSerializer.plainText()::serialize)
                        .anyMatch(line->line.contains("vàng")),"price");
                recipes++;
            }
            require(recipes>0,"no recipes");
            require(full.get(88).has(DataComponents.HIDE_TOOLTIP)==styled,"refresh");
            menu.setSynchronizer(this);
            require(!full.get(88).has(DataComponents.HIDE_TOOLTIP),"restore");
            getLogger().info("IQ styled="+styled+" commands=5 recipes="+recipes+" action=40 restored=true");
        }
        require(Bukkit.getOnlinePlayers().isEmpty(), "unexpected login");
        getLogger().info("IQ PASS smith guide and recipes");
    }

    @Override public void sendInitialData(AbstractContainerMenu m, NonNullList<ItemStack> items, ItemStack c, int[] v) {
        full = items;
    }
    @Override public void sendSlotChange(AbstractContainerMenu m, int i, ItemStack stack) { slot = i; changed = stack; }
    @Override public void sendCarriedChange(AbstractContainerMenu m, ItemStack stack) {}
    @Override public void sendDataChange(AbstractContainerMenu m, int key, int data) {}
}

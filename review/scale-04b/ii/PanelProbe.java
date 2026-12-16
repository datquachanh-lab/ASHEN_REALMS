package com.ashenrealms.qa;

import com.mojang.authlib.GameProfile;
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
public final class PanelProbe extends JavaPlugin implements ContainerSynchronizer {
    private NonNullList<ItemStack> full;
    private int slot;
    private ItemStack changed;

    @Override public void onEnable() {
        Bukkit.getScheduler().runTask(this, () -> {
            try { check(); }
            catch (Exception | AssertionError e) {
                getLogger().log(java.util.logging.Level.SEVERE, "II failed", e);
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
                new GameProfile(UUID.randomUUID(), "PanelProbe"), ClientInformation.createDefault());
        var inv = actor.getInventory();
        var chest = Bukkit.createInventory(null, 54);
        chest.setItem(53, new org.bukkit.inventory.ItemStack(org.bukkit.Material.SPYGLASS));
        var menu = new CraftContainer(chest, actor, 41);
        require(menu.slots.size() == 90, "size");
        for (int i = 0; i < 90; i++)
            require((menu.slots.get(i).container == inv) == (i >= 54), "slot mapping " + i);
        // Resolve the exact adapter in the loaded sandbox plugin, not a second copy.
        var factory = plugin.getClass().getClassLoader().loadClass("com.ashenrealms.panel.PanelSync")
                .getDeclaredConstructor(AbstractContainerMenu.class, int.class, ContainerSynchronizer.class);
        factory.setAccessible(true);
        var sync = (ContainerSynchronizer) factory.newInstance(menu, 54, this);
        var helmet = new ItemStack(Items.IRON_HELMET);
        inv.setItem(7, helmet);
        menu.setSynchronizer(sync);
        require(full.size() == 90 && full.get(53).is(Items.SPYGLASS)
                && !full.get(53).has(DataComponents.HIDE_TOOLTIP), "recipe");
        require(full.get(88).is(Items.IRON_HELMET) && full.get(88).has(DataComponents.HIDE_TOOLTIP), "project hotbar 8");
        require(!helmet.has(DataComponents.HIDE_TOOLTIP) && inv.getItem(7) == helmet, "original");
        inv.setItem(8, new ItemStack(Items.IRON_BOOTS));
        menu.broadcastChanges();
        require(slot == 89 && changed.is(Items.IRON_BOOTS) && changed.has(DataComponents.HIDE_TOOLTIP), "delta");
        slot = -1;
        menu.broadcastChanges();
        require(slot == -1, "unexpected repeat");
        menu.setSynchronizer(this);
        require(!full.get(88).has(DataComponents.HIDE_TOOLTIP) && !full.get(89).has(DataComponents.HIDE_TOOLTIP), "restore");
        require(!inv.getItem(8).has(DataComponents.HIDE_TOOLTIP) && !helmet.has(DataComponents.HIDE_TOOLTIP), "mutation");
        require(Bukkit.getOnlinePlayers().isEmpty(), "unexpected login");
        getLogger().info("II PASS listeners=2 top=54 bottom=36 recipe=53 helmet=88 delta=89 repeated=0 restored=true");
    }

    @Override public void sendInitialData(AbstractContainerMenu m, NonNullList<ItemStack> items, ItemStack c, int[] v) {
        full = items;
    }
    @Override public void sendSlotChange(AbstractContainerMenu m, int i, ItemStack stack) { slot = i; changed = stack; }
    @Override public void sendCarriedChange(AbstractContainerMenu m, ItemStack stack) {}
    @Override public void sendDataChange(AbstractContainerMenu m, int key, int data) {}
}

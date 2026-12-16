package com.ashenrealms.panel;

import com.ashenrealms.rpg.gui.AshenGuiHolder;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.inventory.AbstractContainerMenu;
import org.bukkit.Bukkit;
import org.bukkit.craftbukkit.entity.CraftPlayer;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.inventory.InventoryCloseEvent;
import org.bukkit.event.inventory.InventoryOpenEvent;
import org.bukkit.event.player.PlayerQuitEvent;
import org.bukkit.plugin.java.JavaPlugin;

/** Optional adapter for the isolated Paper 232 sandbox. No inventory writes. */
public final class PanelView extends JavaPlugin implements Listener {
    private record View(ServerPlayer owner, AbstractContainerMenu menu) {
        void restore() {
            if (owner.containerMenu == menu) menu.setSynchronizer(owner.containerSynchronizer);
        }
    }
    private final Map<UUID, View> views = new HashMap<>();

    @Override public void onEnable() {
        if (!"127.0.0.1".equals(Bukkit.getIp()) || !"1.21.4".equals(Bukkit.getMinecraftVersion()) ||
                !Bukkit.getVersion().contains("1.21.4-232")) {
            getLogger().warning("Panel view inactive outside localhost Paper 1.21.4 build 232");
            return;
        }
        Bukkit.getPluginManager().registerEvents(this, this);
    }

    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void open(InventoryOpenEvent event) {
        if (!(event.getPlayer() instanceof CraftPlayer player)
                || !(event.getInventory().getHolder() instanceof AshenGuiHolder holder)
                || !holder.coversInventory(player)) return;
        // Paper installs its synchronizer after InventoryOpenEvent. Check the exact holder again.
        Bukkit.getScheduler().runTask(this, () -> {
            if (!current(player) || player.getOpenInventory().getTopInventory().getHolder() != holder
                    || !holder.coversInventory(player)) return;
            ServerPlayer owner = player.getHandle();
            AbstractContainerMenu menu = owner.containerMenu;
            int top = player.getOpenInventory().getTopInventory().getSize();
            if (menu == owner.inventoryMenu || menu.containerId <= 0 || top <= 0
                    || menu.slots.size() != top + 36) return;
            for (int i = 0; i < menu.slots.size(); i++) {
                if ((menu.slots.get(i).container == owner.getInventory()) != (i >= top)) return;
            }
            views.put(player.getUniqueId(), new View(owner, menu));
            menu.setSynchronizer(new PanelSync(menu, top, owner.containerSynchronizer));
        });
    }

    private static boolean current(Player p) {
        return p.isOnline() && Bukkit.getPlayer(p.getUniqueId()) == p;
    }

    @EventHandler(priority = EventPriority.MONITOR)
    public void close(InventoryCloseEvent event) {
        if (!(event.getPlayer() instanceof CraftPlayer player)) return;
        View view = views.remove(player.getUniqueId());
        if (view == null || view.owner() != player.getHandle()) return;
        view.restore();
        // A client-initiated close can discard the last update addressed to the old window.
        // Publish the live inventory view only if no new screen has replaced it.
        Bukkit.getScheduler().runTask(this, () -> {
            if (current(player) && player.getHandle() == view.owner()
                    && view.owner().containerMenu == view.owner().inventoryMenu)
                view.owner().inventoryMenu.sendAllDataToRemote();
        });
    }

    @EventHandler public void quit(PlayerQuitEvent event) {
        views.remove(event.getPlayer().getUniqueId());
    }

    @Override public void onDisable() {
        views.values().forEach(View::restore);
        views.clear();
    }
}

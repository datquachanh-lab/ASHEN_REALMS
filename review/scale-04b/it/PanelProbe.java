package com.ashenrealms.qa;

import com.ashenrealms.rpg.gui.AshenGuiHolder;
import com.ashenrealms.rpg.gui.AshenGuiHolder.GuiType;
import com.ashenrealms.rpg.gui.RoyalUi;
import com.mojang.authlib.GameProfile;
import java.util.UUID;
import net.minecraft.server.level.ClientInformation;
import net.minecraft.server.level.ServerPlayer;
import org.bukkit.Bukkit;
import org.bukkit.craftbukkit.CraftWorld;
import org.bukkit.craftbukkit.inventory.CraftContainer;
import org.bukkit.event.player.PlayerResourcePackStatusEvent.Status;
import org.bukkit.plugin.java.JavaPlugin;

/** Test-only Paper inventory views. Pack status is synthetic. Never log in or save a player. */
public final class PanelProbe extends JavaPlugin {
    @Override public void onEnable() {
        Bukkit.getScheduler().runTask(this, () -> {
            try { check(); }
            catch (Exception | AssertionError e) {
                getLogger().log(java.util.logging.Level.SEVERE, "IT failed", e);
            }
        });
    }

    private void check() throws Exception {
        if (!"127.0.0.1".equals(Bukkit.getIp()) || Bukkit.getPort()!=25719
                || !Bukkit.getOnlinePlayers().isEmpty()) throw new AssertionError("isolation");
        var level = ((CraftWorld) Bukkit.getWorlds().getFirst()).getHandle();
        var actor = new ServerPlayer(level.getServer(), level,
                new GameProfile(UUID.randomUUID(), "PanelProbe"), ClientInformation.createDefault());
        var player = actor.getBukkitEntity();
        var ctor = AshenGuiHolder.class.getDeclaredConstructor(GuiType.class, boolean.class);
        ctor.setAccessible(true);
        var field = RoyalUi.class.getDeclaredField("loaded");
        field.setAccessible(true);
        var packs = field.get(null);
        var update = packs.getClass().getDeclaredMethod("update", Object.class, UUID.class, Status.class, boolean.class);
        var reset = packs.getClass().getDeclaredMethod("reset", Object.class);
        update.setAccessible(true);
        reset.setAccessible(true);
        int checks = 0, hidden = 0;
        try {
            for (String name : new String[]{"COMPACT_PACK","PANEL_PACK","JOURNAL_PACK"}) {
                var pack = RoyalUi.class.getDeclaredField(name);
                pack.setAccessible(true);
                var id = (UUID) pack.get(null);
                for (Status status : new Status[]{Status.ACCEPTED, Status.SUCCESSFULLY_LOADED, Status.DISCARDED}) {
                    update.invoke(packs, player, id, status, true);
                    for (GuiType type : GuiType.values()) for (boolean styled : new boolean[]{false,true}) {
                        var holder = ctor.newInstance(type,styled);
                        actor.containerMenu = new CraftContainer(Bukkit.createInventory(holder,54),actor,41);
                        boolean expected = styled && (type==GuiType.PROFILE || type==GuiType.BLACKSMITH)
                                && status==Status.SUCCESSFULLY_LOADED && !name.equals("JOURNAL_PACK");
                        if (player.getOpenInventory().getTopInventory().getHolder(false)!=holder
                                || AshenGuiHolder.hasOpenPanel(player)!=expected)
                            throw new AssertionError(name+" "+status+" "+type+" "+styled);
                        checks++;
                        if (expected) hidden++;
                    }
                    actor.containerMenu = actor.inventoryMenu;
                    if (AshenGuiHolder.hasOpenPanel(player)) throw new AssertionError("close");
                    checks++;
                }
                getLogger().info("IT pack="+name+" cumulative="+checks+" covered="+hidden);
            }
        } finally {
            actor.containerMenu = actor.inventoryMenu;
            reset.invoke(packs,player);
        }
        if (hidden!=4 || !Bukkit.getOnlinePlayers().isEmpty()) throw new AssertionError("scope");
        getLogger().info("IT PASS checks="+checks+" covered="+hidden);
    }
}

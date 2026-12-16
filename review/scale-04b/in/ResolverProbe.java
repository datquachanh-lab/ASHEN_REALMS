package com.ashenrealms.qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.items.ItemRegistry;
import com.ashenrealms.rpg.items.WeaponCustody;
import com.mojang.authlib.GameProfile;
import java.util.UUID;
import java.nio.file.Path;
import net.minecraft.nbt.NbtAccounter;
import net.minecraft.nbt.NbtIo;
import net.minecraft.server.level.ClientInformation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;
import org.bukkit.Bukkit;
import org.bukkit.craftbukkit.CraftWorld;
import org.bukkit.entity.Player;
import org.bukkit.plugin.java.JavaPlugin;

/** Read an existing sandbox playerdata stack into one unregistered, transient inventory. */
public final class ResolverProbe extends JavaPlugin {
    @Override public void onEnable() {
        Bukkit.getScheduler().runTask(this, () -> {
            try { check(); }
            catch (Exception | AssertionError e) {
                getLogger().log(java.util.logging.Level.SEVERE, "IN failed", e);
            }
        });
    }

    private static void require(boolean ok, String step) {
        if (!ok) throw new AssertionError(step);
    }

    private void check() throws Exception {
        require("127.0.0.1".equals(Bukkit.getIp()) && Bukkit.getPort()==25719
                && Bukkit.getOnlinePlayers().isEmpty(),"sandbox");
        var core=(AshenRPG) Bukkit.getPluginManager().getPlugin("AshenRPG");
        var resolver=core.getClass().getClassLoader().loadClass("com.ashenrealms.rpg.listeners.PaperAssetResolver");
        var locate=resolver.getDeclaredMethod("locate",Player.class, UUID.class);
        var read=resolver.getDeclaredMethod("readEquipment",Player.class,int.class,long.class,ItemRegistry.class);
        locate.setAccessible(true);
        read.setAccessible(true);
        var id=UUID.fromString("ec4a0d69-4628-3455-9cc7-d58fe645c31c");
        var owner=UUID.fromString("cd7ef48f-5ce2-3d2a-ac2a-8f64e2f3c29b");
        var level=((CraftWorld)Bukkit.getWorlds().getFirst()).getHandle();
        var actor=new ServerPlayer(level.getServer(),level,new GameProfile(UUID.randomUUID(),"Probe"),ClientInformation.createDefault());
        Player player=actor.getBukkitEntity();
        var saved=NbtIo.readCompressed(Path.of("floor_01_valthera/playerdata/"+owner+".dat"),
                NbtAccounter.create(8L*1024*1024)).getList("Inventory",10);
        require(saved.size()==1 && saved.getCompound(0).getByte("Slot")==7,"input");
        var stack=ItemStack.parse(level.registryAccess(),saved.getCompound(0)).orElseThrow();
        var inv=actor.getInventory();
        int prev=-1;
        for (int index:new int[]{7,39,9,-1,39,7}) {
            if(prev>=0) inv.setItem(prev,ItemStack.EMPTY);
            if(index>=0) inv.setItem(index,stack);
            prev=index;
            int found=(int)locate.invoke(null,player,id);
            require(found==(index==39?-1:index),"lookup "+index);
            int slot=index==39?39:found;
            var live=(WeaponCustody)read.invoke(null,player,slot,17L,core.getItemRegistry());
            require(index<0?live==null:new WeaponCustody(owner,1,17,index,id,"armor_ashen_helmet",0).equals(live),
                    "custody "+index);
            if(index!=39) require(read.invoke(null,player,39,17L,core.getItemRegistry())==null,"empty head");
            getLogger().info("IN slot="+index+" located="+found+" proof="+(live!=null));
        }
        require(ItemStack.matches(stack,ItemStack.parse(level.registryAccess(),saved.getCompound(0)).orElseThrow()),"stack");
        require(Bukkit.getOnlinePlayers().isEmpty(),"unexpected login");
        getLogger().info("IN PASS original stack preserved");
    }
}

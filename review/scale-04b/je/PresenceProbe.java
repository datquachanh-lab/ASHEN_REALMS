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
import com.ashenrealms.rpg.listeners.PaperAssetResolver.DeliveryPresence;
import java.nio.file.Path;
import com.ashenrealms.rpg.database.GenerationFence;
import com.mojang.authlib.GameProfile;
import net.minecraft.nbt.NbtAccounter;
import net.minecraft.nbt.NbtIo;
import net.minecraft.server.level.ClientInformation;
import net.minecraft.server.level.ServerPlayer;
import org.bukkit.craftbukkit.CraftWorld;
import org.bukkit.entity.Player;

/** Unregistered inventory from a saved helmet. No player login or delivery. */
public final class PresenceProbe extends JavaPlugin {
    @Override public void onEnable() {
        Bukkit.getScheduler().runTask(this, () -> {
            try { check(); }
            catch (Exception | AssertionError e) {
                getLogger().log(java.util.logging.Level.SEVERE, "JE failed", e);
            }
        });
    }

    private void check() throws Exception {
        if (!"127.0.0.1".equals(Bukkit.getIp()) || Bukkit.getPort()!=25719
                || !Bukkit.getOnlinePlayers().isEmpty()) throw new AssertionError("isolation");
        var core=(AshenRPG) Bukkit.getPluginManager().getPlugin("AshenRPG");
        var level=((CraftWorld)Bukkit.getWorlds().getFirst()).getHandle();
        var actor=new ServerPlayer(level.getServer(),level,
                new GameProfile(UUID.fromString("cd7ef48f-5ce2-3d2a-ac2a-8f64e2f3c29b"),"PresenceProbe"),ClientInformation.createDefault());
        var saved=NbtIo.readCompressed(Path.of("saved.dat"),NbtAccounter.create(8L*1024*1024))
                .getList("Inventory",10);
        var inventory=actor.getInventory();
        for(int i=0;i<saved.size();i++) {
            var tag=saved.getCompound(i);
            int slot=tag.getByte("Slot");
            if(slot>=0 && slot<36) inventory.setItem(slot,
                    net.minecraft.world.item.ItemStack.parse(level.registryAccess(),tag).orElseThrow());
        }
        var player = actor.getBukkitEntity();
        var bag = player.getInventory();
        var original = bag.getItem(7).clone();
        actor.containerMenu = net.minecraft.world.inventory.ChestMenu.threeRows(1,actor.getInventory());
        var top = player.getOpenInventory().getTopInventory();
        var ender = player.getEnderChest();
        var owner = player.getUniqueId();
        var id = UUID.fromString("ec4a0d69-4628-3455-9cc7-d58fe645c31c");
        var template = "armor_ashen_helmet";
        var material = original.getType();
        var bytes = original.serializeAsBytes();
        var results = new LinkedHashMap<String,DeliveryPresence>();
        java.util.function.BiConsumer<String,DeliveryPresence> check = (name,expected) -> {
            var actual = PaperAssetResolver.deliveryPresence(player,owner,1,id,template,material);
            if (actual!=expected) throw new AssertionError(name+" "+actual+" != "+expected);
            results.put(name,actual);
        };
        check.accept("saved",DeliveryPresence.VERIFIED);
        if (PaperAssetResolver.deliveryPresence(player,owner,2,id,template,material)!=DeliveryPresence.AMBIGUOUS
                || PaperAssetResolver.deliveryPresence(player,owner,1,id,template,Material.DIRT)!=DeliveryPresence.AMBIGUOUS
                || PaperAssetResolver.deliveryPresence(player,UUID.randomUUID(),1,id,template,material)!=DeliveryPresence.AMBIGUOUS)
            throw new AssertionError("metadata");
        bag.setItem(8,original.clone());
        check.accept("duplicateBag",DeliveryPresence.AMBIGUOUS);
        bag.setItem(8,null);
        for (var inv : List.of(ender,top)) {
            String where = inv==ender ? "ender" : "open";
            inv.setItem(1,original.clone());
            check.accept(where+"AndBag",DeliveryPresence.AMBIGUOUS);
            bag.setItem(7,null);
            check.accept(where+"Only",DeliveryPresence.AMBIGUOUS);
            if (!Arrays.equals(bytes,inv.getItem(1).serializeAsBytes())) throw new AssertionError("modified");
            inv.setItem(1,null);
            bag.setItem(7,original.clone());
        }
        actor.containerMenu.setCarried(org.bukkit.craftbukkit.inventory.CraftItemStack.asNMSCopy(original));
        check.accept("cursorAndBag",DeliveryPresence.AMBIGUOUS);
        bag.setItem(7,null);
        check.accept("cursorOnly",DeliveryPresence.AMBIGUOUS);
        actor.containerMenu.setCarried(net.minecraft.world.item.ItemStack.EMPTY);
        check.accept("absent",DeliveryPresence.ABSENT);
        var modified = original.clone();
        modified.editMeta(meta->meta.getPersistentDataContainer().set(
                new org.bukkit.NamespacedKey(core,"protected"),org.bukkit.persistence.PersistentDataType.BYTE,(byte)1));
        bag.setItem(7,modified);
        check.accept("protected",DeliveryPresence.AMBIGUOUS);
        modified = original.clone();
        modified.editMeta(meta->meta.getPersistentDataContainer().set(
                new org.bukkit.NamespacedKey(core,"item_instance_id"),org.bukkit.persistence.PersistentDataType.STRING,
                id.toString().toUpperCase(Locale.ROOT)));
        bag.setItem(7,modified);
        check.accept("noncanonical",DeliveryPresence.AMBIGUOUS);
        bag.setItem(7,original.clone());
        check.accept("restored",DeliveryPresence.VERIFIED);
        if (!Arrays.equals(bytes,bag.getItem(7).serializeAsBytes())) throw new AssertionError("mutated");
        getLogger().info("JE PASS "+results+" wrongLife,wrongMaterial,wrongOwner=AMBIGUOUS");
    }
}

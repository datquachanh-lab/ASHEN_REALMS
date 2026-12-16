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
import java.nio.file.Path;
import com.ashenrealms.rpg.database.GenerationFence;
import com.mojang.authlib.GameProfile;
import net.minecraft.nbt.NbtAccounter;
import net.minecraft.nbt.NbtIo;
import net.minecraft.server.level.ClientInformation;
import net.minecraft.server.level.ServerPlayer;
import org.bukkit.craftbukkit.CraftWorld;
import org.bukkit.entity.Player;

/** Unregistered inventory and a read-only copy of saved SQLite. No player login or delivery. */
public final class ArmorProbe extends JavaPlugin {
    @Override public void onEnable() {
        Bukkit.getScheduler().runTask(this, () -> {
            try { check(); }
            catch (Exception | AssertionError e) {
                getLogger().log(java.util.logging.Level.SEVERE, "JB failed", e);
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
        var level=((CraftWorld)Bukkit.getWorlds().getFirst()).getHandle();
        var actor=new ServerPlayer(level.getServer(),level,
                new GameProfile(UUID.randomUUID(),"ArmorProbe"),ClientInformation.createDefault());
        var saved=NbtIo.readCompressed(Path.of("saved.dat"),NbtAccounter.create(8L*1024*1024))
                .getList("Inventory",10);
        var inventory=actor.getInventory();
        for(int i=0;i<saved.size();i++) {
            var tag=saved.getCompound(i);
            int slot=tag.getByte("Slot");
            if(slot>=0 && slot<36) inventory.setItem(slot,
                    net.minecraft.world.item.ItemStack.parse(level.registryAccess(),tag).orElseThrow());
        }
        var field=core.getWeapons().getClass().getDeclaredField("store");
        field.setAccessible(true);
        var store=(WeaponTransactions)field.get(core.getWeapons());
        var unique=PaperAssetResolver.class.getDeclaredMethod("readUnique",Player.class,int.class,long.class,ItemRegistry.class);
        unique.setAccessible(true);
        var install=GenerationFence.class.getDeclaredMethod("install",java.sql.Connection.class);
        install.setAccessible(true);
        var driver=(java.sql.Driver)Class.forName("org.sqlite.JDBC",true,core.getClass().getClassLoader())
                .getConstructor().newInstance();
        try (var c=driver.connect("jdbc:sqlite:file:saved.db?mode=ro&immutable=1",new Properties())) {
            install.invoke(null,c);
            var owner=UUID.fromString("cd7ef48f-5ce2-3d2a-ac2a-8f64e2f3c29b");
            try(var scope=GenerationFence.bind(c,owner,1)) {
                for(int slot:new int[]{7}) {
                    var live=(WeaponCustody)unique.invoke(null,actor.getBukkitEntity(),slot,1L,core.getItemRegistry());
                    if(live==null || !owner.equals(live.owner()) || live.life()!=1) throw new AssertionError("identity");
                    var item=store.owned(c,live);
                    var t=core.getItemRegistry().requireTemplate(item.templateId());
                    var stack=actor.getBukkitEntity().getInventory().getItem(slot);
                    var old=read(stack);
                    if(old.lore().size()!=2) throw new AssertionError("legacy label");
                    var data=inventory.getItem(slot).get(net.minecraft.core.component.DataComponents.CUSTOM_DATA);
                    var next=WeaponTooltip.refreshArmor(old,t,item,live,1,core.getItemRegistry()).orElseThrow();
                    stack.setData(DataComponentTypes.LORE,ItemLore.lore(next.lore()));
                    var restored=ItemStack.deserializeBytes(stack.serializeAsBytes());
                    var after=read(restored);
                    var text=after.lore().stream().map(PlainTextComponentSerializer.plainText()::serialize).toList();
                    getLogger().info("JB slot="+slot+" rev="+live.revision()+" "+text);
                    if(!after.equals(next) || !Objects.equals(data,org.bukkit.craftbukkit.inventory.CraftItemStack.asNMSCopy(restored).get(net.minecraft.core.component.DataComponents.CUSTOM_DATA))
                            || !live.equals(unique.invoke(null,actor.getBukkitEntity(),slot,1L,core.getItemRegistry()))
                            || WeaponTooltip.refreshArmor(after,t,item,live,1,core.getItemRegistry()).isPresent()
                            || live.revision()!=0 || item.tier()!=Tier.T1
                            || !live.id().toString().equals("ec4a0d69-4628-3455-9cc7-d58fe645c31c")
                            || text.stream().anyMatch(x -> x.contains("Sức mạnh vũ khí"))
                            || !text.getLast().endsWith("/ashen equip helmet")
                            || !text.contains("Độ bền RPG: 120/120")
                            || text.stream().noneMatch(x -> x.contains("VIT +3") && x.contains("DEF +5")))
                        throw new AssertionError("round trip "+slot);
                }
            }
        }
        getLogger().info("JB PASS");
    }
}

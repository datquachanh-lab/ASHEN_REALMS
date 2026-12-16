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
public final class ProfileProbe extends JavaPlugin {
    @Override public void onEnable() {
        Bukkit.getScheduler().runTask(this, () -> {
            try { check(); }
            catch (Exception | AssertionError e) {
                getLogger().log(java.util.logging.Level.SEVERE, "JI failed", e);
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
                new GameProfile(UUID.randomUUID(),"ProfileProbe"),ClientInformation.createDefault());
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
            var owner=UUID.fromString("597b8668-c570-3381-8404-90fc22d4c220");
            try(var scope=GenerationFence.bind(c,owner,1)) {
                for(int slot:new int[]{7,8}) {
                    var live=(WeaponCustody)unique.invoke(null,actor.getBukkitEntity(),slot,1L,core.getItemRegistry());
                    if(live==null || !owner.equals(live.owner()) || live.life()!=1) throw new AssertionError("identity");
                    var item=store.owned(c,live);
                    var t=core.getItemRegistry().requireTemplate(item.templateId());
                    var stack=actor.getBukkitEntity().getInventory().getItem(slot);

                    var bytes=stack.serializeAsBytes();
                    var gear=new EquipmentManager(core.getItemRegistry());
                    gear.bindGeneration(uuid->1);
                    gear.bindWeaponGate((candidate,epoch)->live.matches(candidate,epoch,1));
                    var player=com.ashenrealms.rpg.character.CharacterData.createNew(owner,"QA",
                            com.ashenrealms.rpg.race.Race.HUMAN,1,123).withIdentity(1,null);
                    player.setPlayerClass(com.ashenrealms.rpg.classes.PlayerClass.VANGUARD);
                    if (WeaponTooltip.profile(gear,owner,1,1,live).isPresent()) throw new AssertionError("unequipped");
                    gear.equip(player,EquipmentSlot.WEAPON,item);
                    var label=WeaponTooltip.profile(gear,owner,1,1,live).orElseThrow();
                    var chat=WeaponTooltip.profileLine(label);
                    var plain=PlainTextComponentSerializer.plainText();
                    var tip=plain.serialize((net.kyori.adventure.text.Component)chat.hoverEvent().value());
                    var journal=Class.forName("com.ashenrealms.rpg.gui.PlayerJournal",true,core.getClass().getClassLoader());
                    var icon=journal.getDeclaredMethod("profileWeaponIcon",EquipmentLabel.class);
                    icon.setAccessible(true);
                    var view=(ItemStack)icon.invoke(null,label);
                    var restored=ItemStack.deserializeBytes(view.serializeAsBytes());
                    var meta=restored.getItemMeta();
                    if (!read(restored).equals(label) || !meta.getPersistentDataContainer().isEmpty()
                            || restored.getType()!=Material.PAPER || !"minecraft:spyglass".equals(meta.getItemModel().toString())
                            || !tip.contains("Ashen Greatsword ["+(slot==7?"T2":"T3")+"]")
                            || !tip.contains("Sức mạnh vũ khí: "+(slot==7?"20,7":"23,76"))
                            || !tip.contains("Độ bền RPG: "+(slot==7?"140":"130")+"/140")
                            || !tip.contains("Đang trang bị") || tip.contains("/ashen equip")
                            || !Arrays.equals(bytes,stack.serializeAsBytes())) throw new AssertionError(tip);
                    gear.unequip(owner,EquipmentSlot.WEAPON);
                    if (WeaponTooltip.profile(gear,owner,1,1,live).isPresent()) throw new AssertionError("removed");
                    getLogger().info("JI slot="+slot+" rev="+live.revision()+" "+tip.replace('\n','|'));
                }
            }
        }
        getLogger().info("JI PASS");
    }
}

package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.character.*;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.stats.*;
import com.ashenrealms.rpg.gui.*;
import com.ashenrealms.rpg.items.*;
import com.ashenrealms.rpg.database.DeathDurability;
import io.papermc.paper.datacomponent.DataComponentTypes;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;
import org.bukkit.Bukkit;
import org.bukkit.entity.Player;
import org.bukkit.event.player.PlayerResourcePackStatusEvent.Status;
import org.bukkit.inventory.Inventory;
import org.bukkit.plugin.java.JavaPlugin;
import java.lang.reflect.Proxy;
import java.nio.file.Path;
import java.util.*;

public final class GearProbe extends JavaPlugin {
    static void check(boolean ok,String message){if(!ok)throw new AssertionError(message);}
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{probe();}catch(Throwable e){getLogger().log(java.util.logging.Level.SEVERE,"gear85 failed",e);}
        },35);
    }

    private void probe() throws Exception {
        check(Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_gear85","server"))
                && Bukkit.isPrimaryThread() && Bukkit.getIp().equals("127.0.0.1")
                && Bukkit.getPort()==25755 && Bukkit.getOnlinePlayers().isEmpty(),"sandbox");
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        var method=core.getClass().getClassLoader().loadClass("com.ashenrealms.rpg.gui.PlayerJournal")
                .getDeclaredMethod("gear",Player.class,CharacterData.class,GearSheet.class);
        method.setAccessible(true);
        var capture=new Inventory[1];
        Player viewer=(Player)Proxy.newProxyInstance(Player.class.getClassLoader(),new Class<?>[]{Player.class},
                (p,m,a)->{if(!m.getName().equals("openInventory")) throw new AssertionError(m);
                    capture[0]=(Inventory)a[0];return null;});
        var field=RoyalUi.class.getDeclaredField("loaded");
        field.setAccessible(true);
        var packs=field.get(null);
        var update=packs.getClass().getDeclaredMethod("update",Object.class,UUID.class,Status.class,boolean.class);
        update.setAccessible(true);
        var reset=packs.getClass().getDeclaredMethod("reset",Object.class);
        reset.setAccessible(true);
        var id=UUID.randomUUID();
        var row=CharacterData.createNew(id,"Probe",Race.HUMAN,1,123).withIdentity(1,CharacterGender.MALE);
        row.setPlayerClass(PlayerClass.VANGUARD);
        var plain=PlainTextComponentSerializer.plainText();
        int cards=0;
        try {
            for(boolean styled:new boolean[]{false,true}){
                if(styled)update.invoke(packs,viewer,RoyalUi.REGALIA_PACK,Status.SUCCESSFULLY_LOADED,true);
                check(RoyalUi.regalia(viewer)==styled,"synthetic pack state");
                for(var tier:Tier.values()){
                    var gear=new EquipmentManager(core.getItemRegistry());
                    var proofs=new EnumMap<EquipmentSlot,WeaponCustody>(EquipmentSlot.class);
                    var keys=List.of("wpn_vanguard_greatsword","armor_ashen_helmet","armor_ashen_chestplate",
                            "armor_ashen_leggings","armor_ashen_boots","acc_ashen_ring","acc_ashen_amulet");
                    for(String key:keys){
                        var t=core.getItemRegistry().requireTemplate(key);
                        var slot=t.slot();
                        var item=ItemInstance.createNew(UUID.randomUUID(),id,t,Rarity.COMMON).issuedFor(1).withTier(tier)
                                .withSockets(new SocketState(1,0,List.of("rune_ruby")));
                        gear.equip(row,slot,item);
                        proofs.put(slot,new WeaponCustody(id,1,12,slot.isWeapon()?0:DeathDurability.Armor.index(slot),
                                item.instanceId(),key,item.revision()));
                    }
                    var stats=CharacterStats.calculate(id,BaseStats.defaults(),
                            new EquipmentStatProvider(gear).getStatModifiers(row),List.of(),null);
                    var sheet=GearSheet.read(row,gear,stats,12,proofs).orElseThrow();
                    capture[0]=null;
                    method.invoke(null,viewer,row,sheet);
                    var inv=Objects.requireNonNull(capture[0]);
                    check(inv.getSize()==54 && inv.getHolder() instanceof AshenGuiHolder h &&
                            h.getGuiType()==AshenGuiHolder.GuiType.GEAR,"view");
                    check(inv.getItem(29).lore().stream().anyMatch(l->plain.serialize(l).contains("6/6")),"set");
                    int i=0;
                    for(int index:new int[]{20,13,22,31,40,24,33}){
                        var stack=inv.getItem(index);
                        String key=keys.get(i++);
                        check(stack.getPersistentDataContainer().getKeys().isEmpty(),"ownership");
                        check(!stack.hasData(DataComponentTypes.ATTRIBUTE_MODIFIERS),"attributes");
                        var lore=stack.lore().stream().map(plain::serialize).toList();
                        check(lore.stream().anyMatch(l->l.contains("RUBY Lv.1") && l.contains("STR +4"))
                                && lore.stream().anyMatch(l->l.contains("Độ bền RPG:")),"rune and durability");
                        check(plain.serialize(stack.getItemMeta().displayName()).contains("["+tier.name()+"]"),"tier");
                        var model=stack.getData(DataComponentTypes.CUSTOM_MODEL_DATA);
                        var suffix=key.startsWith("wpn_")?key.substring(4):"vanguard_"+key.substring(key.lastIndexOf('_')+1);
                        if(styled)check(model!=null && model.strings().size()==1 &&
                                model.strings().getFirst().endsWith("human_"+suffix+"_t"+tier.getValue()),"art "+key);
                        else check(model==null,"fallback");
                        cards++;
                    }
                }
            }
        }finally{reset.invoke(packs,viewer);}
        check(cards==98 && !RoyalUi.regalia(viewer),"cleanup");
        getLogger().info("gear85 complete cards=98 views=14");
    }
}

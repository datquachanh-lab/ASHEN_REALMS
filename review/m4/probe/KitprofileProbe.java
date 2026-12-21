package qa;
import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.character.*;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.stats.*;
import com.ashenrealms.rpg.items.*;
import com.ashenrealms.rpg.resources.*;
import com.ashenrealms.rpg.gui.ProfileSet;
import com.ashenrealms.rpg.world.TowerPortal;
import org.bukkit.Bukkit;
import org.bukkit.entity.Player;
import org.bukkit.inventory.Inventory;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import static qa.BossHealthProbe.check;

public final class KitprofileProbe extends JavaPlugin {
    private void verify()throws Exception {
        check(Boolean.getBoolean("qa.kitprofile")&&Bukkit.getIp().equals("127.0.0.1")&&Bukkit.getOnlinePlayers().isEmpty(),"isolation");
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        var open=core.getClass().getClassLoader().loadClass("com.ashenrealms.rpg.gui.PlayerJournal").getDeclaredMethod("profile",Player.class,CharacterData.class,CharacterStats.class,ResourceSnapshot.class,TowerPortal.Place.class,Optional.class,List.class);
        open.setAccessible(true);
        var page=open.getDeclaringClass().getDeclaredMethod("profilePage",CharacterData.class,CharacterStats.class,ResourceSnapshot.class,TowerPortal.Place.class,Optional.class,net.kyori.adventure.text.Component.class);
        var packed=core.getClass().getClassLoader().loadClass("com.ashenrealms.rpg.gui.RoyalUi").getDeclaredMethod("profile",CharacterData.class,CharacterStats.class,ResourceSnapshot.class,boolean.class,TowerPortal.Place.class);
        page.setAccessible(true);
        packed.setAccessible(true);
        var capture=new Inventory[1];
        Player viewer=(Player)java.lang.reflect.Proxy.newProxyInstance(Player.class.getClassLoader(),new Class<?>[]{Player.class},(p,m,a)->{
            if(!m.getName().equals("openInventory"))throw new AssertionError(m);
            capture[0]=(Inventory)a[0];return null;
        });
        var id=UUID.randomUUID();
        var row=CharacterData.createNew(id,"Traveler",Race.HUMAN,1,123).withIdentity(1,CharacterGender.MALE);
        row.setPlayerClass(PlayerClass.VANGUARD);
        var eq=new EquipmentManager(core.getItemRegistry());
        var pool=new ResourceSnapshot(id,Map.of(ResourceType.HP,50.),Map.of(ResourceType.HP,100.));
        var ids=List.of("armor_ashen_helmet","armor_ashen_chestplate","armor_ashen_leggings","armor_ashen_boots","acc_ashen_ring","acc_ashen_amulet");
        CharacterStats previous=null;
        for(int step=0;step<=7;step++){
            if(step>0&&step<=6){
                var t=eq.getRegistry().requireTemplate(ids.get(step-1));
                eq.equip(row,t.slot(),ItemInstance.createNew(UUID.randomUUID(),id,t,Rarity.COMMON).issuedFor(1));
            }
            if(step==7){
                var a=eq.getLoadout(id).get(EquipmentSlot.AMULET).orElseThrow();
                var broken=a.withDurability(a.durability().withDamage(a.durability().current()));
                eq.syncUpdatedItemInLoadout(id,broken);
                check(eq.getLoadout(id).get(EquipmentSlot.AMULET).orElseThrow().equals(a),"equal revision should be ignored");
                eq.syncUpdatedItemInLoadout(id,broken.withRevision(a.revision()+1));
                check(eq.getLoadout(id).get(EquipmentSlot.AMULET).orElseThrow().isBroken(),"next revision");
                getLogger().info("revision-guard rejected="+a.revision()+" accepted="+(a.revision()+1));
            }
            int count=step==7?5:step;
            var saved=eq.getLoadout(id);
            var stats=CharacterStats.calculate(id,BaseStats.defaults(),new EquipmentStatProvider(eq).getStatModifiers(row),List.of(),null);
            if(previous!=null)check(ProfileSet.lines(row,eq,previous).isEmpty(),"stale");
            previous=stats;
            var lines=ProfileSet.lines(row,eq,stats);
            capture[0]=null;
            open.invoke(null,viewer,row,stats,pool,TowerPortal.place(TowerPortal.FLOORS.getFirst()),Optional.empty(),lines);
            var item=capture[0].getItem(48);
            if(count==0)check(lines.isEmpty()&&(item==null||item.getType()!=org.bukkit.Material.CHAINMAIL_CHESTPLATE),"absent");
            else{
                check(item.getType()==org.bukkit.Material.CHAINMAIL_CHESTPLATE&&item.getItemMeta().getPersistentDataContainer().isEmpty(),"carrier");
                var plain=net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer.plainText();
                var actual=item.getItemMeta().lore().stream().map(plain::serialize).toList();
                check(actual.equals(lines)&&lines.getFirst().endsWith(count+"/6"),"lore");
                for(int n:List.of(2,4,6))check(lines.get(n/2).startsWith(n+" món "+(count>=n?"đang dùng":"chưa đủ")),"threshold");
                check(ProfileSet.summary(lines).hoverEvent()!=null,"hover");
            }
            var place=TowerPortal.place(TowerPortal.FLOORS.getFirst());
            for(boolean compact:List.of(true,false)){
                var title=Objects.requireNonNull(packed.invoke(null,row,stats,pool,compact,place));
                var panel=(Inventory)page.invoke(null,row,stats,pool,place,Optional.empty(),title);
                check(panel.isEmpty(),"pack must keep the panel empty");
            }
            check(saved.equals(eq.getLoadout(id)),"mutation");
            getLogger().info("kitprofile-row "+step+" "+count+" "+lines.size()+" "+saved.slots().size());
        }
    }
    @Override public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{verify();getLogger().info("kitprofile-verified warm="+Boolean.getBoolean("qa.warm"));}
            catch(Throwable t){t.printStackTrace();getLogger().severe("kitprofile-failed "+t);}
            finally{getLogger().info("kitprofile-finished");}
        },50);
    }
}

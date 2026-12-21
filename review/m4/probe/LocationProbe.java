package qa;

import com.ashenrealms.rpg.character.*;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.stats.*;
import com.ashenrealms.rpg.resources.*;
import com.ashenrealms.rpg.utils.MessageUtils;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.combat.SessionKey;
import net.kyori.adventure.text.*;
import org.bukkit.Bukkit;
import org.bukkit.inventory.Inventory;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import static qa.BossHealthProbe.*;

public final class LocationProbe extends JavaPlugin {
    private String decode(String text,int index){
        int start=0xe400+96*index;
        var result=new StringBuilder();
        text.chars().filter(c->c>=start && c<start+95).forEach(c->result.append((char)(32+c-start)));
        return result.toString();
    }
    private void verify()throws Exception{
        check(Boolean.getBoolean("qa.location")&&Bukkit.getIp().equals("127.0.0.1")&&Bukkit.getOnlinePlayers().isEmpty(),"isolation");
        var loader=Bukkit.getPluginManager().getPlugin("AshenRPG").getClass().getClassLoader();
        var page=loader.loadClass("com.ashenrealms.rpg.gui.PlayerJournal").getDeclaredMethod("profilePage",CharacterData.class,CharacterStats.class,ResourceSnapshot.class,TowerPortal.Place.class,Optional.class,Component.class);
        var packed=loader.loadClass("com.ashenrealms.rpg.gui.RoyalUi").getDeclaredMethod("profile",CharacterData.class,CharacterStats.class,ResourceSnapshot.class,boolean.class,TowerPortal.Place.class);
        var factory=loader.loadClass("com.ashenrealms.rpg.listeners.TowerDisplay").getDeclaredMethod("card",Life.class,CharacterData.class,String.class,int.class);
        page.setAccessible(true);packed.setAccessible(true);factory.setAccessible(true);
        var id=UUID.randomUUID();
        var row=CharacterData.createNew(id,"Traveler",Race.HUMAN,1,123).withIdentity(1,CharacterGender.MALE);
        row.setGold(53431);
        var stats=CharacterStats.calculate(id,BaseStats.defaults(),List.of(),List.of(),null);
        var pool=new ResourceSnapshot(id,Map.of(ResourceType.HP,50.),Map.of(ResourceType.HP,100.));
        var worlds=new ArrayList<>(TowerPortal.FLOORS);
        worlds.add(TowerPortal.HUB);worlds.add(TowerPortal.FINALE);
        var names=List.of("Valthera","Sylvaris","Khazrund","Drak’Gor","Noctharis","Draconis","Aetherion","Nexus","Eternal Nexus");
        for(int i=0;i<9;i++){
            String name=worlds.get(i);
            var world=Objects.requireNonNull(Bukkit.getWorld(name),name);
            var place=TowerPortal.place(world.getName());
            String floor=i<7?String.valueOf(i+1):"";
            String expected=i<7?"Tầng "+floor+" · "+names.get(i):names.get(i);
            String shortName=i<7?floor:i==7?"Nexus":"E. Nexus";
            var card=factory.invoke(null,new Life(new SessionKey(id,5),3,world.getUID()),row,world.getName(),1);
            var fields=(Map<?,?>)call(card,"values",new Class<?>[0]);
            check(expected.equals(fields.get("location"))&&floor.equals(fields.get("floor")),"directory "+name);
            var inv=(Inventory)page.invoke(null,row,stats,pool,place,Optional.empty(),null);
            var label=net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer.plainText().serialize(inv.getItem(14).getItemMeta().displayName());
            check(label.equals(expected),"inventory "+label);
            for(boolean compact:List.of(false,true)){
                var title=(TextComponent)packed.invoke(null,row,stats,pool,compact,place);
                check(shortName.equals(decode(title.content(),5))&&"53431".equals(decode(title.content(),6)),"packed "+name);
            }
            check(((TextComponent)MessageUtils.buildProfileComponents(row,stats,pool,place).get(5)).content().equals("Vị trí: "+expected+" | Gold: 53431"),"chat");
            check(row.getCurrentFloor()==1&&row.generation()==1,"mutation");
            getLogger().info("location-row world="+name+" compact="+shortName+" stored=1");
        }
        check(TowerPortal.Route.values().length==16,"routes");
        for(var r:TowerPortal.Route.values()){
            var a=r.origin;
            check(TowerPortal.route(a.world(),a.x(),a.y(),a.z())==r,"portal "+r);
        }
    }
    @Override public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{verify();getLogger().info("location-verified warm="+Boolean.getBoolean("qa.warm"));}
            catch(Throwable t){t.printStackTrace();getLogger().severe("location-failed "+t);}
            finally{getLogger().info("location-finished");}
        },50);
    }
}

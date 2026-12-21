package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.valthera.Valthera.Giver;
import org.bukkit.*;
import org.bukkit.entity.Villager;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import static qa.BossHealthProbe.*;

/** Simulated viewer coordinates. No fake client input or player inventory. */
public final class DeskProbe extends JavaPlugin {
    @SuppressWarnings("unchecked")
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.desk") && Bukkit.getIp().equals("127.0.0.1")
                        && Bukkit.getOnlinePlayers().isEmpty(),"not isolated");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                var givers=field(field(field(core.getCombat(),"skills"),"valthera"),"givers");
                var active=(Map<Giver,Villager>)field(givers,"active");
                var world=Objects.requireNonNull(Bukkit.getWorld(TowerPortal.HUB));
                List<Location> viewers=new ArrayList<>();
                for(int[] pos:new int[][]{{0,-10},{22,-8},{0,24},{0,-30},{0,38}}){
                    var site=new Location(world,pos[0],100,pos[1]);
                    site.getChunk().load();
                    viewers.add(site);
                    var feet=site.getBlock();
                    var support=world.getBlockAt(pos[0],99,pos[1]);
                    if(support.getType().isAir())support.setType(Material.STONE,false);
                    check(feet.getType().isAir() && support.getType().isOccluding(),"platform "+site);
                }
                var sig=new Class<?>[]{World.class,List.class};
                check(active.isEmpty(),"before");
                call(givers,"refresh",sig,world,viewers);
                check(active.size()==5,"count "+active.size());
                var snapshot=Map.copyOf(active);
                call(givers,"refresh",sig,world,viewers);
                check(active.equals(snapshot),"duplicate refresh");
                for(var e:snapshot.entrySet()){
                    var npc=e.getValue();
                    check(npc.isValid() && npc.getWorld()==world && !npc.isPersistent() && !npc.hasAI()
                            && npc.isInvulnerable() && npc.hasMetadata("NPC") && npc.customName()!=null,"invalid npc");
                    check(npc.getLocation().getBlockX()==e.getKey().x() && npc.getLocation().getBlockZ()==e.getKey().z()
                            && npc.getLocation().getBlockY()==100,"wrong site");
                    getLogger().info("desk-id="+e.getKey().id()+" entity="+npc.getUniqueId()+" x="+e.getKey().x()+" z="+e.getKey().z());
                }
                call(givers,"refresh",sig,world,List.of(new Location(world,200,100,200)));
                check(active.isEmpty() && snapshot.values().stream().noneMatch(Villager::isValid),"remove");
                getLogger().info("desk-verified warm="+Boolean.getBoolean("qa.warm")+" npcs=5 removed=5");
            }catch(Throwable e){getLogger().log(java.util.logging.Level.SEVERE,"desk-failed",e);}
            finally{getLogger().info("desk-finished");}
        },60);
    }
}

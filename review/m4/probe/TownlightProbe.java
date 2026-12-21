package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.gui.*;
import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.ValtheraJournal;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import static qa.BossHealthProbe.*;

public final class TownlightProbe extends JavaPlugin {
    public void onEnable(){Bukkit.getScheduler().runTaskLater(this,()->{
        try{
            check(Boolean.getBoolean("qa.townlight") && Bukkit.getOnlinePlayers().isEmpty() && Bukkit.getIp().equals("127.0.0.1"),"sandbox");
            var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
            var adapter=field(field(core.getCombat(),"skills"),"valthera");
            var guides=(Map<?,?>)field(adapter,"guides");
            int count=0;
            for(String world:TowerPortal.FLOORS){
                var guide=(HuntDirectory)guides.get(world);
                var atlas=(HuntingAtlas.Floor)field(guide,"atlas");
                var entry=new ValtheraJournal.Visit(0,null,Map.of(),0,0,atlas.minLevel(),50,false);
                for(int i=0;i<6;i++){
                    var at=atlas.waypoint(i).orElseThrow();
                    double x=at.x()+.5,z=at.z()+.5;
                    var inv=guide.create(x,z,core.getItemRegistry(),atlas.low(i),0);
                    check(inv.getSize()==45 && inv.getHolder() instanceof AshenGuiHolder h && h.hunt()==guide,"holder");
                    var lamp=inv.getItem(40);
                    check(guide.pointsTo(40)&&lamp!=null&&lamp.getType()==Material.LANTERN,"lamp");
                    var meta=lamp.getItemMeta();
                    check(meta.getDisplayName().contains("Về thành")&&meta.getLore().size()==3
                            && meta.getLore().getFirst().contains("X "+atlas.city().x()+"  Z "+atlas.city().z()),"lore");
                    check(inv.getItem(22).getType()==Material.COMPASS && inv.getItem(31).getType()==Material.NETHER_STAR,"other destinations");
                    var t=guide.route(1,40,atlas.low(i),x,z);
                    check(t!=null && t.destination().equals("trung tâm thành") && t.matches(guide,1) && !t.matches(guide,2),"trail");
                    var walk=guide.townRoute(entry,x,z);
                    check(walk.size()==2 && walk.getFirst().contains("/ashen hunt") && walk.getLast().contains("Nhận nhiệm vụ"),"route");
                    getLogger().info("townlight-row "+world+" "+(i+1)+" "+at.x()+" "+at.z()+" "+atlas.city().x()+" "+atlas.city().z()+" "+walk.getLast());
                    count++;
                }
            }
            check(count==42,"total");
            getLogger().info("townlight-verified warm="+Boolean.getBoolean("qa.warm")+" menus="+count);
        }catch(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"townlight-failed",t);}
        finally{getLogger().info("townlight-finished");}
    },50);}
}

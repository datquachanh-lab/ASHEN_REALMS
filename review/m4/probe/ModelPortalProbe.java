package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.valthera.ValtheraHost;
import com.ashenrealms.rpg.world.valthera.Valthera.Point;
import com.ashenrealms.rpg.world.valthera.ValtheraLairs.Viewer;
import org.bukkit.*;
import org.bukkit.entity.*;
import org.bukkit.event.entity.EntityPortalEvent;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import static qa.BossHealthProbe.*;

/** Dispatch portal events explicitly, then request a real teleport across two sandbox worlds. */
public final class ModelPortalProbe extends JavaPlugin {
    @Override public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try { run(); }
            catch(Throwable error){getLogger().log(java.util.logging.Level.SEVERE,"mportal-failed",error);}
            finally{getLogger().info("mportal-finished");}
        },50L);
    }
    private void run() throws Exception{
        check(Boolean.getBoolean("qa.mportal") && Bukkit.getIp().equals("127.0.0.1") && Bukkit.getOnlinePlayers().isEmpty()
            && new java.io.File("floor_02_sylvaris/level.dat").isFile(),"sandbox only");
        World one=Bukkit.getWorld("floor_01_valthera");
        World two=Bukkit.createWorld(new WorldCreator("floor_02_sylvaris").type(WorldType.FLAT).generateStructures(false));
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        var adapter=field(field(core.getCombat(),"skills"),"valthera");
        for(World world:List.of(one,two)){
            check(world.getWorldType()==WorldType.FLAT && world.getDifficulty()==Difficulty.NORMAL,"world");
            World other=world==one?two:one;
            Point p=world==one?new Point(-10,10):new Point(230,-220);
            for(int x=((int)p.x()-49)>>4;x<=((int)p.x()+49)>>4;x++)
                for(int z=((int)p.z()-49)>>4;z<=((int)p.z()+49)>>4;z++)world.addPluginChunkTicket(x,z,this);
            var live=(Map<?,?>)field(adapter,"hosts");
            check(live.isEmpty(),"empty");
            for(int i=0;i<100 && live.isEmpty();i++)
                call(adapter,"spawnHunts",new Class[]{World.class,List.class},world,List.of(new Viewer(p,66,true)));
            check(live.size()==1,"spawn");
            UUID id=(UUID)live.keySet().iterator().next();
            Husk h=(Husk)world.getEntity(id);
            var visuals=Bukkit.getServicesManager().load(ValtheraHost.Visuals.class);
            var binding=((Map<?,?>)field(visuals,"tracked")).get(id);
            String model=(String)field(binding,"model");
            check(ValtheraHost.owns(h,model) && field(binding,"tracker")!=null,"initial model");
            Location there=new Location(other,0.5,66,0.5);
            there.getChunk().load();
            check(!new EntityPortalEvent(h,h.getLocation(),there).callEvent(),"cross portal");
            check(new EntityPortalEvent(h,h.getLocation(),h.getLocation().add(1,0,0)).callEvent(),"local");
            var plain=world.spawn(h.getLocation(),Husk.class);
            try{
                check(new EntityPortalEvent(plain,plain.getLocation(),there).callEvent(),"vanilla portal");
            }finally{plain.remove();}
            boolean moved=h.teleport(there);
            getLogger().info("mportal-check="+world.getName()+" model="+model+" id="+id+
                " portalCancelled=true localAllowed=true vanillaAllowed=true moved="+moved);
            check(!moved && world.getEntity(id)==h && other.getEntity(id)==null && ValtheraHost.owns(h,model),"transfer");
            call(adapter,"retire",new Class[]{Mob.class},h);
            world.removePluginChunkTickets(this);
        }
        getLogger().info("mportal-verified");
    }
}

package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.Valthera.Point;
import org.bukkit.*;
import org.bukkit.entity.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import static qa.BossHealthProbe.*;

/** Passive test bodies only. Never move a real player. */
public final class RallyProbe extends JavaPlugin {
    @Override public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.rally") && Bukkit.getIp().equals("127.0.0.1")
                        && Bukkit.getOnlinePlayers().isEmpty(),"isolation");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                var adapter=field(field(core.getCombat(),"skills"),"valthera");
                for(var f:((FrontierRoute)field(adapter,"route")).floors())
                    verify(f,((Map<?,?>)field(adapter,"frontierArenas")).get(f.worldName()));
                getLogger().info("rally-verified");
            }catch(Throwable e){getLogger().log(java.util.logging.Level.SEVERE,"rally-failed",e);}
            finally{getLogger().info("rally-finished");}
        },60);
    }
    private void verify(Frontier f,Object arena)throws Exception{
        check(new java.io.File(f.worldName()+"/level.dat").isFile(),"sandbox only");
        var w=Bukkit.createWorld(new WorldCreator(f.worldName()).type(WorldType.FLAT).generateStructures(false));
        check(w!=null && w.getWorldType()==WorldType.FLAT && w.getDifficulty()==Difficulty.NORMAL,"isolated");
        var center=f.arena();
        var r=f.rally();
        int radius=f.book().require(f.worldName(),f.guardian().id()).clearance().radius();
        List<Husk> group=new ArrayList<>();
        try{
            for(int x=-radius;x<=radius;x++)for(int z=r.z()-4;z<=center.z()+radius;z++){
                w.addPluginChunkTicket(x>>4,z>>4,this);
                var support=w.getBlockAt(x,center.y()-1,z);
                check(support.getType().isAir() || support.getType()==Material.GRASS_BLOCK,"clear floor");
                support.setType(Material.STONE,false);
            }
            var args=new Class[]{World.class,int.class};
            var centerLoc=new Location(w,.5,center.y(),center.z()+.5);
            for(int i=-2;i<=2;i++){
                var h=w.spawn(centerLoc.clone().add(i*1.5,0,0),Husk.class,v->{
                    v.setAI(false);v.setPersistent(false);v.setGravity(false);v.setInvulnerable(true);
                });
                group.add(h);
            }
            if(radius>=27)check(call(arena,"site",args,w,0)==null,"occupied center");
            for(int i=0;i<group.size();i++){
                var spot=new Location(w,(i-2)*1.5+.5,r.y(),r.z()+.5);
                check(f.atRally(new Point(spot.getX(),spot.getZ())) &&
                        (Boolean)call(arena,"inside",new Class[]{Location.class},spot),"registration");
                check(group.get(i).teleport(spot),"move");
            }
            var loc=(Location)call(arena,"site",args,w,0);
            check(loc!=null && loc.distanceSquared(centerLoc)==0,"center available");
            var boss=(Husk)call(arena,"spawn",new Class[]{Location.class,Valthera.Mob.class},loc,f.guardian());
            check(boss.isValid() && ValtheraHost.owns(boss,f.guardian().id()),"model");
            check(group.stream().allMatch(h->h.isValid() && h.getLocation().distance(loc)>radius+1),"group safe");
            getLogger().info("rally-site="+f.worldName()+" z="+r.z()+" radius="+radius+" group=5 boss="+f.guardian().id()+" uuid="+boss.getUniqueId());
        }finally{
            for(var h:group)h.remove();
            call(arena,"reset",new Class[]{});
            w.removePluginChunkTickets(this);
        }
    }
}

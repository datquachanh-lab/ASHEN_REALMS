package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.Valthera.Point;
import com.ashenrealms.rpg.world.valthera.ValtheraLairs.Viewer;
import org.bukkit.*;
import org.bukkit.entity.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import static qa.BossHealthProbe.*;

public final class WorldcapProbe extends JavaPlugin {
    private Object adapter;
    private Map<?,?> live;
    private int count(World w){return (Integer)call(adapter,"worldCount",new Class[]{World.class},w);}
    private void slab(World w,int x,int z,int radius,int y){
        for(int a=(x-radius)>>4;a<=(x+radius)>>4;a++)for(int b=(z-radius)>>4;b<=(z+radius)>>4;b++)
            w.addPluginChunkTicket(a,b,this);
        for(int a=x-radius;a<=x+radius;a++)for(int b=z-radius;b<=z+radius;b++)
            w.getBlockAt(a,y,b).setType(Material.STONE,false);
    }
    private void hunt(World w,Point p,int feet,int n){
        for(int i=0;i<n;i++)
            call(adapter,"spawnHunts",new Class[]{World.class,List.class},w,List.of(new Viewer(p,feet,true)));
    }
    private void clear(World w){
        for(Object id:List.copyOf(live.keySet())){
            var e=w.getEntity((UUID)id);
            if(e!=null)call(adapter,"retire",new Class[]{Mob.class},e);
        }
    }
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.worldcap") && Bukkit.getIp().equals("127.0.0.1")
                    && Bukkit.getOnlinePlayers().isEmpty(),"sandbox");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                adapter=field(field(core.getCombat(),"skills"),"valthera");
                live=(Map<?,?>)field(adapter,"hosts");
                check(live.isEmpty(),"empty start");
                var one=Bukkit.getWorld(TowerPortal.FLOORS.getFirst());
                var two=Bukkit.getWorld(TowerPortal.FLOORS.get(1));
                var origin=new Point(-10,0);
                var other=new Point(230,-220);
                var rules=(Valthera)field(adapter,"rules");
                slab(one,-10,0,48,99);
                slab(one,-10,0,48,116);
                slab(two,230,-220,48,99);
                hunt(one,origin,80,32);
                check(live.isEmpty(),"out of height range");
                hunt(one,origin,100,128);
                check(count(one)==6,"local cap "+count(one));
                for(Object id:live.keySet()){
                    var at=one.getEntity((UUID)id).getLocation();
                    var p=new Point(at.getX(),at.getZ());
                    check(at.getBlockY()==100 && rules.zone(p)==rules.zone(origin)
                        && origin.distance(p)>=18 && origin.distance(p)<=44,"height or habitat");
                }
                getLogger().info("worldcap-roof=117 feet=100 local=6 distant=0");
                clear(one);
                slab(one,-46,-127,40,99);
                var mob=rules.registry().get("valthera_ash_boar");
                for(int i=0;i<120;i++){
                    var at=new Location(one,-79.5+6*(i%12),100,-154.5+6*(i/12));
                    call(adapter,"spawnHost",new Class[]{Location.class,Valthera.Mob.class,int.class},at,mob,0);
                    check(count(one)==i+1,"fixture "+i);
                }
                hunt(one,origin,100,32);
                check(count(one)==120 && count(two)==0,"world cap");
                hunt(two,other,100,128);
                check(count(two)==6 && count(one)==120,"foreign quota");
                getLogger().info("worldcap-full=120 second=6");
                clear(one);
                hunt(one,origin,100,128);
                check(count(one)==6 && count(two)==6,"capacity restored");
                clear(one);
                clear(two);
                check(live.isEmpty(),"retire");
                one.removePluginChunkTickets(this);two.removePluginChunkTickets(this);
                getLogger().info("worldcap-verified warm="+Boolean.getBoolean("qa.warm"));
            }catch(Throwable e){getLogger().log(java.util.logging.Level.SEVERE,"worldcap-failed",e);}
            finally{getLogger().info("worldcap-finished");}
        },50);
    }
}

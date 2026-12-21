package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.HuntingAtlas.Site;
import com.ashenrealms.rpg.world.valthera.*;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import java.util.function.Predicate;
import static qa.BossHealthProbe.*;

public final class GroundProbe extends JavaPlugin {
    private static Location at(World w,Site s){return new Location(w,s.x()+.5,76,s.z()+.5);}
    private static boolean allowed(Object adapter,Location from,Location to){
        return (boolean)call(adapter,"inField",new Class[]{Location.class,Location.class},from,to);
    }
    private void edge(Object adapter,String key,Location in,Location out,World other,Predicate<Location> matches){
        check(matches.test(in)&&!matches.test(out),"bad interval "+key);
        for(int i=0;i<16;i++){
            var mid=in.clone().add(out).multiply(.5);
            if(matches.test(mid))in=mid;else out=mid;
        }
        check(in.distance(out)>0 && in.distance(out)<.01,"edge");
        var foreign=in.clone();
        foreign.setWorld(other);
        check(!allowed(adapter,in,foreign)&&!allowed(adapter,foreign,in),"world");
        check(allowed(adapter,in.clone().add(0,32,0),in)&&!allowed(adapter,in.clone().add(0,32.01,0),in),"radius");
        check(!allowed(adapter,in,out)&&!allowed(adapter,out,in),"outside "+key);
        getLogger().info("ground-case "+key+" "+in.getX()+" "+in.getZ()+" "+out.getX()+" "+out.getZ());
    }
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.ground")&&Bukkit.getOnlinePlayers().isEmpty()&&Bukkit.getIp().equals("127.0.0.1"),"sandbox");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                var a=field(field(core.getCombat(),"skills"),"valthera");
                boolean active=(boolean)field(a,"activeShare");
                check(active==Boolean.getBoolean("qa.warm"),"wrong mode");
                for(int f=1;f<=7;f++){
                    var w=Objects.requireNonNull(Bukkit.getWorld(TowerPortal.FLOORS.get(f-1)));
                    var other=Objects.requireNonNull(Bukkit.getWorld(TowerPortal.FLOORS.get(f%7)));
                    var u=(UpperHunts)call(a,"upper",new Class[]{World.class},w);
                    var map=f==1?((Valthera)field(a,"rules")).atlas():u.atlas();
                    check(map.terrainV4()&&map.territories().size()==4,"layout");
                    for(int i=0;i<6;i++){
                        var zone=map.zones().get(i);
                        var gate=at(w,map.gate(i));
                        check(!allowed(a,gate,gate),"gate");
                        edge(a,f+" F"+(i+1),at(w,map.waypoint(i).orElseThrow()),gate,other,
                            loc->map.zone(loc.getX(),loc.getZ())==zone);
                    }
                    int b=0;
                    for(var den:map.territories()){
                        var center=at(w,den.center());
                        edge(a,f+" B"+(++b),center,center.clone().add(3*den.radius()+1,0,0),other,
                            loc->map.territory(loc.getX(),loc.getZ())==den);
                    }
                }
                getLogger().info("ground-verified active="+active);
            }catch(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"ground-failed",t);}
            getLogger().info("ground-finished");
        },50);
    }
}

package qa;
import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.gui.HuntDirectory;
import com.ashenrealms.rpg.world.*;
import java.util.*;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import static qa.BossHealthProbe.*;

/** Uses the server's installed guide. All coordinates and motion samples are synthetic. */
public final class FieldexitProbe extends JavaPlugin {
    private int floor,walks;
    private static final Class<?>[] SAMPLE={int.class,double.class,double.class,double.class};
    public void onEnable(){Bukkit.getScheduler().runTaskLater(this,this::verify,50);}
    private void walk(HuntDirectory guide,HuntingAtlas.Floor atlas,String source,int x0,int z0,double step)throws Exception{
        double x=x0+.5,z=z0+.5;
        String world=TowerPortal.FLOORS.get(floor);
        var gate=Arrays.stream(TowerPortal.Route.values()).filter(r->r.origin.world().equals(world)
                && r.destinationFloor()==0).findFirst().orElseThrow().origin;
        var trail=guide.route(1,40,atlas.minLevel(),x,z);
        check(trail!=null&&trail.matches(guide,1)&&!trail.matches(guide,2),world+" "+source);
        var follow=field(trail,"walk");
        int tick=0;
        for(;;tick+=10){
            check(tick<20000,"loop "+world+" "+source+" "+step);
            String state=call(follow,"sample",SAMPLE,tick,x,atlas.city().y()*1d,z).toString();
            if(state.equals("ARRIVED"))break;
            check(state.equals("WALK"),state+" "+world+" "+source);
            var dest=(HuntingAtlas.Site)field(field(follow,"target"),"site");
            double dx=dest.x()+.5-x,dz=dest.z()+.5-z,k=Math.min(1,step/Math.hypot(dx,dz));
            for(int n=1;n<=10;n++)
                check(!gate.inside(world,(int)Math.floor(x+dx*k*n/10),gate.y(),(int)Math.floor(z+dz*k*n/10)),"portal");
            x+=dx*k;z+=dz*k;
        }
        check(Math.hypot(atlas.city().x()+.5-x,atlas.city().z()+.5-z)<=1.5,"arrival");
        getLogger().info("fieldexit-row "+world+" "+source+" "+x0+" "+z0+" "+step+" "+tick+" "+atlas.city().x()+" "+atlas.city().z());
        walks++;
    }
    private void verify(){
        try{
            check(Boolean.getBoolean("qa.fieldexit")&&Bukkit.getOnlinePlayers().isEmpty()&&Bukkit.getIp().equals("127.0.0.1"),"sandbox");
            var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
            var adapter=field(field(core.getCombat(),"skills"),"valthera");
            var guide=(HuntDirectory)((Map<?,?>)field(adapter,"guides")).get(TowerPortal.FLOORS.get(floor));
            var atlas=(HuntingAtlas.Floor)field(guide,"atlas");
            var paths=(Map<?,?>)field(guide,"arenaRoads");
            for(var area:atlas.territories()){
                var center=area.center();
                var stand=(HuntingAtlas.Site)field(paths.get(area.mob()),"gate");
                var menu=guide.create(stand.x()+.5,stand.z()+.5,core.getItemRegistry(),atlas.minLevel(),0);
                var lamp=menu.getItem(40);
                check(lamp.getType()==Material.LANTERN&&lamp.getItemMeta().getLore().get(1).contains("lối ra sân"),"lamp");
                check(guide.route(1,40,1,2*center.x()-stand.x()+.5,2*center.z()-stand.z()+.5)==null,"far side");
                for(double step:new double[]{1.0,2.1,2.8}){
                    walk(guide,atlas,"boss-"+area.mob(),center.x(),center.z(),step);
                    walk(guide,atlas,"pad-"+area.mob(),stand.x(),stand.z(),step);
                }
            }
            for(int i=0;i<6;i++){
                var center=atlas.waypoint(i).orElseThrow();
                for(int sign:new int[]{-1,1}){
                    int x=center.x()+sign*20,z=center.z();
                    check(atlas.zone(x+.5,z+.5)==atlas.zones().get(i),"field "+floor+"/"+i);
                    walk(guide,atlas,"field-"+(i+1),x,z,2.1);
                }
            }
            if(++floor<7){Bukkit.getScheduler().runTaskLater(this,this::verify,3);return;}
            check(walks==252,"total");
            getLogger().info("fieldexit-verified warm="+Boolean.getBoolean("qa.warm")+" walks="+walks);
        }catch(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"fieldexit-failed",t);}
        getLogger().info("fieldexit-finished");
    }
}

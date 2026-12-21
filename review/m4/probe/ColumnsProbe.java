package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.Valthera.Point;
import com.ashenrealms.rpg.world.valthera.ValtheraLairs.Viewer;
import org.bukkit.*;
import org.bukkit.block.Block;
import org.bukkit.entity.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import java.util.function.Predicate;
import java.util.random.RandomGenerator;
import static qa.BossHealthProbe.*;

public final class ColumnsProbe extends JavaPlugin {
    private int cursor;
    private static final class Bearings extends Random {
        final List<Double> angles;
        int draws;
        Bearings(List<Double> angles){this.angles=angles;}
        @Override public double nextDouble(double bound){return angles.get(draws++);}
        @Override public double nextDouble(double min,double max){return 400;}
    }
    static void base(World w,int x,int z,Material material,List<Block> touched){
        var b=w.getBlockAt(x,119,z);
        check(b.getType().isAir(),"empty pad");
        touched.add(b);
        b.setType(material,false);
    }
    public void onEnable(){
        Bukkit.getScheduler().runTaskTimer(this,task->{
            try{
                check(Boolean.getBoolean("qa.columns")&&Bukkit.getOnlinePlayers().isEmpty()&&Bukkit.getIp().equals("127.0.0.1"),"sandbox");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                var a=field(field(core.getCombat(),"skills"),"valthera");
                var hosts=(Map<?,?>)field(a,"hosts");
                int f=cursor/6+1,i=cursor%6;
                var w=Objects.requireNonNull(Bukkit.getWorld(TowerPortal.FLOORS.get(f-1)));
                var atlas=f==1?((Valthera)field(a,"rules")).atlas():((UpperHunts)call(a,"upper",new Class[]{World.class},w)).atlas();
                check(atlas.terrainV4()&&w.getWorldType()==WorldType.FLAT&&hosts.isEmpty(),"preset");
                var s=atlas.waypoint(i).orElseThrow();
                var origin=new Point(s.x()+.5,s.z()+.5);
                var viewers=List.of(new Viewer(origin,120,true));
                var touched=new ArrayList<Block>();
                try{
                    var points=new ArrayList<Point>();
                    var angles=new ArrayList<Double>();
                    for(int j=0;j<32&&points.size()<4;j++){
                        double angle=j*Math.PI/16;
                        var p=new Point(Math.floor(origin.x()+20*Math.cos(angle))+.5,Math.floor(origin.z()+20*Math.sin(angle))+.5);
                        if(atlas.zone(p.x(),p.z())!=atlas.zones().get(i)||points.stream().anyMatch(v->v.distance(p)<7))continue;
                        angles.add(angle);points.add(p);
                    }
                    check(points.size()==4,"positions "+cursor);
                    Collections.reverse(points);Collections.reverse(angles);
                    for(var p:points)w.addPluginChunkTicket(((int)Math.floor(p.x()))>>4,((int)Math.floor(p.z()))>>4,this);
                    var magma=points.get(1);
                    base(w,(int)Math.floor(magma.x()),(int)Math.floor(magma.z()),Material.MAGMA_BLOCK,touched);
                    var low=points.get(2);
                    base(w,(int)Math.floor(low.x()),(int)Math.floor(low.z()),Material.STONE,touched);
                    var ceiling=w.getBlockAt((int)Math.floor(low.x()),121,(int)Math.floor(low.z()));
                    check(ceiling.getType().isAir(),"ceiling");touched.add(ceiling);ceiling.setType(Material.STONE,false);
                    for(int x=s.x()+16;x<=s.x()+24;x++)for(int z=s.z()-4;z<=s.z()+4;z++)base(w,x,z,Material.STONE,touched);
                    var loop=a.getClass().getDeclaredMethod("huntColumns",Point.class,int.class,int.class,RandomGenerator.class,Predicate.class);
                    loop.setAccessible(true);
                    var draw=new Bearings(angles);
                    Predicate<Point> probe=p->{
                        check(p.equals(points.get(draw.draws-1)),"point mismatch");
                        return (boolean)call(a,"rollHunt",new Class[]{World.class,Point.class,Point.class,List.class},w,origin,p,viewers);
                    };
                    loop.invoke(null,origin,18,44,draw,probe);
                    check(draw.draws==4&&hosts.size()==1,"retry "+cursor);
                    var entity=(Husk)w.getEntity((UUID)hosts.keySet().iterator().next());
                    var at=entity.getLocation();
                    check(at.getBlockY()==120&&at.getBlockX()==s.x()+20&&at.getBlockZ()==s.z(),"wrong site");
                    var zone=atlas.zones().get(i);
                    check(zone.normal().stream().anyMatch(id->ValtheraHost.owns(entity,id))||ValtheraHost.owns(entity,zone.elite()),"alien");
                    call(a,"retire",new Class[]{Mob.class},entity);
                    getLogger().info("columns-site "+f+" "+(i+1)+" attempts="+draw.draws);
                }finally{
                    touched.forEach(b->b.setType(Material.AIR,false));
                    w.removePluginChunkTickets(this);
                }
                if(cursor==0)crowd(a,w,hosts,origin,atlas);
                if(++cursor<42)return;
                getLogger().info("columns-verified warm="+Boolean.getBoolean("qa.warm"));
            }catch(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"columns-failed",t);}
            task.cancel();getLogger().info("columns-finished");
        },50,3);
    }
    void crowd(Object a,World w,Map<?,?> hosts,Point origin,HuntingAtlas.Floor atlas){
        var blocks=new ArrayList<Block>();
        try{
            int x=(int)Math.floor(origin.x()),z=(int)Math.floor(origin.z());
            for(int dx=-48;dx<=48;dx++)for(int dz=-48;dz<=48;dz++)
                base(w,x+dx,z+dz,Material.STONE,blocks);
            var viewers=List.of(new Viewer(origin,120,true),new Viewer(new Point(origin.x()+1,origin.z()),120,true),
                new Viewer(new Point(origin.x(),origin.z()+1),120,false));
            for(int k=0;k<128;k++){
                int n=hosts.size();
                call(a,"spawnHunts",new Class[]{World.class,List.class},w,viewers);
                check(hosts.size()-n<=1,"double spawn");
                for(Object id:hosts.keySet()){
                    var at=w.getEntity((UUID)id).getLocation();
                    var pos=new Point(at.getX(),at.getZ());
                    check(viewers.stream().allMatch(v->v.point().distance(pos)>=18)&&viewers.stream().anyMatch(v->v.admitted()&&v.point().distance(pos)<=44),"radius");
                    check(atlas.zone(pos.x(),pos.z())==atlas.zone(origin.x(),origin.z()),"edge");
                    check(viewers.stream().allMatch(v->hosts.keySet().stream().filter(key->{
                        var loc=w.getEntity((UUID)key).getLocation();
                        return v.point().distance(new Point(loc.getX(),loc.getZ()))<=44;
                    }).count()<=6),"local cap");
                }
            }
            check(hosts.size()>=6,"saturation");
            getLogger().info("columns-crowd calls=128 hosts="+hosts.size());
        }finally{
            for(Object id:List.copyOf(hosts.keySet()))call(a,"retire",new Class[]{Mob.class},w.getEntity((UUID)id));
            blocks.forEach(b->b.setType(Material.AIR,false));
        }
    }
}

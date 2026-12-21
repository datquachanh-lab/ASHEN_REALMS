package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.Valthera.Point;
import com.ashenrealms.rpg.world.HuntingAtlas.Site;
import org.bukkit.*;
import org.bukkit.block.Block;
import org.bukkit.entity.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import static qa.BossHealthProbe.*;

public final class FieldProbe extends JavaPlugin {
    private int index;
    private static Point point(Location p){return new Point(p.getX(),p.getZ());}
    private static Location site(World w,Site s){return new Location(w,s.x()+.5,76,s.z()+.5);}
    private static Player observer(Location loc){
        return (Player)java.lang.reflect.Proxy.newProxyInstance(Player.class.getClassLoader(),new Class[]{Player.class},
            (p,m,args)->switch(m.getName()){
                case "getWorld"->loc.getWorld();
                case "getLocation"->loc.clone();
                case "getScoreboardTags"->Set.of();
                default->throw new UnsupportedOperationException(m.getName());
            });
    }
    private static boolean denied(Object adapter,Mob entity,Location p){
        return (boolean)call(adapter,"arenaDenied",new Class[]{Player.class,Entity.class},observer(p),entity);
    }
    private static boolean outside(Object ai,Location p){
        return (boolean)call(ai,"outsideHomeArea",new Class[]{Location.class},p);
    }
    private void inspect()throws Exception{
        World w=Bukkit.getWorld("floor_01_valthera");
        check(Boolean.getBoolean("qa.field")&&Bukkit.getOnlinePlayers().isEmpty()&&Bukkit.getIp().equals("127.0.0.1")
            &&w!=null&&w.getWorldType()==WorldType.FLAT,"sandbox");
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        Object adapter=field(field(core.getCombat(),"skills"),"valthera");
        var hosts=(Map<?,?>)field(adapter,"hosts");
        var rules=(Valthera)field(adapter,"rules");
        var atlas=rules.atlas();
        check(atlas.terrainV4()&&hosts.isEmpty(),"empty V4");
        int i=index/5,k=index%5;
        var zone=atlas.zones().get(i);
        String id=k==4?zone.elite():zone.normal().get(k);
        var spec=rules.registry().get(id);
        var shape=rules.clearance(id);
        Location home=site(w,atlas.waypoint(i).orElseThrow()),gate=site(w,atlas.gate(i));
        Location inside=home.clone(),out=gate.clone();
        for(int j=0;j<14;j++){
            Location middle=inside.clone().add(out).multiply(.5);
            if(rules.zone(point(middle))==zone)inside=middle;else out=middle;
        }
        check(inside.distance(out)<.01&&rules.zone(point(out))==null&&!rules.resetAggro(point(out)),"edge");
        var at=home.clone();
        at.setX(inside.getBlockX()+.5);at.setZ(inside.getBlockZ()+.5);
        if(rules.zone(point(at))!=zone){
            var delta=home.toVector().subtract(inside.toVector()).normalize().multiply(2);
            at=inside.clone().add(delta);
            at.setX(at.getBlockX()+.5);at.setZ(at.getBlockZ()+.5);
        }
        check(rules.zone(point(at))==zone&&at.distance(out)<rules.behaviour(id).aggro(),"near enough");
        var touched=new LinkedHashMap<Block,org.bukkit.block.data.BlockData>();
        try{
            int radius=shape.radius()+4;
            for(int x=at.getBlockX()-radius;x<=at.getBlockX()+radius;x++)for(int z=at.getBlockZ()-radius;z<=at.getBlockZ()+radius;z++){
                w.addPluginChunkTicket(x>>4,z>>4,this);
                var b=w.getBlockAt(x,75,z);
                check(b.getType().isAir(),"nonempty pad");
                touched.put(b,b.getBlockData());b.setType(Material.STONE,false);
            }
            call(adapter,"spawnHost",new Class[]{Location.class,Valthera.Mob.class,int.class},at,spec,rules.sector(point(at)));
            check(hosts.size()==1,"spawn "+id);
            var host=hosts.values().iterator().next();
            var entity=(Mob)field(host,"entity");
            var ai=field(host,"agent");
            check(((Valthera.Mob)field(ai,"spec")).id().equals(id)&&entity.isValid(),"mob");
            check(!denied(adapter,entity,inside)&&!outside(ai,inside),"inside");
            check(denied(adapter,entity,out)&&outside(ai,out),"edge denial");
            check(denied(adapter,entity,gate)&&outside(ai,gate),"road denial");
            for(int j=0;j<6;j++)if(i!=j){
                var other=site(w,atlas.waypoint(j).orElseThrow());
                check(denied(adapter,entity,other)&&outside(ai,other),"other field");
            }
            check(entity.teleport(out)&&outside(ai,entity.getLocation())&&denied(adapter,entity,inside),"displacement");
            check(entity.teleport(at)&&!outside(ai,entity.getLocation())&&!denied(adapter,entity,inside),"return");
            getLogger().info("field-case "+(i+1)+" "+id+" "+spec.tier()+" "+entity.getUniqueId()+" "+at.distance(out)+" "+rules.behaviour(id).aggro());
        }finally{
            for(Object host:List.copyOf(hosts.values()))call(adapter,"retire",new Class[]{Mob.class},(Mob)field(host,"entity"));
            touched.forEach((b,data)->b.setBlockData(data,false));
            w.removePluginChunkTickets(this);
        }
    }
    public void onEnable(){
        Bukkit.getScheduler().runTaskTimer(this,task->{
            try{
                inspect();
                if(++index<30)return;
                getLogger().info("field-verified warm="+Boolean.getBoolean("qa.warm"));
            }catch(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"field-failed",t);}
            task.cancel();getLogger().info("field-finished");
        },50,3);
    }
}

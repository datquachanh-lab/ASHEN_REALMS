package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.Valthera.Point;
import com.ashenrealms.rpg.world.valthera.ValtheraLairs.Viewer;
import java.util.*;
import java.nio.file.*;
import org.bukkit.*;
import org.bukkit.entity.*;
import org.bukkit.plugin.java.JavaPlugin;
import static qa.BossHealthProbe.*;

public final class MeadowProbe extends JavaPlugin {
    private Object adapter;
    private Valthera rules;
    private Map<?,?> hosts;
    private List<String> rows;
    private World w;
    private int index,trial,success,elite;
    private HuntingAtlas.Floor atlas;
    private UpperHunts upper;
    private Point origin;
    private int feet;
    private boolean stopped;
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_bossbook","meadow","server"))
                    && Boolean.getBoolean("qa.meadow") && Bukkit.getIp().equals("127.0.0.1") && Bukkit.getPort()==25755,"scope");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                adapter=field(field(core.getCombat(),"skills"),"valthera");
                rules=(Valthera)field(adapter,"rules");
                hosts=(Map<?,?>)field(adapter,"hosts");
                rows=Files.readAllLines(Path.of("meadow.tsv"));
                check(rows.size()==42,"roster");
                load();
            }catch(Throwable t){finish(t);}
        },50);
    }
    void load(){
        check(Bukkit.getOnlinePlayers().isEmpty()&&hosts.isEmpty(),"isolation");
        var r=rows.get(index).split("\\t");
        check(TowerPortal.FLOORS.get(index/6).equals(r[0]),"floor");
        w=Objects.requireNonNull(Bukkit.getWorld(r[0]));
        upper=index<6?null:(UpperHunts)call(adapter,"upper",new Class[]{World.class},w);
        atlas=upper==null?rules.atlas():upper.atlas();
        var waypoint=atlas.waypoint(index%6).orElseThrow();
        origin=new Point(Integer.parseInt(r[1])+.5,Integer.parseInt(r[3])+.5);
        feet=Integer.parseInt(r[2]);
        check(atlas.terrainV4()&&origin.x()==waypoint.x()+.5&&origin.z()==waypoint.z()+.5,"center "+index);
        trial=success=elite=0;
        var futures=new ArrayList<java.util.concurrent.CompletableFuture<Chunk>>();
        for(String key:r[4].split(";")){
            var c=key.split(",");
            futures.add(w.getChunkAtAsync(Integer.parseInt(c[0]),Integer.parseInt(c[1]),false));
        }
        Bukkit.getScheduler().runTaskTimer(this,task->{
            if(stopped){task.cancel();return;}
            try{
                if(futures.stream().anyMatch(f->!f.isDone()))return;
                task.cancel();
                for(var f:futures){
                    var c=Objects.requireNonNull(f.join(),"unsaved chunk");
                    w.addPluginChunkTicket(c.getX(),c.getZ(),this);
                }
                step();
            }catch(Throwable t){finish(t);}
        },1,1);
    }
    void step(){
        try{
            check(Bukkit.getOnlinePlayers().isEmpty()&&hosts.isEmpty(),"no interference");
            int i=index%6;
            var zone=atlas.zones().get(i);
            var r=rows.get(index).split("\\t");
            long begin=System.nanoTime();
            for(int n=0;n<3 && trial<55;n++,trial++){
                if(n>0&&System.nanoTime()-begin>8000000L)break;
                String forced=null;
                if(trial<5){
                    var a=r[5+trial].split(",");
                    forced=a[0];
                    check(forced.equals(trial==4?zone.elite():zone.normal().get(trial)),"roster mismatch");
                    var mob=upper==null?rules.registry().get(forced):upper.book().require(w.getName(),forced).mob();
                    var loc=new Location(w,Integer.parseInt(a[1])+.5,Integer.parseInt(a[2]),Integer.parseInt(a[3])+.5);
                    var pos=new Point(loc.getX(),loc.getZ());
                    check(atlas.zone(pos.x(),pos.z())==zone,"wrong zone");
                    call(adapter,"spawnHost",new Class[]{Location.class,Valthera.Mob.class,int.class},loc,mob,upper==null?rules.sector(pos):0);
                }else{
                    if(trial==5){
                        pulse(false);
                        check(hosts.isEmpty(),"unadmitted spawn");
                    }
                    pulse(true);
                    if(hosts.isEmpty())continue;
                }
                check(hosts.size()==1,"host count "+index+" "+trial+" "+forced);
                UUID id=(UUID)hosts.keySet().iterator().next();
                var h=(Husk)w.getEntity(id);
                var binding=((Map<?,?>)field(Bukkit.getServicesManager().load(ValtheraHost.Visuals.class),"tracked")).get(id);
                String model=(String)field(binding,"model");
                int level=(int)field(hosts.get(id),"level");
                var loc=h.getLocation();
                double dist=origin.distance(new Point(loc.getX(),loc.getZ()));
                check((zone.normal().contains(model)||zone.elite().equals(model))&&MobModels.permits(w.getName(),model,model)
                    &&ValtheraHost.owns(h,model)&&field(binding,"tracker")!=null&&atlas.zone(h.getX(),h.getZ())==zone,"binding");
                check(level>=atlas.low(i)&&level<=atlas.high(i)&&h.isValid()&&!h.isDead(),"mob state");
                if(forced!=null)check(forced.equals(model),"model");
                else{
                    check(dist>=rules.minDistance()&&dist<=rules.maxDistance()&&Math.abs(feet-h.getY())<=8,"ring");
                    success++;
                    if(zone.elite().equals(model))elite++;
                }
                getLogger().info("meadow-host "+index+" "+trial+" "+model+" "+level+" "+loc.getBlockX()+" "+loc.getBlockY()+" "+loc.getBlockZ());
                call(adapter,"retire",new Class[]{Mob.class},h);
                check(!h.isValid()&&hosts.isEmpty(),"retire");
            }
            if(trial<55){Bukkit.getScheduler().runTaskLater(this,this::step,1);return;}
            check(success>0,"no random spawns "+index);
            getLogger().info("meadow-zone "+index+" "+success+" "+elite+" "+zone.elitePct()+" "+rules.densityPercent(0));
            w.removePluginChunkTickets(this);
            if(++index==42)finish(null);
            else load();
        }catch(Throwable t){finish(t);}
    }
    void pulse(boolean admitted){
        call(adapter,"spawnHunts",new Class[]{World.class,List.class},w,List.of(new Viewer(origin,feet,admitted)));
    }
    void finish(Throwable t){
        if(stopped)return;
        stopped=true;
        if(w!=null)w.removePluginChunkTickets(this);
        if(t==null)getLogger().info("meadow-verified");
        else getLogger().log(java.util.logging.Level.SEVERE,"meadow-failed",t);
        getLogger().info("meadow-finished");
    }
}

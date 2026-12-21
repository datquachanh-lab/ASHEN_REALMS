package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.Valthera.Point;
import com.ashenrealms.rpg.world.valthera.ValtheraLairs.Viewer;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import java.nio.file.*;
import org.bukkit.*;
import org.bukkit.entity.*;
import org.bukkit.plugin.java.JavaPlugin;
import static qa.BossHealthProbe.*;

/** Real ticks, real hosts, synthetic viewer coordinates only. No rewards or live player actions. */
public final class RhythmProbe extends JavaPlugin {
    Object adapter;
    Valthera rules;
    Map<?,?> hosts;
    List<String> rows;
    record Lane(int id, World world, Viewer viewer, HuntingAtlas.Floor atlas){}
    final List<Lane> lanes=new ArrayList<>();
    final Map<UUID,Lane> live=new HashMap<>();
    final Map<UUID,Integer> since=new HashMap<>();
    int batch,round,start,deadline;
    long nanos;
    boolean stopped;
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_bossbook","rhythm","server"))
                        && Boolean.getBoolean("qa.rhythm") && Bukkit.getIp().equals("127.0.0.1") && Bukkit.getPort()==25755,"scope");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                adapter=field(field(core.getCombat(),"skills"),"valthera");
                rules=(Valthera)field(adapter,"rules");
                hosts=(Map<?,?>)field(adapter,"hosts");
                check(rules.interval()==100 && rules.idleTicks()==1800,"timing");
                rows=Files.readAllLines(Path.of("meadow.tsv"));
                check(rows.size()==42,"roster");
                load();
            }catch(Throwable t){finish(t);}
        },60);
    }
    void load(){
        check(Bukkit.getOnlinePlayers().isEmpty()&&hosts.isEmpty()&&live.isEmpty(),"isolation");
        lanes.clear();
        round=0;
        var futures=new ArrayList<CompletableFuture<Chunk>>();
        for(int i=batch;i<42;i+=3){
            var r=rows.get(i).split("\t");
            check(TowerPortal.FLOORS.get(i/6).equals(r[0]),"floor");
            var w=Objects.requireNonNull(Bukkit.getWorld(r[0]));
            var atlas=i<6?rules.atlas():((UpperHunts)call(adapter,"upper",new Class[]{World.class},w)).atlas();
            var waypoint=atlas.waypoint(i%6).orElseThrow();
            var origin=new Point(Integer.parseInt(r[1])+.5,Integer.parseInt(r[3])+.5);
            check(atlas.terrainV4()&&origin.x()==waypoint.x()+.5&&origin.z()==waypoint.z()+.5,"center "+i);
            for(var lane:lanes)if(lane.world==w)check(lane.viewer.point().distance(origin)>100,"overlap");
            lanes.add(new Lane(i,w,new Viewer(origin,Integer.parseInt(r[2]),true),atlas));
            for(String key:r[4].split(";")){
                var c=key.split(",");
                futures.add(w.getChunkAtAsync(Integer.parseInt(c[0]),Integer.parseInt(c[1]),false));
            }
        }
        deadline=Bukkit.getCurrentTick()+800;
        Bukkit.getScheduler().runTaskTimer(this,task->{
            if(stopped){task.cancel();return;}
            try{
                check(Bukkit.getCurrentTick()<deadline,"load timeout");
                if(futures.stream().anyMatch(f->!f.isDone()))return;
                task.cancel();
                for(var f:futures){
                    var c=Objects.requireNonNull(f.join(),"missing chunk");
                    c.getWorld().addPluginChunkTicket(c.getX(),c.getZ(),this);
                }
                start=Bukkit.getCurrentTick();
                nanos=System.nanoTime();
                step();
            }catch(Throwable t){finish(t);}
        },1,1);
    }
    void clearWave(){
        for(var id:List.copyOf(live.keySet())){
            var h=(Husk)live.remove(id).world.getEntity(id);
            call(adapter,"retire",new Class[]{Mob.class},h);
            check(!hosts.containsKey(id)&&!h.isValid(),"retire");
        }
        check(hosts.isEmpty(),"registry");
    }
    void step(){
        try{
            int now=Bukkit.getCurrentTick();
            check(now==start+round*rules.interval(),"tick drift");
            check(Bukkit.getOnlinePlayers().isEmpty()&&hosts.keySet().equals(live.keySet()),"unexpected departure");
            var counts=new HashMap<Integer,Integer>();
            for(var lane:lanes){
                call(adapter,"spawnHunts",new Class[]{World.class,List.class},lane.world,List.of(lane.viewer));
                int delta=0;
                for(var key:hosts.keySet()){
                    UUID id=(UUID)key;
                    if(live.containsKey(id))continue;
                    var h=(Husk)lane.world.getEntity(id);
                    var d=lane.viewer.point().distance(new Point(h.getX(),h.getZ()));
                    check(h.isValid()&&d>=18&&d<=44&&lane.atlas.zone(h.getX(),h.getZ())==lane.atlas.zones().get(lane.id%6),"habitat");
                    live.put(id,lane);
                    delta++;
                }
                check(delta<=1,"burst");
                int n=0;
                for(var l:live.values())if(l==lane)n++;
                counts.put(lane.id,n);
            }
            var trace=new StringBuilder();
            for(var lane:lanes)trace.append(counts.get(lane.id));
            getLogger().info("rhythm-wave "+batch+" "+round+" "+now+" "+((System.nanoTime()-nanos)/1000000)+" "+trace);
            if(round==11)clearWave();
            if(++round<17){
                Bukkit.getScheduler().runTaskLater(this,this::step,rules.interval());
            }else if(++batch<3){
                clearWave();
                release();
                Bukkit.getScheduler().runTaskLater(this,()->{try{load();}catch(Throwable t){finish(t);}},10);
            }else{
                check(!live.isEmpty(),"empty last cohort");
                deadline=now+rules.idleTicks()+rules.interval()+5;
                getLogger().info("rhythm-watch "+live.size());
                observe();
            }
        }catch(Throwable t){finish(t);}
    }
    void observe(){
        try{
            int now=Bukkit.getCurrentTick();
            check(now<=deadline&&Bukkit.getOnlinePlayers().isEmpty(),"observation window");
            for(UUID id:List.copyOf(live.keySet())){
                Object host=hosts.get(id);
                if(host!=null){
                    var presence=field(host,"presence");
                    if((boolean)field(presence,"vacant")){
                        int first=(int)field(presence,"since");
                        check(since.computeIfAbsent(id,k->first)==first,"absence clock");
                    }
                }else{
                    int elapsed=now-since.get(id);
                    var lane=live.remove(id);
                    var entity=lane.world.getEntity(id);
                    check(entity==null||!entity.isValid(),"stale entity");
                    getLogger().info("rhythm-idle "+lane.id+" "+id+" "+since.get(id)+" "+now+" "+elapsed);
                }
            }
            if(live.isEmpty()){check(hosts.isEmpty(),"orphan");finish(null);}
            else Bukkit.getScheduler().runTaskLater(this,this::observe,1);
        }catch(Throwable t){finish(t);}
    }
    void release(){for(var lane:lanes)lane.world.removePluginChunkTickets(this);}
    void finish(Throwable t){
        if(stopped)return;
        stopped=true;
        release();
        if(t==null)getLogger().info("rhythm-verified");
        else getLogger().log(java.util.logging.Level.SEVERE,"rhythm-failed",t);
        getLogger().info("rhythm-finished");
    }
}

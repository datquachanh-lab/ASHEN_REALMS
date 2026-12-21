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

public final class DensityProbe extends JavaPlugin {
    private Object adapter;
    private Valthera rules;
    private Map<?,?> hosts;
    private List<String> rows;
    private World w;
    private int index,trial;
    private HuntingAtlas.Floor atlas;
    private UpperHunts upper;
    private Point origin;
    private int feet;
    private boolean stopped;
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_bossbook","density","server"))
                    && Boolean.getBoolean("qa.density") && Bukkit.getIp().equals("127.0.0.1") && Bukkit.getPort()==25755,"scope");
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
        trial=0;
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
    // Keep a cohort in the same server tick, so movement, AI and despawn cannot skew the count.
    private Viewer edge(int sign){
        Viewer best=null;
        double score=-1;
        for(int x=-44;x<=44;x+=2)for(int z=-44;z<=44;z+=2){
            if(x*x+z*z>44*44 || x*x+z*z<18*18)continue;
            Point p=new Point(origin.x()+x,origin.z()+z);
            if(atlas.zone(p.x(),p.z())!=atlas.zones().get(index%6))continue;
            if(!w.isChunkLoaded((int)Math.floor(p.x())>>4,(int)Math.floor(p.z())>>4))continue;
            int y=w.getHighestBlockYAt((int)Math.floor(p.x()),(int)Math.floor(p.z()))+1;
            if(Math.abs(y-feet)>8)continue;
            double weight=sign*(x+z*.5);
            if(weight>score){best=new Viewer(p,y,true);score=weight;}
        }
        return Objects.requireNonNull(best,"no edge "+index);
    }
    void step(){
        try{
            check(Bukkit.getOnlinePlayers().isEmpty()&&hosts.isEmpty(),"idle");
            var a=new Viewer(origin,feet,true);
            var b=new Viewer(new Point(origin.x()+1,origin.z()),feet,true);
            List<Viewer> viewers=switch(trial){
                case 0->List.of(a);
                case 1->List.of(a,b);
                case 2->List.of(edge(-1),edge(1));
                default->throw new AssertionError();
            };
            int cap=6,n=viewers.size();
            int[] counts=new int[n];
            var ids=new HashSet<UUID>();
            var history=new StringBuilder();
            int retries=0;
            for(int t=0;t<80;t++){
                int prev=ids.size();
                call(adapter,"spawnHunts",new Class[]{World.class,List.class},w,viewers);
                check(hosts.keySet().containsAll(ids),"unexpected shift");
                for(Object key:hosts.keySet()){
                    UUID id=(UUID)key;
                    if(!ids.add(id))continue;
                    var h=(Husk)w.getEntity(id);
                    var point=new Point(h.getX(),h.getZ());
                    boolean near=false;
                    for(int j=0;j<n;j++){
                        double d=viewers.get(j).point().distance(point);
                        check(d>=18,"inside exclusion");
                        if(d<=44){
                            near=true;
                            check(++counts[j]<=cap,"local cap "+index+" "+trial+" "+t);
                        }
                    }
                    check(near&&atlas.zone(h.getX(),h.getZ())==atlas.zones().get(index%6),"habitat");
                }
                int delta=ids.size()-prev;
                check(delta<=(trial==2?2:1),"duplicate origin");
                history.append(delta);
                if(Arrays.stream(counts).allMatch(v->v==cap))retries++;
            }
            check(!ids.isEmpty(),"no spawn "+index+" "+trial);
            getLogger().info("density-zone "+index+" "+trial+" "+ids.size()+" "+counts[0]+" "+counts[n-1]+" "+retries+" "+history+" "+viewers);
            for(UUID id:ids)call(adapter,"retire",new Class[]{Mob.class},(Husk)w.getEntity(id));
            check(hosts.isEmpty(),"retirement");
            if(++trial<3){Bukkit.getScheduler().runTaskLater(this,this::step,2);return;}
            w.removePluginChunkTickets(this);
            if(++index==42)finish(null);
            else load();
        }catch(Throwable t){finish(t);}
    }
    void finish(Throwable t){
        if(stopped)return;
        stopped=true;
        if(w!=null)w.removePluginChunkTickets(this);
        if(t==null)getLogger().info("density-verified");
        else getLogger().log(java.util.logging.Level.SEVERE,"density-failed",t);
        getLogger().info("density-finished");
    }
}

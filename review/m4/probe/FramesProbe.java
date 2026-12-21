package qa;
import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.ValtheraHost;
import kr.toxicity.model.api.tracker.EntityTracker;
import org.bukkit.*;
import org.bukkit.entity.Husk;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import java.nio.file.*;
import static qa.BossHealthProbe.*;

/** Replay the measured gaps on actual BetterModel trackers, without client viewers. */
public final class FramesProbe extends JavaPlugin {
    record Pair(String id,String first,String next,int delay,Husk host,EntityTracker tracker){
        String state(){
            var running=tracker.getPipeline().runningAnimation();
            return running==null?"-":running.name();
        }
    }
    final List<Pair> pairs=new ArrayList<>();
    ValtheraHost.Visuals service;
    int start;
    public void onEnable(){Bukkit.getScheduler().runTaskLater(this,()->step(0),50);}
    void load() throws Exception{
        var core=Bukkit.getPluginManager().getPlugin("AshenRPG");
        var book=TowerBestiary.load();
        service=Bukkit.getServicesManager().load(ValtheraHost.Visuals.class);
        for(var line:Files.readAllLines(Path.of("pairs.txt"))){
            String[] r=line.split(" ");
            var world=Bukkit.getWorld(MobModels.nativeWorld(r[0]).orElseThrow());
            world.addPluginChunkTicket(0,0,this);
            var mob=book.require(world.getName(),r[0]).mob();
            var host=ValtheraHost.spawnNative(core,new Location(world,8,100+4*pairs.size(),8),book,r[0],mob.minLevel());
            host.setGravity(false);host.setAI(false);
            var binding=((Map<?,?>)field(service,"tracked")).get(host.getUniqueId());
            EntityTracker tracker=(EntityTracker)field(binding,"tracker");
            check(tracker!=null && ValtheraHost.owns(host,r[0]),r[0]);
            pairs.add(new Pair(r[0],r[1],r[2],Integer.parseInt(r[3]),host,tracker));
        }
        check(pairs.size()==25,"count");
        start=Bukkit.getCurrentTick();
    }
    void step(int t){
        try{
            check(Boolean.getBoolean("qa.frames")&&Bukkit.getOnlinePlayers().isEmpty()&&Bukkit.getIp().equals("127.0.0.1"),"sandbox");
            if(t==0)load();
            check(Bukkit.getCurrentTick()==start+t,"tick");
            for(var p:pairs){
                check(p.host.isValid()&&!p.tracker.isClosed(),p.id);
                check(!p.tracker.isScheduled()&&p.tracker.playerCount()==0,"unexpected scheduler");
                if(t==0||t==4||t==p.delay||t==p.delay+4){
                    getLogger().info("frames-sample "+p.id+"/"+p.first+" "+p.host.getUniqueId()+" "+t+" "+p.state());
                    if(t==0||t==p.delay)service.cue(p.host,t==0?p.first:p.next);
                }
            }
            // Deliberately drive the public render pipeline only. No tracker scheduling or network send.
            for(var p:pairs){
                for(int frame=0;frame<2;frame++){
                    var bundle=kr.toxicity.model.api.BetterModel.nms().createBundler(64);
                    var advanced=p.tracker.getPipeline().tick(bundle);
                    getLogger().info("frames-tick "+p.host.getUniqueId()+" "+(2*t+frame)+" "+p.state()+" "+advanced+" "+bundle.size());
                }
            }
            if(t>=42){
                getLogger().info("frames-verified warm="+Boolean.getBoolean("qa.warm")+" pairs=25");
                done();
            }else Bukkit.getScheduler().runTaskLater(this,()->step(t+1),1);
        }catch(Throwable e){e.printStackTrace();done();}
    }
    void done(){
        for(var p:pairs){p.host.remove();p.host.getWorld().removePluginChunkTicket(0,0,this);}
        getLogger().info("frames-finished");
    }
}

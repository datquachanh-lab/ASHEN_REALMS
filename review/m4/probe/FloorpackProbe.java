package qa;

import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.*;
import kr.toxicity.model.api.tracker.EntityTracker;
import org.bukkit.*;
import org.bukkit.entity.*;
import org.bukkit.event.player.PlayerResourcePackStatusEvent;
import org.bukkit.event.player.PlayerResourcePackStatusEvent.Status;
import org.bukkit.plugin.java.JavaPlugin;
import java.lang.reflect.*;
import java.nio.file.*;
import java.util.*;
import static qa.BossHealthProbe.*;

/** Synthetic viewers supplied to the adapter's decision step. Never register a player or send packets. */
public final class FloorpackProbe extends JavaPlugin {
    final List<Husk> hosts=new ArrayList<>();
    final List<World> worlds=new ArrayList<>();
    Map<?,?> bindings;
    static Player viewer(UUID id,World world){
        return (Player)Proxy.newProxyInstance(Player.class.getClassLoader(),new Class<?>[]{Player.class},(p,m,a)->switch(m.getName()){
            case "getWorld" -> world;
            case "getUniqueId" -> id;
            case "isOnline" -> true;
            case "equals" -> p==a[0];
            case "hashCode" -> System.identityHashCode(p);
            default -> throw new UnsupportedOperationException(m.getName());
        });
    }
    EntityTracker read(Husk h)throws Exception{
        return (EntityTracker)field(bindings.get(h.getUniqueId()),"tracker");
    }
    public void onEnable(){Bukkit.getScheduler().runTaskLater(this,this::measure,60);}
    void measure(){
        try{
            check(Boolean.getBoolean("qa.floorpack")&&Bukkit.getOnlinePlayers().isEmpty()&&Bukkit.getIp().equals("127.0.0.1"),"sandbox");
            var core=Bukkit.getPluginManager().getPlugin("AshenRPG");
            var book=TowerBestiary.load();
            var service=Bukkit.getServicesManager().load(ValtheraHost.Visuals.class);
            bindings=(Map<?,?>)field(service,"tracked");
            var reconcile=service.getClass().getDeclaredMethod("reconcile",Collection.class);
            reconcile.setAccessible(true);
            var status=service.getClass().getMethod("status",PlayerResourcePackStatusEvent.class);
            var pack=UUID.fromString("30de609c-35c7-4552-9cba-2869057674e5");
            var ready=new ArrayList<Player>();
            var names=Files.readAllLines(Path.of("motion.txt"));
            for(var name:TowerPortal.FLOORS){
                var w=Bukkit.getWorld(name);
                worlds.add(w);
                w.addPluginChunkTicket(0,0,this);
                var a=viewer(UUID.randomUUID(),w);
                status.invoke(service,new PlayerResourcePackStatusEvent(a,pack,Status.SUCCESSFULLY_LOADED));
                ready.add(a);
                String key=names.stream().map(l->l.split(" ")[0]).filter(k->MobModels.nativeWorld(k).orElseThrow().equals(name)).findFirst().orElseThrow();
                var mob=book.require(name,key).mob();
                Husk h=ValtheraHost.spawnNative(core,new Location(w,8,100,8),book,key,mob.minLevel());
                h.setGravity(false);h.setAI(false);
                hosts.add(h);
                check(read(h)!=null&&ValtheraHost.owns(h,key),"no tracker "+key);
            }
            for(int i=0;i<7;i++){
                var w=worlds.get(i);
                var b=viewer(ready.get(i).getUniqueId(),w);
                status.invoke(service,new PlayerResourcePackStatusEvent(b,UUID.randomUUID(),Status.SUCCESSFULLY_LOADED));
                var mixed=new ArrayList<>(ready);
                mixed.add(b);
                var before=new ArrayList<EntityTracker>();
                for(var h:hosts)before.add(read(h));
                reconcile.invoke(service,mixed);
                for(int j=0;j<7;j++){
                    var h=hosts.get(j);
                    check(h.isValid()&&!h.isDead(),"host lost");
                    check(i==j?read(h)==null&&before.get(j).isClosed():read(h)==before.get(j)&&!read(h).isClosed(),"cross-floor "+i+"/"+j);
                }
                reconcile.invoke(service,ready);
                var replacement=read(hosts.get(i));
                check(replacement!=null&&replacement!=before.get(i)&&!replacement.isClosed(),"restore "+i);
                status.invoke(service,new PlayerResourcePackStatusEvent(b,pack,Status.SUCCESSFULLY_LOADED));
                reconcile.invoke(service,mixed);
                check(replacement==read(hosts.get(i)),"unnecessary reset");
                status.invoke(service,new PlayerResourcePackStatusEvent(b,pack,Status.DECLINED));
                reconcile.invoke(service,mixed);
                check(read(hosts.get(i))==null,"decline");
                reconcile.invoke(service,ready);
                check(read(hosts.get(i))!=null,"second restore");
                getLogger().info("floorpack-row "+(i+1)+" "+w.getName()+" "+hosts.get(i).getUniqueId()+" preserved=6");
            }
            getLogger().info("floorpack-verified warm="+Boolean.getBoolean("qa.warm"));
        }catch(Throwable e){getLogger().log(java.util.logging.Level.SEVERE,"floorpack-failed",e);}
        finally{
            for(var h:hosts)h.remove();
            for(var w:worlds)w.removePluginChunkTicket(0,0,this);
            getLogger().info("floorpack-finished");
        }
    }
}

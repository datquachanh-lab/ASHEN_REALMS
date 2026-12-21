package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.ValtheraHost;
import org.bukkit.*;
import org.bukkit.entity.Husk;
import org.bukkit.event.*;
import org.bukkit.event.entity.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import java.nio.file.*;
import static qa.BossHealthProbe.*;

/** Real unregistered bodies, explicit portal events and Bukkit teleports. No combat or player simulation. */
public final class BoundaryProbe extends JavaPlugin implements Listener {
    private final List<World> floors=new ArrayList<>();
    private final Deque<String> todo=new ArrayDeque<>();
    private final Set<UUID> hosts=new HashSet<>();
    private TowerBestiary book;
    private AshenRPG core;
    private String expected;
    private int early,refused,observed,controls;
    private Map<?,?> bindings;
    @Override public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try {
                isolated();
                core=(AshenRPG) Bukkit.getPluginManager().getPlugin("AshenRPG");
                book=TowerBestiary.load();
                var visuals=Bukkit.getServicesManager().load(ValtheraHost.Visuals.class);
                bindings=(Map<?,?>)field(visuals,"tracked");
                for(String name:TowerPortal.FLOORS){
                    World w=Objects.requireNonNull(Bukkit.getWorld(name));
                    w.addPluginChunkTicket(0,0,this);
                    floors.add(w);
                }
                try(var paths=Files.walk(Path.of("plugins/BetterModel/models"))){
                    for(var p:paths.sorted().toList()){
                        String id=p.getFileName().toString().replaceFirst("[.]bbmodel$","");
                        var w=MobModels.nativeWorld(id);
                        if(w.isEmpty())continue;
                        check(!todo.contains(id)&&MobModels.matches(w.get(),id,p),"model "+id);
                        todo.add(id);
                    }
                }
                check(todo.size()==161 && bindings.isEmpty(),"baseline");
                Bukkit.getPluginManager().registerEvents(this,this);
                for(World source:floors){
                    var plain=source.spawn(site(source),Husk.class);
                    try{
                        check(!ValtheraHost.bound(plain),"unrelated host");
                        for(World target:floors)if(source!=target){
                            check(new EntityPortalEvent(plain,plain.getLocation(),site(target)).callEvent(),"vanilla portal");
                            controls++;
                        }
                    }finally{plain.remove();}
                }
                step();
            }catch(Throwable t){finish(t);}
        },100);
    }
    private void isolated(){
        check(Boolean.getBoolean("qa.boundary") && Bukkit.getIp().equals("127.0.0.1") &&
                Bukkit.getOnlinePlayers().isEmpty(),"not isolated");
    }
    private Location site(World w){return new Location(w,8.5,165,8.5);}
    @EventHandler(priority=EventPriority.NORMAL)
    public void duringSpawn(CreatureSpawnEvent event){
        if(expected==null || !(event.getEntity() instanceof Husk h) || !ValtheraHost.owns(h,expected))return;
        if(bindings.containsKey(h.getUniqueId()))return;
        for(World other:floors)if(other!=h.getWorld() &&
                !new EntityPortalEvent(h,h.getLocation(),site(other)).callEvent())early++;
    }
    @EventHandler(priority=EventPriority.MONITOR)
    public void transfer(EntityTeleportEvent event){
        if(event.getEntity() instanceof Husk h && hosts.contains(h.getUniqueId()) && event.getTo()!=null
                && h.getWorld()!=event.getTo().getWorld() && event.isCancelled())observed++;
    }
    private void step(){
        try{
            isolated();
            if(todo.isEmpty()){
                Bukkit.getScheduler().runTaskLater(this,()->finish(null),20);
                return;
            }
            String id=todo.remove();
            World w=Bukkit.getWorld(MobModels.nativeWorld(id).orElseThrow());
            var mob=book.require(w.getName(),id).mob();
            int start=early;
            expected=id;
            Husk h=ValtheraHost.spawnNative(core,site(w),book,id,mob.minLevel());
            expected=null;
            try{
                UUID uid=h.getUniqueId();
                check(hosts.add(uid) && h.isValid() && early==start+6,"spawn boundary "+id+" early="+early);
                var binding=bindings.get(uid);
                check(binding!=null && id.equals(field(binding,"model")) && field(binding,"tracker")!=null,"binding "+id);
                check(h.teleport(site(w).add(1,0,0)) && h.getLocation().getBlockX()==9,"local "+id);
                for(World other:floors)if(other!=w){
                    int attempts=observed;
                    check(!h.teleport(site(other)) && observed==attempts+1,"teleport "+id);
                    check(w.getEntity(uid)==h && other.getEntity(uid)==null && ValtheraHost.owns(h,id)
                        && binding==bindings.get(uid) && field(binding,"tracker")!=null,"custody "+id);
                    try {
                        var wrong=ValtheraHost.spawnNative(core,site(other),book,id,mob.minLevel());
                        wrong.remove();
                        throw new AssertionError("foreign spawn "+id);
                    }catch(IllegalArgumentException denied){
                        check(denied.getMessage().equals("Model outside native world: "+id),"unexpected refusal");refused++;
                    }
                }
                getLogger().info("boundary-host "+w.getName()+" "+id+" "+uid);
            }finally{h.remove();}
            Bukkit.getScheduler().runTaskLater(this,this::step,1);
        }catch(Throwable err){finish(err);}
    }
    private void finish(Throwable failure){
        try{
            if(failure!=null)throw failure;
            check(controls==42 && early==966 && observed==966 && refused==966 && hosts.size()==161 && bindings.isEmpty(),"totals");
            getLogger().info("boundary-verified warm="+Boolean.getBoolean("qa.warm")+" models=161 early=966 teleport=966 foreign=966 vanilla=42");
        }catch(Throwable err){getLogger().log(java.util.logging.Level.SEVERE,"boundary-failed",err);}
        finally{
            HandlerList.unregisterAll((Listener)this);
            floors.forEach(w->w.removePluginChunkTickets(this));
            getLogger().info("boundary-finished");
        }
    }
}

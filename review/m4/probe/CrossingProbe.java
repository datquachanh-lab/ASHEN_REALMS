package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.*;
import org.bukkit.*;
import org.bukkit.entity.Husk;
import org.bukkit.event.*;
import org.bukkit.event.entity.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import static qa.BossHealthProbe.*;

/** Physical portal contact on disposable worlds only. No event dispatch and no teleport calls. */
public final class CrossingProbe extends JavaPlugin implements Listener {
    private final List<World> worlds=new ArrayList<>();
    private final Set<UUID> contact=new HashSet<>(),blocked=new HashSet<>(),allowed=new HashSet<>();
    private final Map<UUID,String> natives=new HashMap<>(),controls=new HashMap<>();
    private AshenRPG core;
    private TowerBestiary book;
    private World nether;
    private Map<?,?> bindings;
    private int index,age;
    private UUID id,control;
    private Object binding;
    private String model;
    @EventHandler(priority=EventPriority.MONITOR)
    public void enter(EntityPortalEnterEvent e){
        UUID key=e.getEntity().getUniqueId();
        if(e.getLocation().getBlock().getType()==Material.NETHER_PORTAL &&
                e.getEntity().getWorld()==worlds.get(index) && (natives.containsKey(key)||controls.containsKey(key)))contact.add(key);
    }
    @EventHandler(priority=EventPriority.MONITOR)
    public void travel(EntityPortalEvent e){
        UUID key=e.getEntity().getUniqueId();
        if(e.getTo()==null || e.getTo().getWorld()!=nether || e.getFrom().getWorld()!=worlds.get(index))return;
        if(natives.containsKey(key)&&e.isCancelled())blocked.add(key);
        if(controls.containsKey(key)&&!e.isCancelled())allowed.add(key);
    }
    @Override public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.crossing") && Bukkit.getIp().equals("127.0.0.1")
                    && Bukkit.getPort()==25755 && Bukkit.getOnlinePlayers().isEmpty(),"isolation");
                core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                book=TowerBestiary.load();
                nether=Objects.requireNonNull(Bukkit.getWorld("world_nexus_nether"));
                check(nether.getEnvironment()==World.Environment.NETHER,"no nether");
                for(int x=-1;x<=1;x++)for(int z=-1;z<=1;z++)nether.addPluginChunkTicket(x,z,this);
                bindings=(Map<?,?>)field(Bukkit.getServicesManager().load(ValtheraHost.Visuals.class),"tracked");
                for(String name:TowerPortal.FLOORS){
                    World world=Objects.requireNonNull(Bukkit.getWorld(name));
                    check(world.getWorldType()==WorldType.FLAT,"sandbox worlds only");
                    worlds.add(world);
                    world.addPluginChunkTicket(0,0,this);
                    for(int y=0;y<=4;y++)for(int x=7;x<=10;x++){
                        var block=world.getBlockAt(x,164+y,8);
                        Material type=x==7||x==10||y==0||y==4?Material.OBSIDIAN:Material.NETHER_PORTAL;
                        check(block.getType().isAir()||block.getType()==type,"occupied test site");
                        if(block.getType()!=type)block.setType(type,false);
                    }
                }
                Bukkit.getPluginManager().registerEvents(this,this);
                begin();
            }catch(Throwable e){finish(e);}
        },100);
    }
    private void begin() throws Exception {
        World world=worlds.get(index);
        var zone=HuntingAtlas.load().get(index+1).zones().getFirst();
        model=zone.normal().iterator().next();
        var mob=book.require(world.getName(),model).mob();
        Husk h=ValtheraHost.spawnNative(core,new Location(world,8.5,165,8.5),book,model,mob.minLevel());
        id=h.getUniqueId();
        natives.put(id,model);
        binding=bindings.get(id);
        check(h.isValid() && ValtheraHost.owns(h,model) && field(binding,"tracker")!=null,"missing host");
        Husk plain=world.spawn(new Location(world,9.5,165,8.5),Husk.class);
        control=plain.getUniqueId();
        controls.put(control,world.getName());
        check(!ValtheraHost.bound(plain),"wrong control");
        for(var husk:List.of(h,plain)){
            husk.setPersistent(false);husk.setAware(false);husk.setPortalCooldown(0);
            husk.setRemoveWhenFarAway(false);
        }
        age=0;
        Bukkit.getScheduler().runTaskLater(this,this::poll,1);
    }
    private void poll(){
        try{
            World source=worlds.get(index);
            var h=(Husk)source.getEntity(id);
            check(Bukkit.getOnlinePlayers().isEmpty() && h!=null && h.isValid() && nether.getEntity(id)==null
                    && bindings.get(id)==binding && ValtheraHost.owns(h,model) && field(binding,"tracker")!=null,"escaped "+model);
            var vanilla=nether.getEntity(control);
            if(contact.contains(id)&&contact.contains(control)&&blocked.contains(id)&&allowed.contains(control)
                    && vanilla instanceof Husk && vanilla.isValid() && source.getEntity(control)==null){
                getLogger().info("crossing-sample "+source.getName()+" "+model+" native="+id+" vanilla="+control+" nether="+nether.getName());
                h.remove();vanilla.remove();
                if(++index==7){
                    HandlerList.unregisterAll((Listener)this);
                    Bukkit.getScheduler().runTaskLater(this,()->finish(null),20);
                }else begin();
                return;
            }
            check(++age<140,"timeout "+source.getName()+" contact="+contact.size()+" blocked="+blocked.size()
                    +" allowed="+allowed.size()+" vanillaNether="+(vanilla!=null)+" ticks="+h.getTicksLived());
            Bukkit.getScheduler().runTaskLater(this,this::poll,1);
        }catch(Throwable e){finish(e);}
    }
    private void finish(Throwable err){
        try{
            if(err!=null)throw err;
            check(bindings.isEmpty() && blocked.size()==7 && allowed.size()==7 && contact.size()==14,"totals");
            getLogger().info("crossing-verified warm="+Boolean.getBoolean("qa.warm")+" contacts=14 denied=7 passed=7");
        }catch(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"crossing-failed",t);}
        finally{
            HandlerList.unregisterAll((Listener)this);
            for(World w:Bukkit.getWorlds()){
                for(var uid:natives.keySet()){var host=w.getEntity(uid);if(host!=null)host.remove();}
                for(var uid:controls.keySet()){var host=w.getEntity(uid);if(host!=null)host.remove();}
                w.removePluginChunkTickets(this);
            }
            getLogger().info("crossing-finished");
        }
    }
}

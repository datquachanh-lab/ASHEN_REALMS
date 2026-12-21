package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.TowerPortal;
import org.bukkit.*;
import org.bukkit.block.BlockState;
import org.bukkit.entity.Husk;
import org.bukkit.event.entity.CreatureSpawnEvent.SpawnReason;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import static qa.BossHealthProbe.*;

/** Synthetic pads on disposable flat maps. No login or simulated death. */
public final class PadProbe extends JavaPlugin implements org.bukkit.event.Listener {
    private Location requested;
    private Boolean cancelled;
    @org.bukkit.event.EventHandler(priority=org.bukkit.event.EventPriority.MONITOR)
    public void observed(org.bukkit.event.entity.CreatureSpawnEvent event){
        if(requested!=null && event.getEntity() instanceof Husk && event.getLocation().getWorld()==requested.getWorld()
                && event.getLocation().distanceSquared(requested)<.001)cancelled=event.isCancelled();
    }
    private final List<BlockState> old=new ArrayList<>();
    private final Map<World,Location> pads=new LinkedHashMap<>();
    private boolean restart;
    private Object guard;
    private AshenRPG core;
    @Override public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.sanctuary") && "127.0.0.1".equals(Bukkit.getIp())
                        && Bukkit.getOnlinePlayers().isEmpty(),"sandbox");
                core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                Bukkit.getPluginManager().registerEvents(this,this);
                guard=field(field(field(core.getCombat(),"skills"),"valthera"),"sanctuary");
                restart=Boolean.getBoolean("qa.restart");
                prepare(TowerPortal.HOME);
                for(var r:TowerPortal.Route.values())if(r.origin.world().equals(TowerPortal.HUB))
                    prepare(r.destination(new TowerPortal.Arch(TowerPortal.RETURN.world(),95,66,175)));
                check(pads.size()==9,"expected worlds");
                Bukkit.getScheduler().runTaskLater(this,this::inspect,20);
            }catch(Throwable e){finish(e);}
        },40);
    }
    private void prepare(TowerPortal.Arch a){
        World w=Objects.requireNonNull(Bukkit.getWorld(a.world()));
        check(w.getWorldType()==WorldType.FLAT,"flat");
        var loc=new Location(w,a.x()+.5,a.y(),a.z()+.5);
        if(restart){
            check(w.isChunkLoaded(a.x()>>4,a.z()>>4),"not loaded by startup "+a.world());
            check(w.getPluginChunkTickets(a.x()>>4,a.z()>>4).contains(core),"startup ticket "+a.world());
            pads.put(w,loc);
            return;
        }
        for(int i=-1;i<=1;i++){
            var block=loc.clone().add(0,i,0).getBlock();
            check(!block.getState().getClass().getName().contains("Container"),"fixture");
            old.add(block.getState());
            block.setType(i<0?Material.GOLD_BLOCK:Material.AIR,false);
        }
        pads.put(w,loc);

    }
    private Location resolve(World w,boolean trained){
        return (Location)call(guard,"resolve",new Class[]{World.class,boolean.class},w,trained);
    }
    private boolean spawn(Location at,SpawnReason reason){
        var w=at.getWorld();
        boolean loaded=w.isChunkLoaded(at.getBlockX()>>4,at.getBlockZ()>>4);
        // Only the QA probe creates empty flat control chunks. The resolver must never generate one.
        check(at.getChunk().isLoaded(),"control chunk");
        requested=at;
        cancelled=null;
        var h=at.getWorld().spawn(at,Husk.class,reason,false,e->e.setAI(false));
        try{
            getLogger().info("sanctuary-spawn="+w.getName()+" x="+at.getX()+" reason="+reason+" preloaded="+loaded+" cancelled="+cancelled+" valid="+h.isValid());
            check(cancelled!=null && cancelled!=h.isValid(),"event versus host");
            return h.isValid();
        }finally{requested=null;h.remove();}
    }
    private void inspect(){
        try{
            World hub=Bukkit.getWorld(TowerPortal.HUB);
            var home=pads.get(hub);
            if(!restart){
                check(home.equals(resolve(hub,false)),"seed home");
                getLogger().info("sanctuary-prepared="+pads.size());
                getLogger().info("sanctuary-finished");
                return;
            }
            for(var entry:pads.entrySet()){
                World w=entry.getKey();Location at=entry.getValue();
                check(at.getChunk().getPluginChunkTickets().contains(core),"missing ticket "+w.getName());
                check(at.equals(resolve(w,true)) && home.equals(resolve(w,false)),"wrong pad "+w.getName());
                var site=at.clone().add(0,5,0);
                check(!spawn(site,SpawnReason.NATURAL) && spawn(site,SpawnReason.CUSTOM),"spawn inside "+w.getName());
                if(w!=hub){
                    var head=at.clone().add(0,1,0).getBlock();
                    head.setType(Material.STONE,false);
                    check(home.equals(resolve(w,true)),"head");
                    head.setType(Material.AIR,false);
                    var base=at.clone().subtract(0,1,0).getBlock();
                    base.setType(Material.STONE,false);
                    check(home.equals(resolve(w,true)),"marker");
                    var backup=home.getBlock();
                    backup.setType(Material.STONE,false);
                    check(resolve(w,true)==null && resolve(w,false)==null && resolve(hub,true)==null,"unsafe fallback");
                    backup.setType(Material.AIR,false);
                    check(home.equals(resolve(w,true)),"fallback restored");
                    base.setType(Material.GOLD_BLOCK,false);
                    check(at.equals(resolve(w,true)),"repaired");
                }
                if(TowerPortal.FLOORS.contains(w.getName()))
                    check(spawn(site.clone().add(130,0,0),SpawnReason.NATURAL),"wild "+w.getName());
                getLogger().info("sanctuary-pad="+w.getName()+" xyz="+at.getX()+","+at.getY()+","+at.getZ());
            }
            getLogger().info("sanctuary-verified");
            getLogger().info("sanctuary-blocked=8");
            finish(null);
        }catch(Throwable e){finish(e);}
    }
    private void finish(Throwable error){
        try{
            for(var state:old)check(state.update(true,false),"restore");
            getLogger().info("sanctuary-restored="+old.size());
        }catch(Throwable e){getLogger().log(java.util.logging.Level.SEVERE,"sanctuary-failed",e);}
        if(error!=null)getLogger().log(java.util.logging.Level.SEVERE,"sanctuary-failed",error);
        getLogger().info("sanctuary-finished");
    }
}

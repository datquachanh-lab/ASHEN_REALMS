package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.TowerPortal.Arch;
import com.ashenrealms.rpg.world.valthera.Valthera;
import java.util.*;
import org.bukkit.*;
import org.bukkit.entity.*;
import org.bukkit.event.*;
import org.bukkit.event.entity.*;
import org.bukkit.event.world.WorldLoadEvent;
import org.bukkit.event.world.WorldUnloadEvent;

/** Only use existing arrival pads. Do not load chunks in a death handler. */
final class TowerSanctuary implements Listener,AutoCloseable {
    private final PaperCombat combat;
    private final Valthera rules;
    private final Map<UUID,Arch> held=new HashMap<>();
    private boolean closed;
    TowerSanctuary(PaperCombat combat,Valthera rules){
        this.combat=combat;
        this.rules=rules;
    }
    static Arch pad(String world,Valthera rules){
        if(TowerPortal.HUB.equals(world))return TowerPortal.HOME;
        if(TowerPortal.FINALE.equals(world))return TowerPortal.Route.ETERNAL.destination(null);
        if(TowerPortal.RETURN.world().equals(world)){
            var w=rules.waystone();
            return new Arch(world,w.x(),w.y(),w.z());
        }
        return TowerPortal.upperTown(world);
    }
    static boolean safe(String world,double x,double z,Valthera rules,boolean reset){
        if(!Double.isFinite(x) || !Double.isFinite(z))return false;
        if(TowerPortal.HUB.equals(world) || TowerPortal.FINALE.equals(world))return true;
        if(TowerPortal.RETURN.world().equals(world)){
            var point=new Valthera.Point(x,z);
            return reset?rules.resetAggro(point):rules.inCity(point);
        }
        var a=TowerPortal.upperTown(world);
        return a!=null && Math.hypot(x-a.x(),z-a.z())<=(reset?125:120);
    }
    private boolean active(World w){
        return !closed && combat.dawnwatchEnabled() && combat.managed(w);
    }
    boolean protectedAt(Location at,boolean reset){
        World w=at.getWorld();
        return active(w) && safe(w.getName(),at.getX(),at.getZ(),rules,reset);
    }
    @EventHandler(priority=EventPriority.HIGHEST,ignoreCancelled=true)
    public void spawn(CreatureSpawnEvent e){
        switch(e.getSpawnReason()){
            case NATURAL, PATROL, RAID, REINFORCEMENTS, VILLAGE_INVASION, JOCKEY, MOUNT, SLIME_SPLIT,
                 SPAWNER, TRIAL_SPAWNER, NETHER_PORTAL, DROWNED, LIGHTNING, SILVERFISH_BLOCK, ENDER_PEARL -> {
                if(protectedAt(e.getLocation(),false))e.setCancelled(true);
            }
            default -> { }
        }
    }
    @EventHandler(priority=EventPriority.HIGHEST,ignoreCancelled=true)
    public void target(EntityTargetLivingEntityEvent e){
        if(e.getTarget() instanceof Player p && e.getEntity() instanceof Enemy
                && (protectedAt(p.getLocation(),true) || protectedAt(e.getEntity().getLocation(),true)))
            e.setCancelled(true);
    }
    void start(){
        Bukkit.getPluginManager().registerEvents(this,combat.plugin);
        Bukkit.getScheduler().runTask(combat.plugin,()->{
            if(!closed)Bukkit.getWorlds().forEach(this::warm);
        });
    }
    @EventHandler public void load(WorldLoadEvent e){warm(e.getWorld());}
    @EventHandler(priority=EventPriority.MONITOR,ignoreCancelled=true)
    public void unload(WorldUnloadEvent e){held.remove(e.getWorld().getUID());}
    private void warm(World world){
        if(!active(world))return;
        var a=pad(world.getName(),rules);
        UUID id=world.getUID();
        if(a==null || held.containsKey(id))return;
        int x=a.x()>>4,z=a.z()>>4;
        world.getChunkAtAsync(x,z,false).thenAccept(chunk->{
            if(chunk==null || closed || !combat.plugin.isEnabled())return;
            Bukkit.getScheduler().runTask(combat.plugin,()->{
                if(!active(world) || Bukkit.getWorld(id)!=world || held.containsKey(id)
                        || !world.isChunkLoaded(x,z) || landing(world)==null)return;
                if(world.addPluginChunkTicket(x,z,combat.plugin))held.put(id,a);
            });
        }).exceptionally(error->{
            combat.plugin.getLogger().warning("Sanctuary unavailable "+a.world()+" "+error);
            return null;
        });
    }
    private Location landing(World world){
        if(world==null || !active(world))return null;
        var a=pad(world.getName(),rules);
        if(a==null)return null;
        var at=new Location(world,a.x()+.5,a.y(),a.z()+.5);
        return protectedAt(at,false) && TrainingGate.safeLanding(at,Material.GOLD_BLOCK,a.world())?at:null;
    }
    Location resolve(World origin,boolean trained){
        if(trained){
            var local=landing(origin);
            if(local!=null)return local;
        }
        return landing(Bukkit.getWorld(TowerPortal.HUB));
    }
    @Override public void close(){
        closed=true;
        HandlerList.unregisterAll(this);
        held.forEach((id,a)->{
            World w=Bukkit.getWorld(id);
            if(w!=null)w.removePluginChunkTicket(a.x()>>4,a.z()>>4,combat.plugin);
        });
        held.clear();
    }
}

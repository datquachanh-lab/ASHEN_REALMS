package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.world.HuntingAtlas.Site;
import org.bukkit.entity.Player;
import org.bukkit.event.*;
import org.bukkit.event.player.*;
import org.bukkit.event.entity.PlayerDeathEvent;
import org.bukkit.event.server.ServerLoadEvent;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import java.util.concurrent.TimeUnit;

/** No shared waypoints. Only immutable samples cross from Paper into the async render event. */
public final class MapNavigation implements Listener {
    private static final Map<Player,Track> active=Collections.synchronizedMap(new IdentityHashMap<>());
    private record Track(MapRoute route,long expires){}
    private static volatile boolean enabled;
    private final JavaPlugin core;
    public MapNavigation(JavaPlugin core){this.core=core;}

    static String hint(String name,List<Site> points){
        if(points.isEmpty())return name;
        var next=points.getFirst();
        return (enabled?"Bản đồ · ":"")+name+" · Mốc X "+next.x()+" Z "+next.z();
    }
    static void show(Player p,List<Site> points,boolean complete,boolean temporary){
        if(!enabled || points.isEmpty())return;
        var pos=p.getLocation();
        active.put(p,new Track(new MapRoute(pos.getBlockX(),pos.getBlockZ(),points,complete),
                System.nanoTime()+TimeUnit.SECONDS.toNanos(temporary?300:120)));
    }
    public static void stop(Player p){active.remove(p);}
    public static void close(){enabled=false;active.clear();}
    @EventHandler public void quit(PlayerQuitEvent e){stop(e.getPlayer());}
    @EventHandler public void world(PlayerChangedWorldEvent e){stop(e.getPlayer());}
    @EventHandler(priority=EventPriority.MONITOR,ignoreCancelled=true)
    public void death(PlayerDeathEvent e){stop(e.getEntity());}
    @EventHandler(priority=EventPriority.MONITOR,ignoreCancelled=true)
    public void move(PlayerMoveEvent e){
        if(!e.hasChangedBlock())return;
        var p=e.getPlayer();
        Track prior=active.get(p);
        if(prior==null)return;
        var to=e.getTo();
        var route=prior.route;
        if(to==null || e.getFrom().getWorld()!=to.getWorld() || System.nanoTime()-prior.expires>=0){stop(p);return;}
        active.put(p,new Track(new MapRoute(to.getBlockX(),to.getBlockZ(),route.points(),route.endsAtGoal()),prior.expires));
    }

    @EventHandler(priority=EventPriority.MONITOR)
    public void ready(ServerLoadEvent loaded){
        if(loaded.getType()!=ServerLoadEvent.LoadType.STARTUP)return;
        var manager=core.getServer().getPluginManager();
        var plugin=manager.getPlugin("NMinimap");
        if(plugin==null || !plugin.isEnabled() || !"1.0.9-quickfix-3".equals(plugin.getPluginMeta().getVersion())){
            core.getLogger().warning("GPS unavailable, keeping coordinate hints");
            return;
        }
        try{
            var loader=plugin.getClass().getClassLoader();
            var type=loader.loadClass("su.nezushin.nminimap.api.events.AsyncMapRenderEvent").asSubclass(Event.class);
            var viewer=type.getMethod("getPlayer");
            var identity=viewer.getReturnType().getMethod("getPlayer");
            var scale=viewer.getReturnType().getMethod("getScale");
            var data=type.getMethod("getMapData");
            var replace=type.getMethod("setMapData",byte[].class);
            var size=loader.loadClass("su.nezushin.nminimap.util.config.Config").getField("mapPixelSize");
            manager.registerEvent(type,this,EventPriority.HIGHEST,(listener,event)->{
                if(!enabled || active.isEmpty() || !type.isInstance(event))return;
                try{
                    Object session=viewer.invoke(event);
                    Object key=identity.invoke(session);
                    Track track=active.get(key);
                    if(track==null || System.nanoTime()-track.expires>=0)return;
                    byte[] buffer=(byte[])data.invoke(event);
                    byte[] result=track.route.paint(buffer,(Integer)scale.invoke(session),size.getInt(null));
                    if(active.get(key)==track && result!=buffer)replace.invoke(event,(Object)result);
                }catch(ReflectiveOperationException|RuntimeException failure){
                    close();
                    core.getLogger().warning("GPS disabled after incompatible map event: "+failure.getClass().getSimpleName());
                }
            },core,true);
            enabled=true;
            core.getServer().getScheduler().runTaskTimer(core,()->{
                long now=System.nanoTime();
                synchronized(active){active.values().removeIf(t->now-t.expires>=0);}
            },40L,40L);
            core.getLogger().info("GPS ready on NMinimap render event");
        }catch(ReflectiveOperationException|LinkageError|RuntimeException ex){
            core.getLogger().warning("GPS unavailable, keeping coordinate hints: "+ex.getClass().getSimpleName());
        }
    }
}

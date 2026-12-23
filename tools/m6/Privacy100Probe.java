package qa;

import java.lang.reflect.Proxy;
import java.nio.file.Path;
import java.util.*;
import org.bukkit.*;
import org.bukkit.entity.Player;
import org.bukkit.plugin.java.JavaPlugin;
import su.nezushin.nminimap.api.events.AsyncMarkerRenderEvent;
import su.nezushin.nminimap.listeners.MarkerListener;
import su.nezushin.nminimap.markers.impl.LocationMarker;
import su.nezushin.nminimap.player.NMapPlayer;
import su.nezushin.nminimap.util.config.Config;

public final class Privacy100Probe extends JavaPlugin {
    static void check(boolean ok,String key){if(!ok)throw new AssertionError(key);}
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{verify();}catch(Throwable e){getLogger().log(java.util.logging.Level.SEVERE,"privacy100 failed",e);}
        },45);
    }
    static Player create(World world,String name,int x) {
        UUID id=UUID.randomUUID();
        return (Player)Proxy.newProxyInstance(Player.class.getClassLoader(),new Class<?>[]{Player.class},
                (o,m,a)->switch(m.getName()){
                    case "getWorld" -> world;
                    case "getName" -> name;
                    case "getUniqueId" -> id;
                    case "getLocation" -> new Location(world,x,100,0);
                    case "getGameMode" -> GameMode.SURVIVAL;
                    case "hasPotionEffect","hasPermission" -> false;
                    case "equals" -> o==a[0];
                    case "hashCode" -> System.identityHashCode(o);
                    default -> throw new AssertionError(m);
                });
    }

    void verify() throws Exception {
        check(Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_privacy100","server"))
            && Bukkit.isPrimaryThread() && Bukkit.getIp().equals("127.0.0.1")
            && Bukkit.getPort()==25755 && Bukkit.getOnlinePlayers().isEmpty(),"sandbox");
        boolean restricted=Config.anotherPlayerMarker.isEmpty();
        check(restricted!=Config.allowMobRadar,"radar");
        var listener=Arrays.stream(AsyncMarkerRenderEvent.getHandlerList().getRegisteredListeners())
                .map(l->l.getListener()).filter(MarkerListener.class::isInstance)
                .map(MarkerListener.class::cast).findFirst().orElseThrow();
        var names=new TreeSet<String>();
        Config.staticMarkers.forEach(entry->names.add(entry.world()));
        check(names.size()==9 && Config.staticMarkers.size()==24,"public markers");
        int others=0,publicSites=0,owners=0;
        for(String name:names){
            check(Bukkit.getWorld(name)!=null,name);
            var peers=new ArrayList<Player>();
            World w=(World)Proxy.newProxyInstance(World.class.getClassLoader(),new Class<?>[]{World.class},
                    (o,m,a)->switch(m.getName()){
                        case "getName" -> name;
                        case "getPlayers" -> {
                            check(!restricted,"peer enumeration");
                            yield List.copyOf(peers);
                        }
                        case "equals" -> o==a[0];
                        case "hashCode" -> System.identityHashCode(o);
                        default -> throw new AssertionError(m);
                    });
            var viewer=create(w,"MapViewer",0);
            peers.add(viewer);
            peers.add(create(w,"Nearby",6));
            peers.add(create(w,"Outside",130));
            // Never call the preference setter: it schedules a persistent player write.
            var profile=new NMapPlayer(){@Override public boolean isRadarEnabled(){return true;}};
            profile.setPlayer(viewer);
            var event=new AsyncMarkerRenderEvent(profile);
            listener.anotherPlayers(event);
            var markers=event.getMarkers();
            check(markers.size()==(restricted?0:1),"peer count");
            if(!restricted){
                var point=(LocationMarker)markers.getFirst();
                check(point.getLocation().getBlockX()==6 && point.getIcon().equals("player_small"),"nearby");
            }
            others+=markers.size();
            markers.clear();
            if(restricted){
                listener.entityRadar(event);
                check(markers.isEmpty(),"entity markers");
            }
            listener.mapOwner(event);
            check(markers.size()==1 && markers.getFirst().getIcon().equals("player"),"self");
            owners+=markers.size();
            markers.clear();
            listener.staticMarkers(event);
            int expected=name.equals("world_nexus")?9:name.equals("world_eternal_nexus")?1:2;
            check(markers.size()==expected,"map "+name);
            publicSites+=markers.size();
        }
        getLogger().info("privacy100 peers="+others+" owners="+owners+" landmarks="+publicSites);
    }
}

package qa;

import com.ashenrealms.rpg.world.valthera.Valthera;
import com.ashenrealms.rpg.AshenRPG;
import org.bukkit.*;
import org.bukkit.entity.Player;
import org.bukkit.plugin.java.JavaPlugin;
import su.nezushin.nminimap.NMinimap;
import su.nezushin.nminimap.api.events.AsyncMarkerRenderEvent;
import su.nezushin.nminimap.listeners.MarkerListener;
import su.nezushin.nminimap.markers.impl.LocationMarker;
import su.nezushin.nminimap.player.NMapPlayer;
import su.nezushin.nminimap.util.config.Config;
import java.nio.file.*;
import java.lang.reflect.Proxy;
import java.util.*;

public final class Landmarks110Probe extends JavaPlugin {
    static void check(boolean ok,String tag){if(!ok)throw new AssertionError(tag);}
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{verify();}catch(Throwable e){ getLogger().log(java.util.logging.Level.SEVERE,"landmarks110 failure",e); }
        },50);
    }
    static String signature(String icon,Location l){
        return icon+" "+l.getBlockX()+" "+l.getBlockY()+" "+l.getBlockZ();
    }
    private void verify() throws Exception {
        Path cwd=Path.of("").toRealPath();
        boolean atlas=cwd.endsWith(Path.of(".runtime_sandbox","m4_map123","server"));
        int sites=atlas?46:30;
        check((atlas || cwd.endsWith(Path.of(".runtime_sandbox","m4_landmarks110","server"))
                || cwd.endsWith(Path.of(".runtime_sandbox","m4_summit110b","server")))
                && Bukkit.isPrimaryThread() && Bukkit.getIp().equals("127.0.0.1")
                && Bukkit.getPort()==(atlas?25757:25755) && Bukkit.getOnlinePlayers().isEmpty(),"sandbox");
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        var site=Class.forName("com.ashenrealms.rpg.listeners.ValtheraGivers",false,core.getClass().getClassLoader())
                .getDeclaredMethod("site",World.class,Valthera.Giver.class);
        site.setAccessible(true);
        var expected=new TreeMap<String,Set<String>>();
        for(String line:Files.readAllLines(Path.of("routes.txt"))){
            String[] p=line.split(" ");
            World w=Objects.requireNonNull(Bukkit.getWorld(p[2]),p[2]);
            int x=Integer.parseInt(p[3]),y=Integer.parseInt(p[4]),z=Integer.parseInt(p[5]);
            check(w.isChunkGenerated(x>>4,z>>4) && w.loadChunk(x>>4,z>>4,false),line);
            if(p[0].startsWith("npc_")){
                var at=(Location)site.invoke(null,w,new Valthera.Giver(p[0],"Smith",x,y,z));
                check(at!=null && at.getBlockX()==x && at.getBlockZ()==z && at.getBlockY()==y,line+" "+at);
            }else{
                check(w.getBlockAt(x,y,z).isPassable() && w.getBlockAt(x,y+1,z).isPassable(),line);
            }
            check(expected.computeIfAbsent(p[2],k->new HashSet<>()).add(
                    signature(p[1],new Location(w,x,y,z))),"duplicate");
        }
        check(expected.size()==9 && Config.staticMarkers.size()==sites,"world or marker count");
        var listener=Arrays.stream(AsyncMarkerRenderEvent.getHandlerList().getRegisteredListeners())
                .map(l->l.getListener()).filter(MarkerListener.class::isInstance)
                .map(MarkerListener.class::cast).findFirst().orElseThrow();
        var manager=NMinimap.getInstance().getMarkerManager();
        var id=UUID.randomUUID();
        int count=0;
        for(var entry:expected.entrySet()){
            World w=Bukkit.getWorld(entry.getKey());
            var view=new Location(w,17.5,100,-8.5);
            Player player=(Player)Proxy.newProxyInstance(Player.class.getClassLoader(),new Class<?>[]{Player.class},
                (o,m,a)->switch(m.getName()){
                    case "getName" -> "Landmarks110";
                    case "getUniqueId" -> id;
                    case "getWorld" -> w;
                    case "getLocation" -> view.clone();
                    default -> throw new AssertionError(m);
                });
            var profile=new NMapPlayer();
            profile.setPlayer(player);
            var event=new AsyncMarkerRenderEvent(profile);
            listener.staticMarkers(event);
            for(var item:event.getMarkers()){
                var location=((LocationMarker)item).getLocation();
                String icon=item.getIcon();
                check(manager.hasMarker(icon),icon);
                check(entry.getValue().remove(signature(icon,location)),entry.getKey()+" "+icon);
                int[] pos=item.getPositionOnMap(profile);
                check(pos[0]==2*(location.getBlockX()-view.getBlockX()) &&
                        pos[1]==2*(location.getBlockZ()-view.getBlockZ()),"offset");
                count++;
            }
            check(entry.getValue().isEmpty(),entry.toString());
        }
        check(count==sites,"coverage");
        getLogger().info((atlas?"atlas123":"landmarks110")+" checked "+sites+" sites in 9 worlds");
    }
}

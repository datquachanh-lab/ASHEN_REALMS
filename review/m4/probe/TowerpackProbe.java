package qa;

import java.net.*;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;
import org.bukkit.Bukkit;
import org.bukkit.entity.Player;
import org.bukkit.event.player.PlayerResourcePackStatusEvent;
import org.bukkit.event.player.PlayerResourcePackStatusEvent.Status;
import org.bukkit.plugin.java.JavaPlugin;
import static qa.BossHealthProbe.*;

public final class TowerpackProbe extends JavaPlugin {
    final UUID pack=UUID.fromString("30de609c-35c7-4552-9cba-2869057674e5");
    final UUID owner=UUID.randomUUID();
    final List<Object[]> calls=new ArrayList<>();
    Player viewer(String host){
        return (Player)java.lang.reflect.Proxy.newProxyInstance(Player.class.getClassLoader(),new Class<?>[]{Player.class},(p,m,a)->switch(m.getName()){
            case "getUniqueId" -> owner;
            case "getAddress" -> new InetSocketAddress(host,12345);
            case "isOnline" -> true;
            case "addResourcePack" -> {calls.add(a);yield null;}
            case "equals" -> p==a[0];
            case "hashCode" -> System.identityHashCode(p);
            default -> throw new UnsupportedOperationException(m.getName());
        });
    }
    public void onEnable(){Bukkit.getScheduler().runTaskLater(this,this::measure,80);}
    void measure(){
        try{
            check(Boolean.getBoolean("qa.towerpack")&&Bukkit.getOnlinePlayers().isEmpty()&&Bukkit.getIp().equals("127.0.0.1"),"sandbox");
            var adapter=Bukkit.getPluginManager().getPlugin("ValtheraVisuals");
            var offer=adapter.getClass().getDeclaredMethod("offer",Player.class);
            offer.setAccessible(true);
            var status=adapter.getClass().getMethod("status",PlayerResourcePackStatusEvent.class);
            var loaded=(Set<?>)field(adapter,"loaded");
            offer.invoke(adapter,viewer("192.0.2.1"));
            check(calls.isEmpty(),"remote");
            for(Status failure:List.of(Status.DECLINED,Status.FAILED_DOWNLOAD,Status.INVALID_URL,Status.FAILED_RELOAD,Status.DISCARDED)){
                var p=viewer("127.0.0.1");
                status.invoke(adapter,new PlayerResourcePackStatusEvent(p,pack,Status.SUCCESSFULLY_LOADED));
                check(loaded.isEmpty(),"unsolicited");
                int start=calls.size();
                offer.invoke(adapter,p);offer.invoke(adapter,p);
                check(calls.size()==start+1,"offer count");
                var call=calls.getLast();
                check(pack.equals(call[0])&&Boolean.FALSE.equals(call[4]),"pack ID or mandatory");
                status.invoke(adapter,new PlayerResourcePackStatusEvent(p,UUID.randomUUID(),Status.SUCCESSFULLY_LOADED));
                for(var phase:List.of(Status.ACCEPTED,Status.DOWNLOADED)){
                    status.invoke(adapter,new PlayerResourcePackStatusEvent(p,pack,phase));
                    check(loaded.isEmpty(),"early display");
                }
                if(failure==Status.DISCARDED){
                    status.invoke(adapter,new PlayerResourcePackStatusEvent(p,pack,Status.SUCCESSFULLY_LOADED));
                    check(loaded.contains(p)&&!loaded.contains(viewer("127.0.0.1")),"session");
                }
                status.invoke(adapter,new PlayerResourcePackStatusEvent(p,pack,failure));
                status.invoke(adapter,new PlayerResourcePackStatusEvent(p,pack,Status.SUCCESSFULLY_LOADED));
                offer.invoke(adapter,p);
                check(loaded.isEmpty()&&calls.size()==start+1,"late success or repeat");
                getLogger().info("towerpack-state "+failure);
            }
            Bukkit.getScheduler().runTaskAsynchronously(this,()->{
                try{
                    var expected=Files.readAllBytes(Path.of("plugins/BetterModel/build.zip"));
                    var url=URI.create((String)calls.getFirst()[1]);
                    check("127.0.0.1".equals(url.getHost())&&"http".equals(url.getScheme()),"nonlocal endpoint");
                    for(var call:calls)check(call[1].equals(url.toString())&&Arrays.equals((byte[])call[2],
                            MessageDigest.getInstance("SHA-1").digest(expected)),"digest");
                    var c=(HttpURLConnection)url.toURL().openConnection(Proxy.NO_PROXY);
                    c.setInstanceFollowRedirects(false);
                    c.setReadTimeout(4000);c.setConnectTimeout(2000);
                    check(c.getResponseCode()==200&&"application/zip".equals(c.getContentType()),"response");
                    try(var in=c.getInputStream()){check(Arrays.equals(expected,in.readAllBytes()),"content");}
                    c.disconnect();
                    getLogger().info("towerpack-verified warm="+Boolean.getBoolean("qa.warm")+" bytes="+expected.length);
                }catch(Throwable ex){fail(ex);}
                finally{getLogger().info("towerpack-finished");}
            });
        }catch(Throwable ex){fail(ex);getLogger().info("towerpack-finished");}
    }
    void fail(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"towerpack-failed",t);}
}

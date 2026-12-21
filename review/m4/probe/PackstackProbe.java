package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.gui.RoyalUi;
import java.net.*;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;
import org.bukkit.Bukkit;
import org.bukkit.entity.Player;
import org.bukkit.event.player.*;
import org.bukkit.event.player.PlayerResourcePackStatusEvent.Status;
import org.bukkit.inventory.InventoryView;
import org.bukkit.plugin.java.JavaPlugin;
import static qa.BossHealthProbe.*;

/** Synthetic status events on the live Paper plugins. No login, renderer or client download. */
public final class PackstackProbe extends JavaPlugin {
    final UUID tower=UUID.fromString("30de609c-35c7-4552-9cba-2869057674e5");
    final UUID royal=RoyalUi.REGALIA_PACK;
    final UUID owner=UUID.randomUUID();
    final List<Object[]> calls=new ArrayList<>();
    final RoyalUi ui=new RoyalUi();
    JavaPlugin visuals;
    Set<?> loaded;
    int checks;

    Player viewer(){
        var top=Bukkit.createInventory(null,9);
        var view=java.lang.reflect.Proxy.newProxyInstance(InventoryView.class.getClassLoader(),
                new Class<?>[]{InventoryView.class},(p,m,a)->{
                    if(m.getName().equals("getTopInventory"))return top;
                    throw new UnsupportedOperationException(m.getName());
                });
        return (Player)java.lang.reflect.Proxy.newProxyInstance(Player.class.getClassLoader(),new Class<?>[]{Player.class},(p,m,a)->switch(m.getName()){
            case "getUniqueId" -> owner;
            case "getAddress" -> new InetSocketAddress("127.0.0.1",12345);
            case "isOnline" -> true;
            case "getOpenInventory" -> view;
            case "addResourcePack" -> {calls.add(a);yield null;}
            case "equals" -> p==a[0];
            case "hashCode" -> System.identityHashCode(p);
            default -> throw new UnsupportedOperationException(m.getName());
        });
    }
    void expect(Player p,boolean uiReady,boolean mobReady,String phase){
        check(RoyalUi.regalia(p)==uiReady&&loaded.contains(p)==mobReady,phase);
        checks++;
    }
    void signal(Player p,UUID id,Status state,boolean uiReady,boolean mobReady)throws Exception{
        var event=new PlayerResourcePackStatusEvent(p,id,state);
        ui.status(event);
        visuals.getClass().getMethod("status",PlayerResourcePackStatusEvent.class).invoke(visuals,event);
        expect(p,uiReady,mobReady,id+" "+state);
    }
    public void onEnable(){Bukkit.getScheduler().runTaskLater(this,this::measure,100);}
    void measure(){
        try{
            check(Boolean.getBoolean("qa.packstack")&&Bukkit.getOnlinePlayers().isEmpty()&&Bukkit.getIp().equals("127.0.0.1"),"sandbox");
            visuals=(JavaPlugin)Bukkit.getPluginManager().getPlugin("ValtheraVisuals");
            var appearance=((AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG")).getAppearance();
            var url=URI.create(appearance.regaliaUrl());
            var hash=HexFormat.of().parseHex(appearance.regaliaSha1());
            check(!tower.equals(royal),"IDs");
            var offer=visuals.getClass().getDeclaredMethod("offer",Player.class);
            offer.setAccessible(true);
            loaded=(Set<?>)field(visuals,"loaded");
            for(boolean uiFirst:List.of(true,false)){
                for(Status end:List.of(Status.DECLINED,Status.FAILED_DOWNLOAD,Status.INVALID_URL,Status.FAILED_RELOAD,Status.DISCARDED)){
                    var p=viewer();
                    expect(p,false,false,"new session");
                    int count=calls.size();
                    offer.invoke(visuals,p);
                    check(calls.size()==count+1&&tower.equals(calls.getLast()[0])&&Boolean.FALSE.equals(calls.getLast()[4]),"offer");
                    UUID first=uiFirst?royal:tower, second=uiFirst?tower:royal;
                    signal(p,first,Status.SUCCESSFULLY_LOADED,uiFirst,!uiFirst);
                    signal(p,second,Status.ACCEPTED,uiFirst,!uiFirst);
                    signal(p,second,Status.DOWNLOADED,uiFirst,!uiFirst);
                    if(end==Status.DISCARDED)signal(p,second,Status.SUCCESSFULLY_LOADED,true,true);
                    signal(p,second,end,uiFirst,!uiFirst);
                    signal(p,UUID.randomUUID(),Status.DISCARDED,uiFirst,!uiFirst);
                    expect(viewer(),false,false,"different session same UUID");
                    var quit=new PlayerQuitEvent(p,net.kyori.adventure.text.Component.empty(),PlayerQuitEvent.QuitReason.DISCONNECTED);
                    ui.quit(quit);
                    visuals.getClass().getMethod("quit",PlayerQuitEvent.class).invoke(visuals,quit);
                    expect(p,false,false,"quit");
                    getLogger().info("packstack-state first="+(uiFirst?"regalia":"tower")+" other="+end);
                }
            }
            Bukkit.getScheduler().runTaskAsynchronously(this,()->{
                try{
                    verify(url,hash,"plugins/AshenRPG/AshenRoyalRegalia.zip");
                    var call=calls.getFirst();
                    verify(URI.create((String)call[1]),(byte[])call[2],"plugins/BetterModel/build.zip");
                    getLogger().info("packstack-verified warm="+Boolean.getBoolean("qa.warm")+" checks="+checks);
                }catch(Throwable ex){fail(ex);}
                finally{getLogger().info("packstack-finished");}
            });
        }catch(Throwable ex){fail(ex);getLogger().info("packstack-finished");}
    }
    void verify(URI url,byte[] hash,String name)throws Exception{
        check("127.0.0.1".equals(url.getHost())&&"http".equals(url.getScheme()),"nonlocal endpoint");
        byte[] expected=Files.readAllBytes(Path.of(name));
        check(Arrays.equals(hash,MessageDigest.getInstance("SHA-1").digest(expected)),"pack digest");
        var c=(HttpURLConnection)url.toURL().openConnection(Proxy.NO_PROXY);
        c.setInstanceFollowRedirects(false);
        c.setReadTimeout(6000);c.setConnectTimeout(2000);
        try{
            check(c.getResponseCode()==200,"response");
            try(var in=c.getInputStream()){
                check(Arrays.equals(expected,in.readNBytes(expected.length+1)),"content");
            }
            getLogger().info("packstack-bytes "+name+" "+HexFormat.of().formatHex(hash));
        }finally{c.disconnect();}
    }
    void fail(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"packstack-failed",t);}
}

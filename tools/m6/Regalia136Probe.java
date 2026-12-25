package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.gui.RoyalUi;
import org.bukkit.Bukkit;
import org.bukkit.entity.Player;
import org.bukkit.event.player.PlayerResourcePackStatusEvent;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.Path;
import java.util.*;
import static org.bukkit.event.player.PlayerResourcePackStatusEvent.Status.*;

/** Drive the actual Core listener with isolated synthetic event subjects. No logins or downloads. */
public final class Regalia136Probe extends JavaPlugin {
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,this::verify,55L);
    }
    static void check(boolean valid,String message){
        if(!valid)throw new IllegalStateException(message);
    }
    private Player viewer(){
        return (Player)java.lang.reflect.Proxy.newProxyInstance(Player.class.getClassLoader(),
                new Class<?>[]{Player.class},(self,method,args)->{
                    if(method.getName().equals("isOnline"))return true;
                    throw new UnsupportedOperationException(method.getName());
                });
    }
    private void verify(){
        check(Path.of("").toAbsolutePath().normalize().endsWith(Path.of(".runtime_sandbox","m4_regalia136","server"))
                && Bukkit.getIp().equals("127.0.0.1") && Bukkit.getPort()==25757 && Bukkit.getOnlinePlayers().isEmpty(),"sandbox");
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        var submitted=Bukkit.getServer().getServerResourcePack();
        var id=UUID.fromString("5df85311-c7d8-45cc-b2bd-71caf0decd39");
        check(submitted!=null && id.equals(submitted.getId()) && core.isRegaliaPack(id)
                && !core.isRegaliaPack(RoyalUi.REGALIA_PACK) && core.expeditionUrl()==null
                && core.getAppearance()==null && RoyalUi.HUNT_SHA1.equals(core.regaliaContentHash()),"pack selection");
        var handlers=Arrays.stream(PlayerResourcePackStatusEvent.getHandlerList().getRegisteredListeners())
                .filter(h->h.getPlugin()==core && h.getListener() instanceof RoyalUi).toList();
        check(handlers.size()==1,"UI listener");
        var listener=(RoyalUi)handlers.getFirst().getListener();
        var a=viewer();
        var b=viewer();
        listener.status(new PlayerResourcePackStatusEvent(a,RoyalUi.REGALIA_PACK,SUCCESSFULLY_LOADED));
        check(!RoyalUi.regalia(a),"wrong ID");
        for(var status:List.of(ACCEPTED,DOWNLOADED,DECLINED,FAILED_DOWNLOAD)){
            listener.status(new PlayerResourcePackStatusEvent(b,id,status));
            check(!RoyalUi.regalia(b),"unexpected UI on "+status);
        }
        listener.status(new PlayerResourcePackStatusEvent(a,id,SUCCESSFULLY_LOADED));
        check(RoyalUi.regalia(a) && !RoyalUi.regalia(b),"viewer isolation");
        listener.status(new PlayerResourcePackStatusEvent(a,UUID.randomUUID(),DECLINED));
        check(RoyalUi.regalia(a),"unrelated response");
        RoyalUi.clear();
        check(!RoyalUi.regalia(a),"cleanup");
        getLogger().info("Regalia136 verified server offer, success, decline and viewer isolation");
    }
}

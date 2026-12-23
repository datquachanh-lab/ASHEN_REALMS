package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.appearance.R4Appearance;
import com.ashenrealms.rpg.listeners.AuthAdmission;
import net.kyori.adventure.text.Component;
import org.bukkit.Bukkit;
import org.bukkit.entity.Player;
import org.bukkit.event.Event;
import org.bukkit.event.player.PlayerJoinEvent;
import org.bukkit.event.player.PlayerQuitEvent;
import org.bukkit.plugin.java.JavaPlugin;
import java.lang.reflect.Proxy;
import java.util.Map;
import java.util.UUID;

/** Only send synthetic join/quit to the two listeners under test. Never signal authentication. */
public final class Visits106Probe extends JavaPlugin {
    static void check(boolean value,String label){
        if(!value)throw new AssertionError(label);
    }
    static Object read(Object o,String name) throws Exception {
        var f=o.getClass().getDeclaredField(name);
        f.setAccessible(true);
        return f.get(o);
    }
    static Player connection(UUID id) {
        return (Player)Proxy.newProxyInstance(Player.class.getClassLoader(),new Class<?>[]{Player.class},
            (obj,m,a)->switch(m.getName()){
                case "getUniqueId" -> id;
                case "equals" -> a[0] instanceof Player p && id.equals(p.getUniqueId());
                case "hashCode" -> id.hashCode();
                case "isOnline" -> false;
                default -> throw new AssertionError(m);
            });
    }
    static void deliver(AshenRPG core,Event e)throws Exception {
        int n=0;
        for(var listener:e.getHandlers().getRegisteredListeners()){
            if(listener.getPlugin()!=core)continue;
            if(listener.getListener() instanceof R4Appearance || listener.getListener() instanceof AuthAdmission){
                listener.callEvent(e);
                n++;
            }
        }
        check(n==2,"listener count");
    }
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{verify();}
            catch(Throwable e){getLogger().log(java.util.logging.Level.SEVERE,"visit check failed",e);}
        },35);
    }
    void verify()throws Exception{
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        check(core.guardedLogin() && Bukkit.getOnlinePlayers().isEmpty(),"isolated auth");
        var r4=core.getAppearance();
        var visits=(Map<?,?>)read(read(r4,"visits"),"visits");
        var gate=(Map<?,?>)read(read(read(core,"admission"),"gate"),"sessions");
        var id=new UUID(0,1);
        var first=connection(id);
        var next=connection(id);
        check(first!=next && first.equals(next),"shared UUID");
        check(gate.isEmpty() && visits.isEmpty(),"precondition");
        deliver(core,new PlayerJoinEvent(first,Component.empty()));
        check(read(visits.get(id),"connection")==first && gate.containsKey(first),"reserved");
        deliver(core,new PlayerJoinEvent(next,Component.empty()));
        deliver(core,new PlayerQuitEvent(first,Component.empty()));
        check(gate.size()==1 && gate.containsKey(next),"guest survived old quit");
        r4.admit(first);
        r4.admit(next);
        var visit=visits.get(id);
        check(read(visit,"connection")==next && !core.authenticated(next),"current guest");
        check(!(boolean)read(visit,"admitted") && read(visit,"view")==null && read(visit,"sent")==null,"guest has no pack");
        deliver(core,new PlayerQuitEvent(next,Component.empty()));
        check(gate.isEmpty() && visits.isEmpty(),"retired");
        getLogger().info("Visits106 checked joins=2 quits=2 early_admissions=0");
    }
}

package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.gui.AshenGuiHolder;
import com.ashenrealms.rpg.gui.BlacksmithGui;
import com.ashenrealms.rpg.listeners.BlacksmithMenuListener;
import net.kyori.adventure.text.Component;
import org.bukkit.Bukkit;
import org.bukkit.entity.Player;
import org.bukkit.event.Event;
import org.bukkit.event.inventory.InventoryCloseEvent;
import org.bukkit.event.player.PlayerQuitEvent;
import org.bukkit.inventory.Inventory;
import org.bukkit.inventory.InventoryView;
import org.bukkit.plugin.java.JavaPlugin;
import java.lang.reflect.Proxy;
import java.nio.file.Path;
import java.util.UUID;

public final class Windows97Probe extends JavaPlugin {
    static void check(boolean condition,String label) {
        if(!condition)throw new AssertionError(label);
    }
    public void onEnable() {
        Bukkit.getScheduler().runTaskLater(this,()->{
            try { verify(); }
            catch(Throwable e){ getLogger().log(java.util.logging.Level.SEVERE,"windows97 failed",e); }
        },35);
    }
    private Player connection(UUID id) {
        return (Player)Proxy.newProxyInstance(Player.class.getClassLoader(),new Class<?>[]{Player.class},
            (obj,m,a)->switch(m.getName()){
                case "getUniqueId" -> id;
                case "equals" -> a[0] instanceof Player p && id.equals(p.getUniqueId());
                case "hashCode" -> id.hashCode();
                default -> throw new AssertionError(m);
            });
    }
    private InventoryCloseEvent close(Player player,Inventory top) {
        var view=(InventoryView)Proxy.newProxyInstance(InventoryView.class.getClassLoader(),
            new Class<?>[]{InventoryView.class},(obj,m,a)->switch(m.getName()){
                case "getTopInventory" -> top;
                case "getPlayer" -> player;
                default -> throw new AssertionError(m);
            });
        return new InventoryCloseEvent(view);
    }
    // Never broadcast synthetic player events to other plugins or gameplay listeners.
    private void deliver(AshenRPG core,Event event) throws Exception {
        int n=0;
        for(var l:event.getHandlers().getRegisteredListeners()){
            if(l.getPlugin()==core && l.getListener() instanceof BlacksmithMenuListener){
                l.callEvent(event);
                n++;
            }
        }
        check(n==1,"smith listener registration");
    }
    private void verify() throws Exception {
        check(Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_windows97","server"))
            && Bukkit.isPrimaryThread() && Bukkit.getIp().equals("127.0.0.1")
            && Bukkit.getPort()==25755 && Bukkit.getOnlinePlayers().isEmpty(),"sandbox");
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        var gui=core.getBlacksmithGui();
        var field=BlacksmithGui.class.getDeclaredField("windows");
        field.setAccessible(true);
        var windows=field.get(gui);
        var opened=windows.getClass().getDeclaredMethod("opened",UUID.class,Object.class,Object.class,
                BlacksmithGui.SessionState.class);
        opened.setAccessible(true);
        var id=UUID.randomUUID();
        var old=connection(id);
        var live=connection(id);
        check(old!=live && old.equals(live),"same UUID");
        var h1=new AshenGuiHolder(AshenGuiHolder.GuiType.BLACKSMITH);
        var h2=new AshenGuiHolder(AshenGuiHolder.GuiType.BLACKSMITH);
        var a=Bukkit.createInventory(h1,54,Component.text("A"));
        var b=Bukkit.createInventory(h2,54,Component.text("B"));
        check(a.getHolder()==h1 && b.getHolder()==h2,"holder identity");
        opened.invoke(windows,id,old,h1,new BlacksmithGui.SessionState());
        opened.invoke(windows,id,old,h2,new BlacksmithGui.SessionState());
        deliver(core,close(old,a));
        check(gui.hasActiveSession(id),"old window removed current");
        deliver(core,close(old,b));
        check(!gui.hasActiveSession(id),"close current");
        opened.invoke(windows,id,live,h2,new BlacksmithGui.SessionState());
        deliver(core,close(old,b));
        check(gui.hasActiveSession(id),"stale connection close");
        deliver(core,new PlayerQuitEvent(old,Component.empty()));
        check(gui.hasActiveSession(id),"stale quit");
        deliver(core,new PlayerQuitEvent(live,Component.empty()));
        check(!gui.hasActiveSession(id),"quit current");
        getLogger().info("windows97 complete close=3 quit=2");
    }
}

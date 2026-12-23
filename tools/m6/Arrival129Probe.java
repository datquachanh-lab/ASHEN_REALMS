package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.gui.HuntDirectory;
import com.ashenrealms.rpg.world.*;
import java.nio.file.Path;
import java.util.*;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.event.ClickEvent;
import net.kyori.adventure.text.serializer.gson.GsonComponentSerializer;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;

/** No player dispatch. Check actual landing blocks, registered routes and component wire data. */
public final class Arrival129Probe extends JavaPlugin {
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{verify();}catch(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"Arrival failure",t);}
        },55L);
    }
    private static Object field(Object o,String name)throws Exception{
        var f=o.getClass().getDeclaredField(name);
        f.setAccessible(true);
        return Objects.requireNonNull(f.get(o));
    }
    private static void check(boolean ok,String detail){if(!ok)throw new IllegalStateException(detail);}
    private void verify()throws Exception{
        check(Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_arrival129","server"))
            && Bukkit.getOnlinePlayers().isEmpty() && Bukkit.getIp().equals("127.0.0.1")
            && Bukkit.getPort()==25757,"isolation");
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        var guides=(Map<?,?>)field(field(field(core.getCombat(),"skills"),"valthera"),"guides");
        var gate=Class.forName("com.ashenrealms.rpg.listeners.TrainingGate",true,core.getClass().getClassLoader());
        var safe=gate.getDeclaredMethod("safeLanding",Location.class,Material.class,String.class);
        safe.setAccessible(true);
        var codec=GsonComponentSerializer.gson();
        int n=0;
        for(String world:TowerPortal.FLOORS.subList(1,7)){
            var pad=TowerPortal.upperTown(world);
            var w=Objects.requireNonNull(Bukkit.getWorld(world));
            var loc=new Location(w,pad.x()+.5,pad.y(),pad.z()+.5);
            check(w.loadChunk(pad.x()>>4,pad.z()>>4,false) && (boolean)safe.invoke(null,loc,Material.GOLD_BLOCK,world),world);
            var guide=(HuntDirectory)guides.get(world);
            var floor=(HuntingAtlas.Floor)field(guide,"atlas");
            for(int lvl=floor.minLevel()-1;lvl<=floor.maxLevel();lvl++){
                var msg=guide.arrival(world,1,lvl,loc.getX(),loc.getY(),loc.getZ());
                var copy=codec.deserialize(codec.serialize(msg));
                var commands=copy.children().stream().map(Component::clickEvent).filter(Objects::nonNull)
                    .peek(e->check(e.action()==ClickEvent.Action.RUN_COMMAND,"action")).map(ClickEvent::value).toList();
                var expected=lvl<floor.minLevel()?List.of("/ashen quest guide","/ashen hunt")
                    :List.of("/ashen quest guide","/ashen hunt guide","/ashen hunt");
                check(commands.equals(expected),world+" level "+lvl+" "+commands);
                if(lvl<=floor.minLevel())getLogger().info("Arrival129 "+world+" "+
                    PlainTextComponentSerializer.plainText().serialize(copy).replace("\n"," / "));
                n++;
            }
        }
        check(n==48,"count "+n);
        getLogger().info("Arrival129 verified 6 landing pads and 48 messages");
    }
}

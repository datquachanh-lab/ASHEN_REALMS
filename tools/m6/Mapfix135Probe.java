package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.gui.RoyalUi;
import org.bukkit.Bukkit;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.Path;

public final class Mapfix135Probe extends JavaPlugin {
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
            if(!Path.of("").toAbsolutePath().normalize().endsWith(Path.of(".runtime_sandbox","m4_mapfix135","server"))
                || !Bukkit.getIp().equals("127.0.0.1") || Bukkit.getPort()!=25757 || !Bukkit.getOnlinePlayers().isEmpty()
                || !Bukkit.getPluginManager().isPluginEnabled("NMinimap")
                || !Bukkit.getPluginManager().isPluginEnabled("ValtheraVisuals")
                || !"https://pack.example.invalid/AshenExpedition132_mapfix.zip".equals(core.expeditionUrl())
                || !"89e39b50fb91e93fd8afc38ca8d3dc456c5db297".equals(
                        com.ashenrealms.rpg.gui.ExpeditionPack.clientHash(core.expeditionUrl()))
                || core.getAppearance()!=null || !RoyalUi.HUNT_SHA1.equals(core.regaliaContentHash()))
                throw new IllegalStateException("Expedition setup mismatch");
            var map=Bukkit.getPluginManager().getPlugin("NMinimap");
            try{
                var type=map.getClass().getClassLoader().loadClass("su.nezushin.nminimap.api.events.AsyncMapRenderEvent");
                var list=(org.bukkit.event.HandlerList)type.getMethod("getHandlerList").invoke(null);
                long count=java.util.Arrays.stream(list.getRegisteredListeners())
                        .filter(l->l.getPlugin()==core && l.getListener() instanceof com.ashenrealms.rpg.gui.MapNavigation).count();
                if(count!=1)throw new IllegalStateException("GPS listeners "+count);
            }catch(ReflectiveOperationException problem){throw new IllegalStateException(problem);}
            getLogger().info("Mapfix135 verified NDC archive and GPS listener");
        },60L);
    }
}

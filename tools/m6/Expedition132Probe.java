package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.gui.RoyalUi;
import org.bukkit.Bukkit;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.Path;

public final class Expedition132Probe extends JavaPlugin {
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
            if(!Path.of("").toAbsolutePath().normalize().endsWith(Path.of(".runtime_sandbox","m4_expedition132","server"))
                || !Bukkit.getIp().equals("127.0.0.1") || Bukkit.getPort()!=25757 || !Bukkit.getOnlinePlayers().isEmpty()
                || !Bukkit.getPluginManager().isPluginEnabled("NMinimap")
                || !Bukkit.getPluginManager().isPluginEnabled("ValtheraVisuals")
                || !"https://pack.example.invalid/AshenExpedition132.zip".equals(core.expeditionUrl())
                || core.getAppearance()!=null || !RoyalUi.HUNT_SHA1.equals(core.regaliaContentHash()))
                throw new IllegalStateException("Expedition setup mismatch");
            getLogger().info("Expedition132 verified external mode and Hunt content without R4");
        },60L);
    }
}

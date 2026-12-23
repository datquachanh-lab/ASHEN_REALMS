package qa;

import java.nio.file.Path;
import java.util.*;
import org.bukkit.*;
import org.bukkit.event.entity.*;
import org.bukkit.plugin.java.JavaPlugin;

public final class Raid113Probe extends JavaPlugin {
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{verify();}catch(Throwable e){getLogger().log(java.util.logging.Level.SEVERE,"raid113 failure",e);}
        },60);
    }
    private void verify() throws Exception {
        if(!Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_raid113","server"))
                || !Bukkit.getIp().equals("127.0.0.1") || !Bukkit.getOnlinePlayers().isEmpty())
            throw new IllegalStateException("Sandbox only");
        var plugin=Objects.requireNonNull(Bukkit.getPluginManager().getPlugin("AshenRPG"));
        if(!plugin.isEnabled() || !plugin.getConfig().getBoolean("eternal-council.aetherion-raid"))
            throw new IllegalStateException("Flag off");
        Object listener=null;
        for(var list:List.of(EntityDamageEvent.getHandlerList(),EntityTeleportEvent.getHandlerList())){
            var entries=Arrays.stream(list.getRegisteredListeners()).filter(l->l.getPlugin()==plugin
                    && l.getListener().getClass().getName().equals("com.ashenrealms.rpg.listeners.AetherionRaid")).toList();
            if(entries.size()!=1 || listener!=null && entries.getFirst().getListener()!=listener)
                throw new IllegalStateException("Invalid handler");
            listener=entries.getFirst().getListener();
        }
        var world=Objects.requireNonNull(Bukkit.getWorld("world_eternal_nexus"));
        int columns=0;
        for(int x=-15;x<=15;x++)for(int z=-49;z<=-19;z++){
            if(x*x+(z+34)*(z+34)>225)continue;
            if(!world.isChunkGenerated(x>>4,z>>4) || !world.getBlockAt(x,99,z).getType().isSolid())
                throw new IllegalStateException("No floor");
            for(int y=100;y<=105;y++)if(!world.getBlockAt(x,y,z).isEmpty())
                throw new IllegalStateException("Blocked column");
            columns++;
        }
        if(columns!=709 || world.getEntities().stream().anyMatch(e->e.getScoreboardTags().contains("ashen.boss")))
            throw new IllegalStateException("Unexpected idle state");
        getLogger().info("raid113 verified 2 handlers, 709 columns, no idle boss");
    }
}

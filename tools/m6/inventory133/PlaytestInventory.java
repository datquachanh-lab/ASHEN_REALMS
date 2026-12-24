package qa.inventory;

import com.ashenrealms.rpg.world.TowerPortal;
import org.bukkit.*;
import org.bukkit.event.*;
import org.bukkit.event.server.ServerLoadEvent;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import java.nio.file.*;
import java.io.*;

public final class PlaytestInventory extends JavaPlugin implements Listener {
    @Override public void onEnable(){
        Bukkit.getPluginManager().registerEvents(this,this);
    }

    @EventHandler(priority=EventPriority.HIGHEST)
    public void startup(ServerLoadEvent e){
        if(e.getType()!=ServerLoadEvent.LoadType.STARTUP)return;
        try{
            Path folder=getDataFolder().toPath();
            Path settings=folder.resolve("mode.txt");
            if(Files.notExists(settings,LinkOption.NOFOLLOW_LINKS))return;
            if(!Files.isRegularFile(settings,LinkOption.NOFOLLOW_LINKS) || !Bukkit.getOnlinePlayers().isEmpty()
                    || !TowerPortal.HUB.equals(Bukkit.getWorlds().getFirst().getName()))
                throw new IllegalStateException("Unexpected playtest context");
            String mode=Files.readString(settings).strip();
            var pins=new TreeMap<String,UUID>();
            try(var stream=Objects.requireNonNull(getResource("maps.properties"))){
                var properties=new Properties();
                properties.load(stream);
                var expected=new HashSet<>(TowerPortal.FLOORS);
                expected.add(TowerPortal.FINALE);
                expected.add(TowerPortal.HUB);
                if(!expected.equals(properties.stringPropertyNames()))throw new IOException("Map list mismatch");
                expected.forEach(k->pins.put(k,UUID.fromString(properties.getProperty(k))));
            }
            var worlds=new TreeMap<String,World>();
            for(String name:pins.keySet())select(worlds,name,World.Environment.NORMAL);
            select(worlds,TowerPortal.HUB+"_nether",World.Environment.NETHER);
            select(worlds,TowerPortal.HUB+"_the_end",World.Environment.THE_END);
            var rules=new KeepPolicy.Rules(){
                public Map<String,KeepPolicy.State> read(){
                    var state=new TreeMap<String,KeepPolicy.State>();
                    worlds.forEach((name,w)->state.put(name,new KeepPolicy.State(w.getUID(),
                            Objects.requireNonNull(w.getGameRuleValue(GameRule.KEEP_INVENTORY)))));
                    return state;
                }
                public void write(String name,UUID id,boolean keep){
                    var w=worlds.get(name);
                    if(Bukkit.getWorld(id)!=w || !w.setGameRule(GameRule.KEEP_INVENTORY,keep))
                        throw new IllegalStateException("Cannot apply rule "+name);
                }
            };
            int changes=KeepPolicy.apply(mode,pins,folder.resolve("original.tsv"),rules);
            getLogger().info("Inventory133 verified mode="+mode+" worlds="+worlds.size()+" changed="+changes);
        }catch(Exception ex){
            getLogger().log(java.util.logging.Level.SEVERE,"Inventory133 not verified. Stop playtest before login.",ex);
        }
    }
    private void select(Map<String,World> selected,String name,World.Environment env)throws IOException{
        var w=Bukkit.getWorld(name);
        var root=Bukkit.getWorldContainer().toPath().toRealPath();
        if(w==null || !name.equals(w.getName()) || env!=w.getEnvironment()
            || !root.resolve(name).equals(w.getWorldFolder().toPath().toRealPath()))
            throw new IOException("Missing or unexpected world "+name);
        selected.put(name,w);
    }
}

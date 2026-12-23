package qa;

import com.ashenrealms.rpg.AshenRPG;
import java.nio.file.Path;
import java.util.*;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.event.ClickEvent;
import net.kyori.adventure.text.serializer.gson.GsonComponentSerializer;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;
import org.bukkit.*;
import org.bukkit.configuration.file.YamlConfiguration;
import org.bukkit.plugin.java.JavaPlugin;

/** Compare the loaded Core roster with the shipped pins without joining or dispatching commands. */
public final class Atlas124Probe extends JavaPlugin {
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{verify();}catch(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"Atlas failure",t);}
        },60L);
    }
    private static Object field(Object object,String name)throws Exception{
        var f=object.getClass().getDeclaredField(name);
        f.setAccessible(true);
        return Objects.requireNonNull(f.get(object));
    }
    private static void check(boolean ok,String detail){if(!ok)throw new IllegalStateException(detail);}
    private static Component wire(Object obj){
        var json=GsonComponentSerializer.gson();
        var tree=(Component)obj;
        var restored=json.deserialize(json.serialize(tree));
        check(restored.equals(tree),"component changed");
        return restored;
    }
    private void verify()throws Exception{
        check(Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_atlas124","server"))
                && Bukkit.getOnlinePlayers().isEmpty() && Bukkit.getIp().equals("127.0.0.1")
                && Bukkit.getPort()==25757,"isolation");
        var core=(AshenRPG)Objects.requireNonNull(Bukkit.getPluginCommand("ashen")).getPlugin();
        var live=field(field(core.getCombat(),"skills"),"valthera");
        var npcs=live.getClass().getDeclaredMethod("mapResidents",World.class);
        npcs.setAccessible(true);
        var type=Class.forName("com.ashenrealms.rpg.listeners.LocalAtlas",true,core.getClass().getClassLoader());
        var view=type.getDeclaredMethod("render",String.class,List.class,double.class,double.class,double.class,float.class,String.class);
        view.setAccessible(true);
        var cfg=YamlConfiguration.loadConfiguration(Path.of("plugins/NMinimap/config.yml").toFile()).getConfigurationSection("static-markers");
        var worlds=new TreeSet<String>();
        var remaining=new HashSet<>(cfg.getKeys(false));
        for(String key:remaining)worlds.add(cfg.getString(key+".world"));
        check(worlds.size()==9 && remaining.size()==46,"manifest");
        for(String w:worlds){
            World world=Objects.requireNonNull(Bukkit.getWorld(w));
            Object roster=npcs.invoke(live,world);
            Component root=wire(view.invoke(null,w,roster,.5,100.,.5,0f,""));
            for(var item:root.children()){
                var click=item.clickEvent();
                if(click==null || click.value().equals("/ashen tower"))continue;
                check(click.action()==ClickEvent.Action.RUN_COMMAND && click.value().startsWith("/ashen map "),click.value());
                String key=click.value().substring("/ashen map ".length());
                check(remaining.remove(key) && w.equals(cfg.getString(key+".world")),key);
                int x=cfg.getInt(key+".x"),y=cfg.getInt(key+".y"),z=cfg.getInt(key+".z");
                var point=wire(view.invoke(null,w,roster,x+.5,(double)y,z+.5,90f,key));
                String text=PlainTextComponentSerializer.plainText().serialize(point);
                check(text.contains("Ngay tại mốc") && text.contains("X "+x+"   Y "+y+"   Z "+z),text);
                check(point.children().stream().anyMatch(c->click.equals(c.clickEvent())),key);
            }
        }
        check(remaining.isEmpty(),remaining.toString());
        getLogger().info("Atlas124 matched 46 links and 9 live rosters");
    }
}

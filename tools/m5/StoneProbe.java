package qa;
import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.gui.HuntDirectory;
import com.ashenrealms.rpg.world.*;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import java.nio.file.*;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;
import static qa.BossHealthProbe.*;

/** No clients. Exercise menus and compare the displayed field to its routed button. */
public final class StoneProbe extends JavaPlugin {
    public void onEnable(){
        getServer().getScheduler().runTaskLater(this,()->{
            try{run();}catch(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"survey-error",t);}
        },120L);
    }
    void run()throws Exception{
        check(Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_towncity01","server"))
            && Bukkit.getIp().equals("127.0.0.1") && Bukkit.getPort()==25755 && Boolean.getBoolean("qa.fit")
            && Bukkit.getOnlinePlayers().isEmpty(),"isolation");
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        var adapter=field(field(core.getCombat(),"skills"),"valthera");
        var guides=(Map<String,HuntDirectory>)field(adapter,"guides");
        var plain=PlainTextComponentSerializer.plainText();
        int total=0;
        for(var world:TowerPortal.FLOORS){
            var guide=guides.get(world);
            var atlas=(HuntingAtlas.Floor)field(guide,"atlas");
            var c=atlas.city();
            check(guide.pointsTo(23),"selection");
            String tier="T"+Math.min(6,TowerPortal.FLOORS.indexOf(world)+1);
            for(int level=1;level<=50;level++){
                var menu=guide.create(c.x()+.5,c.z()+.5,core.getItemRegistry(),level);
                var stone=menu.getItem(23);
                check(stone.getType()==Material.AMETHYST_SHARD,"icon");
                var meta=stone.getItemMeta();
                check(plain.serialize(meta.displayName()).endsWith(tier),"tier");
                var lore=meta.lore().stream().map(plain::serialize).toList();
                int i=Integer.parseInt(lore.getFirst().split(" ")[1])-1;
                check(lore.getFirst().endsWith(atlas.zones().get(i).name()),"field");
                double pct=Double.parseDouble(lore.get(2).split(" · ")[1].split("%")[0].replace(',','.'));
                check(pct>0 && pct<=100 && lore.get(1).contains("%"),"percent");
                var route=guide.route(1,23,level,c.x()+.5,c.z()+.5);
                check(route!=null && route.sameDestination(guide.route(1,new int[]{10,11,12,14,15,16}[i],level,c.x()+.5,c.z()+.5)),"route");
                getLogger().info("stone-ok "+world+" "+level+" "+tier+" "+(i+1)+" "+pct);
                total++;
            }
        }
        check(total==350,"count");
        getLogger().info("survey-ended stone=350");
    }
}

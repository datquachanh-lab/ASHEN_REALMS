package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.EternalCouncil.*;
import org.bukkit.Bukkit;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import java.util.logging.Level;

/** Isolated Paper service check with four synthetic Council owners. No client or command simulation. */
public final class Reputation93Probe extends JavaPlugin {
    static Object field(Object instance,String name)throws Exception{
        var f=instance.getClass().getDeclaredField(name);
        f.setAccessible(true);
        return f.get(instance);
    }
    static void check(boolean ok,String why){if(!ok)throw new AssertionError(why);}
    void fail(Throwable e){getLogger().log(Level.SEVERE,"reputation93 failed",e);}
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                var dir=Path.of("").toRealPath();
                check(dir.endsWith(Path.of(".runtime_sandbox","m4_reputation93","server"))
                        && Bukkit.getIp().equals("127.0.0.1") && Bukkit.getPort()==25755
                        && Bukkit.getOnlinePlayers().isEmpty(),"isolation");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                var adapter=field(field(core.getCombat(),"skills"),"valthera");
                var lookup=adapter.getClass().getDeclaredMethod("reputation",UUID.class,long.class);
                lookup.setAccessible(true);
                var givers=field(adapter,"givers");
                var journal=(ValtheraJournal)field(givers,"journal");
                var route=(FrontierRoute)field(givers,"route");
                var cycle=(Cycle)field(givers,"cycle");
                var owners=Files.readAllLines(dir.resolve("owners.txt")).stream().map(UUID::fromString).toList();
                check(new Cycle("sandbox-82",2).equals(cycle) && owners.size()==4 && new HashSet<>(owners).size()==4,"input");
                boolean restart=Files.exists(dir.getParent().resolve("fresh.json"));
                Bukkit.getScheduler().runTaskAsynchronously(this,()->{
                    try{
                        for(int i=0;i<4;i++){
                            var owner=owners.get(i);
                            var faction=Faction.values()[i];
                            if(!restart){
                                var initial=((CompletableFuture<?>)lookup.invoke(adapter,owner,1L)).join();
                                check(initial.toString().contains("chưa chọn phe"),"unpledged");
                                check(journal.council(owner,1,route,cycle,new Altar(faction,null),true).join().recorded(),"pledge");
                            }
                            for(int repeat=0;repeat<2;repeat++){
                                var lines=(List<?>)((CompletableFuture<?>)lookup.invoke(adapter,owner,1L)).join();
                                check(lines.size()==5 && lines.getFirst().toString().contains(faction.title)
                                    && lines.getFirst().toString().contains("0 danh vọng")
                                    && lines.get(2).toString().contains("0/5")
                                    && lines.get(3).toString().contains("Hiến 4")
                                    && lines.getLast().toString().contains("1, 2, 3, 4, 5, 6, 7"),"report");
                            }
                        }
                        getLogger().info("reputation93 verified owners=4 reports=8 restart="+restart);
                    }catch(Throwable e){fail(e);}
                });
            }catch(Throwable e){fail(e);}
        },30L);
    }
}

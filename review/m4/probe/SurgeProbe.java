package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.EternalCouncil.*;
import org.bukkit.Bukkit;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import java.util.random.RandomGenerator;
import static qa.BossHealthProbe.*;

/** Synthetic profiles only. Force a base miss and a surge hit via the offline RNG overload. */
public final class SurgeProbe extends JavaPlugin {
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.surge") && Bukkit.getIp().equals("127.0.0.1")
                        && Bukkit.getOnlinePlayers().isEmpty(),"not isolated");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                var adapter=field(field(core.getCombat(),"skills"),"valthera");
                var givers=field(adapter,"givers");
                var journal=(ValtheraJournal)field(givers,"journal");
                var route=(FrontierRoute)field(givers,"route");
                var cycle=(Cycle)field(givers,"cycle");
                var event=(AshenSurge)field(givers,"surge");
                var loot=(ValtheraLoot)field(adapter,"loot");
                check(event!=null && field(loot,"surge")==event && cycle.quorum()==2,"event wiring");
                var ids=Files.readAllLines(Path.of("owners.txt")).stream().map(UUID::fromString).toList();
                check(new HashSet<>(ids).size()==7,"owners");
                var method=ValtheraLoot.class.getDeclaredMethod("settle",ValtheraLoot.Kill.class,RandomGenerator.class);
                method.setAccessible(true);
                Bukkit.getScheduler().runTaskAsynchronously(this,()->{
                    try{
                        var altar=new Altar(null,Ending.SHATTERED_REBIRTH);
                        var region=route.floor(7);
                        String mob="aetherion_astral_stag";
                        int level=region.book().require(region.worldName(),mob).mob().maxLevel();
                        for(int pass=0;pass<3;pass++){
                            if(pass==0){
                                check(!event.active(),"cold");
                                check(journal.council(ids.getFirst(),1,route,cycle,altar,true).join().winner()==null,"too early");
                                check(!event.refresh().join(),"under quorum");
                            }else if(pass==1){
                                check(journal.council(ids.get(1),1,route,cycle,altar,true).join().winner()==altar.choice(),"winner");
                                check(event.refresh().join(),"committed");
                            }else check(event.active(),"event lost");
                            var k=new ValtheraLoot.Kill(UUID.randomUUID(),ids.get(2),1,mob,level,50);
                            double roll=pass==2?.02:0;
                            var rng=new Random(7){
                                @Override public double nextDouble(double bound){return Math.nextDown(bound);}
                                @Override public double nextDouble(){return roll;}
                            };
                            var r=(ValtheraLoot.Result)((CompletableFuture<?>)method.invoke(loot,k,rng)).join();
                            check(r.creditedNow() && r.materials().equals(pass==1?Map.of("stone_t6",1):Map.of()),"award "+r);
                            var repeated=loot.settle(k).join();
                            check(!repeated.creditedNow() && repeated.receipt().equals(r.receipt())
                                    && repeated.materials().equals(r.materials()),"repeat");
                            getLogger().info("surge-pass="+pass+" active="+event.active()+" owner="+k.owner()+" "+r);
                        }
                        getLogger().info("surge-verified");
                        getLogger().info("surge-finished");
                    }catch(Throwable e){fail(e);}
                });
            }catch(Throwable e){fail(e);}
        },40);
    }
    void fail(Throwable e){
        getLogger().log(java.util.logging.Level.SEVERE,"surge-failed",e);
        getLogger().info("surge-finished");
    }
}

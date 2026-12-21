package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.database.CharacterRepository;
import com.ashenrealms.rpg.stats.StatType;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.EternalCouncil.*;
import org.bukkit.Bukkit;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.*;
import java.util.*;
import static qa.BossHealthProbe.*;

/** Synthetic profiles. No players, stat calculation on primary thread, votes on the DB worker. */
public final class SealProbe extends JavaPlugin {
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.seal") && Bukkit.getIp().equals("127.0.0.1")
                        && Bukkit.getOnlinePlayers().isEmpty(),"not isolated");
                boolean warm=Boolean.getBoolean("qa.warm");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                var skills=field(core.getCombat(),"skills");
                var givers=field(field(skills,"valthera"),"givers");
                var journal=(ValtheraJournal)field(givers,"journal");
                var route=(FrontierRoute)field(givers,"route");
                var cycle=(Cycle)field(givers,"cycle");
                var season=(CouncilSeason)field(givers,"season");
                var surge=(AshenSurge)field(givers,"surge");
                check(field(skills,"recovery")!=null && season!=null && surge!=null && cycle.quorum()==2,"config");
                var ids=Files.readAllLines(Path.of("owners.txt")).stream().map(UUID::fromString).toList();
                check(new HashSet<>(ids).size()==7,"owners");
                var id=ids.get(2);
                Bukkit.getScheduler().runTaskAsynchronously(this,()->{
                    try{
                        var character=core.getDatabaseManager().supplyAsync(c->
                                new CharacterRepository().findByUuid(c,id).orElseThrow()).join();
                        check(season.active(Ending.ETERNAL_SEAL)==warm && !surge.active(),"start");
                        if(!warm){
                            var altar=new Altar(null,Ending.ETERNAL_SEAL);
                            check(journal.council(ids.get(0),1,route,cycle,altar,true).join().winner()==null,"quorum");
                            check(season.refresh().join()==null,"early seal");
                            check(journal.council(ids.get(1),1,route,cycle,altar,true).join().winner()==Ending.ETERNAL_SEAL,"winner");
                            call(givers,"refreshSeason",new Class<?>[0]);
                            core.getDatabaseManager().supplyAsync(c->true).join();
                        }
                        Bukkit.getScheduler().runTask(this,()->{
                            try{
                                check((boolean)call(skills,"sealed",new Class<?>[0]) && !surge.active(),"exclusive");
                                var stats=core.getStatManager();
                                var view=stats.recalculate(character);
                                double base=view.getFinal(StatType.DEF);
                                for(int n=0;n<10;n++){
                                    double effective=(double)call(core.getCombat(),"incomingDefense",new Class<?>[]{UUID.class},id);
                                    check(base>0 && Math.abs(effective-1.05*base)<1e-8,"effective");
                                    check(stats.getStats(id).orElseThrow().getFinal(StatType.DEF)==base,"base");
                                }
                                getLogger().info("seal-verified warm="+warm+" base="+base+" effective="+
                                        call(core.getCombat(),"incomingDefense",new Class<?>[]{UUID.class},id)+" surge="+surge.active());
                                getLogger().info("seal-finished");
                            }catch(Throwable e){fail(e);}
                        });
                    }catch(Throwable e){fail(e);}
                });
            }catch(Throwable e){fail(e);}
        },40);
    }
    void fail(Throwable e){
        getLogger().log(java.util.logging.Level.SEVERE,"seal-failed",e);
        getLogger().info("seal-finished");
    }
}

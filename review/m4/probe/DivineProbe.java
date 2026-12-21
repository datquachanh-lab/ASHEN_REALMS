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
public final class DivineProbe extends JavaPlugin {
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.divine") && Bukkit.getIp().equals("127.0.0.1")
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
                        check(season.active(Ending.DIVINE_ASCENSION)==warm && !surge.active(),"start");
                        if(!warm){
                            var altar=new Altar(null,Ending.DIVINE_ASCENSION);
                            check(journal.council(ids.get(0),1,route,cycle,altar,true).join().winner()==null,"quorum");
                            check(season.refresh().join()==null,"early divine");
                            check(journal.council(ids.get(1),1,route,cycle,altar,true).join().winner()==Ending.DIVINE_ASCENSION,"winner");
                            call(givers,"refreshSeason",new Class<?>[0]);
                            core.getDatabaseManager().supplyAsync(c->true).join();
                        }
                        var altarView=new Altar(null,Ending.DIVINE_ASCENSION);
                        var winner=journal.council(ids.getFirst(),1,route,cycle,altarView,false).join();
                        var spectator=journal.council(id,1,route,cycle,altarView,false).join();
                        check(season.title(winner).isPresent() && season.title(spectator).isEmpty(),"season title");
                        Bukkit.getScheduler().runTask(this,()->{
                            try{
                                var bridge=(com.ashenrealms.rpg.skills.CombatSkillBridge)field(skills,"bridge");
                                check(bridge.ascended() && !(boolean)call(skills,"sealed",new Class<?>[0]) && !surge.active(),"exclusive");
                                var stats=core.getStatManager();
                                var view=stats.recalculate(character);
                                double base=view.getFinal(StatType.DEF);
                                for(int n=0;n<10;n++){
                                    double effective=(double)call(core.getCombat(),"incomingDefense",new Class<?>[]{UUID.class},id);
                                    check(base>0 && Math.abs(effective-base)<1e-8,"effective");
                                    check(stats.getStats(id).orElseThrow().getFinal(StatType.DEF)==base,"base");
                                }
                                getLogger().info("divine-verified warm="+warm+" base="+base+" effective="+
                                        call(core.getCombat(),"incomingDefense",new Class<?>[]{UUID.class},id)+" surge="+surge.active()
                                        +" bridge="+bridge.ascended()+" votedTitle="+season.title(winner).isPresent()
                                        +" spectatorTitle="+season.title(spectator).isPresent());
                                getLogger().info("divine-finished");
                            }catch(Throwable e){fail(e);}
                        });
                    }catch(Throwable e){fail(e);}
                });
            }catch(Throwable e){fail(e);}
        },40);
    }
    void fail(Throwable e){
        getLogger().log(java.util.logging.Level.SEVERE,"divine-failed",e);
        getLogger().info("divine-finished");
    }
}

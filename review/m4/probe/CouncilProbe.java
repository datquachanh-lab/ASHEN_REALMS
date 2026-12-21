package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.EternalCouncil.*;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.*;
import java.util.*;
import static qa.BossHealthProbe.*;

public final class CouncilProbe extends JavaPlugin {
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.council") && Bukkit.getIp().equals("127.0.0.1")
                        && Bukkit.getOnlinePlayers().isEmpty(),"not isolated");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                var adapter=field(field(core.getCombat(),"skills"),"valthera");
                var givers=field(adapter,"givers");
                var cycle=(Cycle)field(givers,"cycle");
                check(new Cycle("sandbox-council",2).equals(cycle),"cycle");
                var journal=(ValtheraJournal)field(givers,"journal");
                var route=(FrontierRoute)field(givers,"route");
                var ids=Files.readAllLines(Path.of("owners.txt")).stream().map(UUID::fromString).toList();
                check(new HashSet<>(ids).size()==4,"owners");
                Bukkit.getScheduler().runTaskAsynchronously(this,()->{
                    try{
                        for(var id:ids)check(journal.finale(id,1,route).join(),"eligibility");
                        for(int i=0;i<4;i++){
                            var id=ids.get(i);
                            var seat=Altar.at("world_nexus",-15+i*6,100,-24);
                            var oath=journal.council(id,1,route,cycle,seat,true).join();
                            check(oath.faction()==seat.faction(),"faction");
                            check(!journal.council(id,1,route,cycle,seat,true).join().recorded(),"duplicate oath");
                        }
                        for(var winner:Ending.values()){
                            Cycle active=winner==Ending.ETERNAL_SEAL?cycle:new Cycle("sandbox-"+winner.ordinal(),2);
                            var other=Ending.values()[(winner.ordinal()+1)%4];
                            for(int i=0;i<4;i++){
                                var choice=i%2==0?winner:other;
                                var altar=Altar.at("world_eternal_nexus",-9+6*choice.ordinal(),100,-12);
                                var id=ids.get(i);
                                var preview=journal.council(id,1,route,active,altar,false).join();
                                check(!preview.recorded() && preview.vote()==null,"preview");
                                var vote=journal.council(id,1,route,active,altar,true).join();
                                check(vote.recorded()==(i<3) && vote.vote()==(i<3?choice:null),"admission");
                                check(vote.winner()==(i<2?null:winner),"resolution");
                                check(!journal.council(id,1,route,active,altar,true).join().recorded(),"duplicate");
                                getLogger().info("council-result="+active.id()+" player="+i+" added="+vote.recorded()+" winner="+vote.winner()+" counts="+vote.counts());
                            }
                        }
                        getLogger().info("council-verified");
                        getLogger().info("council-finished");
                    }catch(Throwable e){fail(e);}
                });
            }catch(Throwable e){fail(e);}
        },40);
    }
    void fail(Throwable e){
        getLogger().log(java.util.logging.Level.SEVERE,"council-failed",e);
        getLogger().info("council-finished");
    }
}

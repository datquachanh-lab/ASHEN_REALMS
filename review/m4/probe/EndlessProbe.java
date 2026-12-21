package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.world.valthera.GuardianTrial.*;
import com.ashenrealms.rpg.world.TowerPortal;

import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.EternalCouncil.*;
import org.bukkit.Bukkit;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.*;
import java.util.*;
import static qa.BossHealthProbe.*;

/** Synthetic profiles. No players, service trial completions, votes on the DB worker. */
public final class EndlessProbe extends JavaPlugin {
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.endless") && Bukkit.getIp().equals("127.0.0.1")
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
                var adapter=field(skills,"valthera");
                var rules=(Valthera)field(adapter,"rules");
                var loot=(ValtheraLoot)field(adapter,"loot");
                var worlds=TowerPortal.FLOORS.stream().map(n->Objects.requireNonNull(Bukkit.getWorld(n)).getUID()).toList();
                Bukkit.getScheduler().runTaskAsynchronously(this,()->{
                    try{

                        check(season.active(Ending.MORTAL_FREEDOM)==warm && !surge.active(),"start");
                        if(!warm){
                            var altar=new Altar(null,Ending.MORTAL_FREEDOM);
                            check(journal.council(ids.get(0),1,route,cycle,altar,true).join().winner()==null,"quorum");
                            check(season.refresh().join()==null,"early endless");
                            check(journal.council(ids.get(1),1,route,cycle,altar,true).join().winner()==Ending.MORTAL_FREEDOM,"winner");
                            call(givers,"refreshSeason",new Class<?>[0]);
                            core.getDatabaseManager().supplyAsync(c->true).join();
                        }
                        check(season.active(Ending.MORTAL_FREEDOM) && !surge.active(),"winner active");
                        if(!warm)for(int n=1;n<=7;n++){
                            UpperHunts r=switch(n){case 1->null;case 2->route.forest();case 3->route.mines();default->route.floor(n);};
                            var point=r==null?rules.arenaCenter():new Valthera.Point(r.arena().x(),r.arena().z());
                            var boss=r==null?rules.registry().get(GuardianTrial.ID):r.guardian();
                            var world=worlds.get(n-1);
                            var entries=new ArrayList<Entry>();
                            for(int i=2;i<(n==1?5:4);i++)entries.add(new Entry(new Member(new Life(new SessionKey(ids.get(i),100+n),1,world),1,50),point));
                            var trial=EndlessTower.prepare(rules,journal,entries,r,route.forest(),route,season).join();
                            var stage=trial.stage();
                            check(stage.number()==n && stage.boss().equals(boss.id()),"native");
                            if(n==1){
                                // Third participant stays idle. Only two contributors advance.
                                check(trial.team().size()==3,"roster");
                            }
                            var first=entries.get(0).member();
                            var second=entries.get(1).member();
                            var host=UUID.randomUUID();
                            trial.begin(host,trial.team());
                            check(trial.support(second,first,5),"support");
                            var claim=new ValtheraLoot.Kill(host,first.owner(),1,boss.id(),boss.maxLevel(),50);
                            var wins=trial.finish(claim,first.life(),trial.team());
                            check(wins.size()==2,"attendance");
                            for(var win:wins){
                                var result=loot.guardian(win).join();
                                check(result.creditedNow() && !loot.guardian(win).join().creditedNow(),"credit");
                            }
                            getLogger().info("endless-step="+n+" world="+world+" mob="+boss.id()+" encounter="+host+" hp="+trial.hp(rules));
                        }
                        for(int i=2;i<=4;i++){
                            var stage=journal.endless(ids.get(i),1,route,season).join();
                            check(stage.number()==(i==4?1:8) && stage.floor()==1,"restart");
                        }
                        getLogger().info("endless-verified warm="+warm+" stages=8,8,1");
                        getLogger().info("endless-finished");
                    }catch(Throwable e){fail(e);}
                });
            }catch(Throwable e){fail(e);}
        },40);
    }
    void fail(Throwable e){
        getLogger().log(java.util.logging.Level.SEVERE,"endless-failed",e);
        getLogger().info("endless-finished");
    }
}

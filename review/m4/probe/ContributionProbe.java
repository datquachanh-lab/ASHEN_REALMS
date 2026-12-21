package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.MobModels;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.valthera.GuardianTrial.*;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.*;
import java.util.*;
import static qa.BossHealthProbe.*;

public final class ContributionProbe extends JavaPlugin {
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.contribution") && Bukkit.getIp().equals("127.0.0.1")
                        && Bukkit.getOnlinePlayers().isEmpty(),"not isolated");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                var visuals=Bukkit.getPluginManager().getPlugin("ValtheraVisuals");
                Set<?> verified=(Set<?>)field(visuals,"verified");
                check(verified.size()==161,"manifest");
                int accepted=0,rejected=0;
                for(String floor:TowerPortal.FLOORS){
                    int nativeCount=0;
                    for(Object species:verified)for(Object model:verified){
                        String id=(String)species;
                        boolean nativePair=species.equals(model) && MobModels.nativeWorld(id).orElseThrow().equals(floor);
                        check(MobModels.permits(floor,id,(String)model)==nativePair,"foreign model");
                        if(nativePair){nativeCount++;accepted++;}else rejected++;
                    }
                    check(nativeCount==23,"floor count");
                }
                getLogger().info("contribution-models="+accepted+" denied="+rejected);
                var adapter=field(field(core.getCombat(),"skills"),"valthera");
                var givers=field(adapter,"givers");
                var journal=(ValtheraJournal)field(givers,"journal");
                var route=(FrontierRoute)field(givers,"route");
                var rules=(Valthera)field(adapter,"rules");
                var loot=(ValtheraLoot)field(adapter,"loot");
                var ids=Files.readAllLines(Path.of("owners.txt")).stream().map(UUID::fromString).toList();
                check(new HashSet<>(ids).size()==7,"owners");
                var region=route.floor(7);
                UUID world=Bukkit.getWorld(region.worldName()).getUID();
                var members=ids.stream().limit(5).map(id->new Member(new Life(new SessionKey(id,81),1,world),1,50)).toList();
                var roster=members.stream().map(m->new Entry(m,new Valthera.Point(region.arena().x(),region.arena().z()))).toList();
                GuardianTrial.prepare(rules,journal,roster,region,route.forest(),route).whenComplete((trial,error)->
                    Bukkit.getScheduler().runTask(this,()->{
                        try{
                            if(error!=null)throw new IllegalStateException(error);
                            var kill=new ValtheraLoot.Kill(UUID.randomUUID(),ids.getFirst(),1,region.guardian().id(),50,50);
                            var host=kill.encounter();
                            trial.begin(host,members);
                            check(trial.support(members.get(2),members.get(1),32),"early support");
                            check(trial.damage(host,members.get(1),10),"attacker");
                            check(!trial.support(members.get(3),members.get(0),0),"no overheal");
                            check(!trial.damage(UUID.randomUUID(),members.get(3),10),"wrong boss");
                            check(trial.damage(host,members.get(4),100),"departed");
                            var winners=trial.finish(kill,members.getFirst().life(),members.subList(0,4));
                            check(winners.size()==3 && winners.stream().allMatch(v->v.partySize()==5 && members.subList(0,3).contains(v.recipient())),"credit");
                            check(trial.finish(kill,members.getFirst().life(),members).isEmpty(),"consumed");
                            Bukkit.getScheduler().runTaskAsynchronously(this,()->{
                                try{
                                    for(var v:winners){
                                        var r=loot.guardian(v).join();
                                        check(r.creditedNow() && !loot.guardian(v).join().creditedNow(),"replay");
                                        getLogger().info("contribution-award="+v.recipient().owner()+" encounter="+host+" receipt="+r.receipt());
                                    }
                                    getLogger().info("contribution-verified");
                                    getLogger().info("contribution-finished");
                                }catch(Throwable e){fail(e);}
                            });
                        }catch(Throwable e){fail(e);}
                    }));
            }catch(Throwable e){fail(e);}
        },40);
    }
    void fail(Throwable e){
        getLogger().log(java.util.logging.Level.SEVERE,"contribution-failed",e);
        getLogger().info("contribution-finished");
    }
}

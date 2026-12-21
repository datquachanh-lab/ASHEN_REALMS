package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.GuardianTrial.*;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
import org.bukkit.Bukkit;
import org.bukkit.plugin.java.JavaPlugin;
import static qa.BossHealthProbe.*;

public final class TrialguardProbe extends JavaPlugin {
    final boolean warm=Boolean.getBoolean("qa.warm");
    final Executor main=r->Bukkit.getScheduler().runTask(this,r);
    private static UUID host(int f){
        return UUID.nameUUIDFromBytes(("qa-trialguard-v1-"+f).getBytes(java.nio.charset.StandardCharsets.UTF_8));
    }
    private static Member seat(UUID id,UUID w,long session,long life){
        return new Member(new Life(new SessionKey(id,session),life,w),1,50);
    }
    private void finish(Throwable t){
        if(t==null)getLogger().info("trialguard-verified warm="+warm);
        else getLogger().log(java.util.logging.Level.SEVERE,"trialguard-failed",t);
        getLogger().info("trialguard-finished");
    }
    public void onEnable(){Bukkit.getScheduler().runTaskLater(this,()->{
        try{
            check(Boolean.getBoolean("qa.trialguard")&&Bukkit.getIp().equals("127.0.0.1")
                    &&Bukkit.getOnlinePlayers().isEmpty()&&Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_trialguard","play","server")),"sandbox");
            var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
            var adapter=field(field(core.getCombat(),"skills"),"valthera");
            var rules=(Valthera)field(adapter,"rules");
            var route=(FrontierRoute)field(adapter,"route");
            var journal=(ValtheraJournal)field(field(adapter,"givers"),"journal");
            var ids=Files.readAllLines(Path.of("owners.txt")).stream().map(UUID::fromString).toList();
            check(new HashSet<>(ids).size()==7,"owners");
            CompletableFuture<Void> chain=CompletableFuture.completedFuture(null);
            for(int n=1;n<=7;n++){
                int f=n;
                var w=Bukkit.getWorld(TowerPortal.FLOORS.get(f-1)).getUID();
                UpperHunts area=switch(f){case 1->null;case 2->route.forest();case 3->route.mines();default->route.floor(f);};
                var center=area==null?rules.arenaCenter():new Valthera.Point(area.arena().x(),area.arena().z());
                for(int count=1;count<=5;count++){
                    int size=count;
                    var party=ids.subList(0,size).stream().map(id->seat(id,w,warm?82:81,1)).toList();
                    var roster=party.stream().map(m->new Entry(m,center)).toList();
                    chain=chain.thenComposeAsync(v->GuardianTrial.prepare(rules,journal,roster,area,route.forest(),route),main)
                        .thenAcceptAsync(trial->{
                            var encounter=host(10*f+size);
                            trial.begin(encounter,party,1);
                            var outsider=seat(ids.get(5),w,81,1);
                            var guest=seat(ids.get(6),w,81,1);
                            var hero=party.getFirst();
                            check(!trial.matches(outsider)&&!trial.matches(guest),"outsiders");
                            check(!trial.matches(seat(hero.owner(),w,80,1))&&!trial.matches(new Member(hero.life(),2,50)),"old epoch or generation");
                            int checks=0;
                            for(var member:party){
                                check(trial.matches(member),"roster");
                                for(boolean duel:List.of(true,false)){
                                    var base=new CombatHits.Policy(true,false,true,!duel,duel);
                                    check(!base.denied(),"positive control");
                                    checkContact(base,trial,member,outsider,true);
                                    checkContact(base,trial,outsider,member,true);
                                    checkContact(base,trial,guest,outsider,false);
                                    checks+=3;
                                    if(member!=hero){
                                        checkContact(base,trial,hero,member,true);
                                        checks++;
                                    }
                                }
                            }
                            check(!trial.damage(encounter,outsider,100),"outside damage");
                            check(trial.damage(encounter,hero,1),"participant damage");
                            trial.abandon();
                            check(!trial.active(encounter)&&!trial.damage(encounter,hero,1),"abandoned");
                            getLogger().info("trialguard-case "+f+" "+size+" "+checks);
                        },main);
                }
            }
            chain.whenCompleteAsync((v,t)->finish(t),main);
        }catch(Throwable t){finish(t);}
    },60);}
    // Signed synthetic members; does not simulate Bukkit login, position or damage events.
    void checkContact(CombatHits.Policy base, GuardianTrial trial, Member from, Member to, boolean deny){
        var policy=base.isolateGuardian(trial.matches(from),trial.matches(to));
        var target=new CombatTarget.PlayerTarget(to.life().session(),to.life().world().toString());
        var sample=new CombatCandidate(target,2,false,policy.rejected(),false,false,
                policy.exempt(),policy.pvpEnabled(),true,true,true);
        check(policy.denied()==deny && sample.eligible(target.worldId())!=deny,"policy");
    }
}

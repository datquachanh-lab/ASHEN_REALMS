package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.combat.SessionKey;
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

public final class TriallockProbe extends JavaPlugin {
    final boolean warm=Boolean.getBoolean("qa.warm");
    final Executor main=r->Bukkit.getScheduler().runTask(this,r);
    private static UUID host(int f){
        return UUID.nameUUIDFromBytes(("qa-triallock-v1-"+f).getBytes(java.nio.charset.StandardCharsets.UTF_8));
    }
    private static Member seat(UUID id,UUID w,long session,long life){
        return new Member(new Life(new SessionKey(id,session),life,w),1,50);
    }
    private boolean denied(ValtheraLoot.Result r,Throwable error){
        check(r==null && error instanceof IllegalArgumentException && "Trial required".equals(error.getMessage()),"hunt accepted Guardian");
        return true;
    }
    private void finish(Throwable t){
        if(t==null)getLogger().info("triallock-verified warm="+warm);
        else getLogger().log(java.util.logging.Level.SEVERE,"triallock-failed",t);
        getLogger().info("triallock-finished");
    }
    public void onEnable(){Bukkit.getScheduler().runTaskLater(this,()->{
        try{
            boolean seal=Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_trialseal","play","server"));
            check(Boolean.getBoolean("qa.triallock")&&Bukkit.getIp().equals("127.0.0.1")
                    &&Bukkit.getOnlinePlayers().isEmpty()&&(seal||Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_triallock","play","server"))),"sandbox");
            var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
            var adapter=field(field(core.getCombat(),"skills"),"valthera");
            var rules=(Valthera)field(adapter,"rules");
            var route=(FrontierRoute)field(adapter,"route");
            var journal=(ValtheraJournal)field(field(adapter,"givers"),"journal");
            var loot=(ValtheraLoot)field(adapter,"loot");
            var ids=Files.readAllLines(Path.of("owners.txt")).stream().map(UUID::fromString).toList();
            check(new HashSet<>(ids).size()==7,"owners");
            CompletableFuture<Void> chain=CompletableFuture.completedFuture(null);
            for(int n=1;n<=7;n++){
                int f=n;
                var w=Bukkit.getWorld(TowerPortal.FLOORS.get(f-1)).getUID();
                var party=new ArrayList<Member>();
                for(int i=0;i<5;i++)party.add(seat(ids.get((f-1+i)%7),w,71,1));
                UpperHunts area=switch(f){case 1->null;case 2->route.forest();case 3->route.mines();default->route.floor(f);};
                var center=area==null?rules.arenaCenter():new Valthera.Point(area.arena().x(),area.arena().z());
                var roster=party.stream().map(m->new Entry(m,center)).toList();
                var target=area==null?rules.registry().get(GuardianTrial.ID):area.guardian();
                var attempt=new ValtheraLoot.Kill(host(f),party.getFirst().owner(),1,target.id(),target.maxLevel(),50);
                if(seal && f==1)chain=chain.thenComposeAsync(v->loot.settle(attempt).handle((r,e)->{
                    if(!warm){
                        check(r==null && e instanceof java.sql.SQLException && "Missing kill".equals(e.getMessage()),"raw paid before victory");
                        getLogger().info("trialseal-unproven-denied");
                    }else{
                        check(e==null && r!=null && !r.creditedNow(),"raw credited again");
                        getLogger().info("trialseal-history "+r.receipt()+" "+r.gold()+" "+r.xp());
                    }
                    return (Void)null;
                }),main);
                chain=chain.thenComposeAsync(v->{
                    var solo=loot.settleHunt(attempt,null,List.of());
                    var duo=loot.settleHunt(attempt,null,List.of(new HuntShare.Member(party.get(1).owner(),1,50)));
                    return CompletableFuture.allOf(solo.handle((r,e)->denied(r,e)),duo.handle((r,e)->denied(r,e)));
                },main).thenRun(()->getLogger().info("triallock-denied "+f+" solo+duo"));
                if(!warm)chain=chain.thenComposeAsync(v->GuardianTrial.prepare(rules,journal,roster,area,route.forest(),route),main)
                        .thenComposeAsync(trial->{
                    int min=Math.ceilDiv(trial.hp(rules),100);
                    var boss=area==null?rules.registry().get(GuardianTrial.ID):area.guardian();
                    var hero=party.getFirst();
                    trial.begin(host(f),party,min);
                    check(trial.support(party.get(1),hero,min),"support");
                    check(trial.damage(host(f),hero,min-1),"hit");
                    for(int i=2;i<5;i++)check(trial.damage(host(f),party.get(i),min),"departing");
                    var live=List.of(hero,party.get(1),seat(party.get(2).owner(),w,71,2),seat(party.get(3).owner(),w,72,1));
                    var kill=new ValtheraLoot.Kill(host(f),hero.owner(),1,boss.id(),boss.maxLevel(),50);
                    var wins=trial.finish(kill,hero.life(),live,1);
                    check(wins.size()==2 && wins.stream().allMatch(win->win.partySize()==5&&party.subList(0,2).contains(win.recipient()))
                            && trial.finish(kill,hero.life(),party,1).isEmpty(),"eligible");
                    var results=wins.stream().map(win->loot.guardian(win).thenCompose(r->{
                        check(r.creditedNow(),"first");
                        return loot.guardian(win).thenAccept(replay->check(!replay.creditedNow()&&r.receipt().equals(replay.receipt()),"duplicate"));
                    })).toArray(CompletableFuture[]::new);
                    return CompletableFuture.allOf(results);
                },main);
                for(int k=0;k<5;k++){
                    int i=k;var id=party.get(i).owner();
                    chain=chain.thenComposeAsync(v->loot.guardianReceipts(id,1,host(f)).thenCombine(
                            loot.guardianReceipts(id,1,null),(exact,recent)->{
                        var matching=recent.stream().filter(r->r.encounter().equals(host(f))).toList();
                        check(exact.equals(matching)&&exact.size()==(i<2?1:0),"owner "+id);
                        String proof="none";
                        if(i<2){
                            var rec=exact.getFirst();
                            check(rec.floor()==f&&!rec.reward().creditedNow(),"read");
                            proof=rec.reward().receipt()+" "+rec.reward().gold()+" "+rec.reward().xp();
                        }
                        getLogger().info("triallock-row "+f+" "+i+" "+id+" "+host(f)+" "+proof);
                        return (Void)null;
                    }),main);
                }
            }
            chain.whenCompleteAsync((v,t)->finish(t),main);
        }catch(Throwable t){finish(t);}
    },50);}
}

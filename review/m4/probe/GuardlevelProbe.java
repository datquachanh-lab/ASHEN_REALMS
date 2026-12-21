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

public final class GuardlevelProbe extends JavaPlugin {
    private record Attempt(int floor,Member attacker,Member healer,UpperHunts area,
                           CompletableFuture<GuardianTrial> pending){}
    private static Member participant(String owner,int epoch,UUID world,int level){
        return new Member(new Life(new SessionKey(UUID.fromString(owner),epoch),1,world),1,level);
    }
    private void fail(Throwable t){
        getLogger().log(java.util.logging.Level.SEVERE,"guardlevel-failed",t);
    }
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.guardlevel")&&Bukkit.getIp().equals("127.0.0.1")
                        &&Bukkit.getOnlinePlayers().isEmpty(),"not isolated");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                var adapter=field(field(core.getCombat(),"skills"),"valthera");
                var rules=(Valthera)field(adapter,"rules");
                var route=(FrontierRoute)field(adapter,"route");
                var journal=(ValtheraJournal)field(field(adapter,"givers"),"journal");
                var eligible=Files.readAllLines(Path.of("owners.txt"));
                boolean warm=Boolean.getBoolean("qa.warm");
                int epoch=warm?7:5;
                var attempts=new ArrayList<Attempt>();
                for(int n=1;n<=7;n++){
                    var w=Bukkit.getWorld(TowerPortal.FLOORS.get(n-1)).getUID();
                    var a=participant(eligible.get(n-1),epoch,w,49);
                    var b=participant(eligible.get(n%7),epoch,w,49);
                    UpperHunts area=switch(n){case 1->null;case 2->route.forest();case 3->route.mines();default->route.floor(n);};
                    var center=area==null?rules.arenaCenter():new Valthera.Point(area.arena().x(),area.arena().z());
                    var first=new Entry(a,center);
                    var second=new Entry(b,center);
                    var mixed=GuardianTrial.prepare(rules,journal,warm?List.of(second,first):List.of(first,second),area,route.forest(),route);
                    attempts.add(new Attempt(n,a,b,area,mixed));
                }
                final int start=Bukkit.getCurrentTick();
                Bukkit.getScheduler().runTaskTimer(this,task->{
                    if(attempts.stream().anyMatch(a->!a.pending.isDone())&&Bukkit.getCurrentTick()-start<180)return;
                    task.cancel();
                    try{
                        for(var a:attempts){
                            var t=a.pending.join();
                            var host=UUID.randomUUID();
                            var x=a.attacker;
                            var y=a.healer;
                            var nx=new Member(x.life(),1,50);
                            var ny=new Member(y.life(),1,50);
                            int min=Math.ceilDiv(t.hp(rules),100);
                            check(!t.matches(nx),"admission must stay strict");
                            t.begin(host,List.of(x,y),min);
                            check(t.damage(host,x,min-1)&&t.support(y,x,min-1),"initial");
                            check(!t.support(nx,x,min)&&!t.damage(host,new Member(nx.life(),2,50),min),"identity");
                            check(t.support(ny,nx,1)&&t.contribution(ny).orElseThrow().pendingAid()==min,"aid");
                            check(t.damage(host,nx,1)&&t.contribution(ny).orElseThrow().enough()
                                    &&t.contribution(nx).orElseThrow().credited()==min,"credit");
                            var boss=a.area==null?rules.registry().get(GuardianTrial.ID):a.area.guardian();
                            var kill=new ValtheraLoot.Kill(host,x.owner(),1,boss.id(),boss.maxLevel(),warm?50:49);
                            var live=List.of(nx,ny);
                            var wins=t.finish(kill,x.life(),live,1);
                            check(wins.size()==2 && wins.stream().map(Victory::recipient).collect(java.util.stream.Collectors.toSet())
                                    .equals(Set.copyOf(live)) && t.finish(kill,x.life(),live,1).isEmpty(),"finish");
                            getLogger().info("guardlevel-row "+a.floor+" "+boss.id()+" "+min+" "+kill.playerLevel()+" "+wins.size());
                        }
                        getLogger().info("guardlevel-verified warm="+warm);
                    }catch(Throwable t){fail(t);}
                    finally{getLogger().info("guardlevel-finished");}
                },1,1);
            }catch(Throwable t){fail(t);getLogger().info("guardlevel-finished");}
        },60);
    }
}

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

public final class GuardadviceProbe extends JavaPlugin {
    private record Attempt(int floor,Member ready,Member missing,UpperHunts area,
                           CompletableFuture<GuardianTrial> mixed,CompletableFuture<GuardianTrial> solo){}
    private static Member participant(String owner,int epoch,UUID world,int level){
        return new Member(new Life(new SessionKey(UUID.fromString(owner),epoch),1,world),1,level);
    }
    private void fail(Throwable t){
        getLogger().log(java.util.logging.Level.SEVERE,"guardadvice-failed",t);
    }
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.guardadvice")&&Bukkit.getIp().equals("127.0.0.1")
                        &&Bukkit.getOnlinePlayers().isEmpty(),"not isolated");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                var adapter=field(field(core.getCombat(),"skills"),"valthera");
                var rules=(Valthera)field(adapter,"rules");
                var route=(FrontierRoute)field(adapter,"route");
                var journal=(ValtheraJournal)field(field(adapter,"givers"),"journal");
                var eligible=Files.readAllLines(Path.of("owners.txt"));
                var missing=Files.readAllLines(Path.of("unkeyed.txt"));
                boolean warm=Boolean.getBoolean("qa.warm");
                int epoch=warm?7:5;
                var attempts=new ArrayList<Attempt>();
                for(int n=1;n<=7;n++){
                    var w=Bukkit.getWorld(TowerPortal.FLOORS.get(n-1)).getUID();
                    var a=participant(eligible.get(n-1),epoch,w,50);
                    var b=participant(missing.get(n-1),epoch,w,1);
                    UpperHunts area=switch(n){case 1->null;case 2->route.forest();case 3->route.mines();default->route.floor(n);};
                    var center=area==null?rules.arenaCenter():new Valthera.Point(area.arena().x(),area.arena().z());
                    var first=new Entry(a,center);
                    var second=new Entry(b,center);
                    var mixed=GuardianTrial.prepare(rules,journal,warm?List.of(second,first):List.of(first,second),area,route.forest(),route);
                    var solo=GuardianTrial.prepare(rules,journal,List.of(first),area,route.forest(),route);
                    attempts.add(new Attempt(n,a,b,area,mixed,solo));
                }
                final int start=Bukkit.getCurrentTick();
                Bukkit.getScheduler().runTaskTimer(this,task->{
                    if(attempts.stream().anyMatch(a->!a.mixed.isDone()||!a.solo.isDone())&&Bukkit.getCurrentTick()-start<180)return;
                    task.cancel();
                    try{
                        var arena=core.getClass().getClassLoader().loadClass("com.ashenrealms.rpg.listeners.GuardianArena");
                        var giver=arena.getDeclaredMethod("giver",Valthera.class,UpperHunts.class,int.class);
                        var advice=arena.getDeclaredMethod("keyAdvice",KeyDenied.class,Member.class,Valthera.Giver.class);
                        giver.setAccessible(true);advice.setAccessible(true);
                        for(var a:attempts){
                            check(a.mixed.isCompletedExceptionally()&&a.solo.isDone()&&a.solo.join().matches(a.ready),"admission "+a.floor);
                            try{a.mixed.join();throw new AssertionError("admitted");}
                            catch(CompletionException e){
                                var denial=(KeyDenied)e.getCause();
                                var contact=(Valthera.Giver)giver.invoke(null,rules,a.area,4);
                                var ok=((Optional<?>)advice.invoke(null,denial,a.ready,contact)).orElseThrow().toString();
                                var hint=((Optional<?>)advice.invoke(null,denial,a.missing,contact)).orElseThrow().toString();
                                var changed=participant(missing.get(a.floor-1),epoch+1,a.missing.life().world(),1);
                                check(((Optional<?>)advice.invoke(null,denial,changed,contact)).isEmpty(),"late reply");
                                check(ok.contains("hợp lệ")&&!ok.contains("/ashen quest")&&hint.contains("/ashen quest")
                                        &&hint.contains(contact.name()+" tại X "+contact.x()+" Y "+contact.y()+" Z "+contact.z())
                                        &&!hint.contains(a.ready.owner().toString())&&!ok.contains(a.missing.owner().toString()),"private advice");
                                getLogger().info("guardadvice-row "+a.floor+" "+contact.id()+" "+contact.x()+" "+contact.y()+" "+contact.z());
                            }
                        }
                        getLogger().info("guardadvice-verified warm="+warm);
                    }catch(Throwable t){fail(t);}
                    finally{getLogger().info("guardadvice-finished");}
                },1,1);
            }catch(Throwable t){fail(t);getLogger().info("guardadvice-finished");}
        },60);
    }
}

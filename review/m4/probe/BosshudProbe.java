package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.MobModels;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.valthera.GuardianTrial.*;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import org.bukkit.*;
import org.bukkit.boss.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.*;
import java.util.*;
import static qa.BossHealthProbe.*;

public final class BosshudProbe extends JavaPlugin {
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.bosshud") && Bukkit.getIp().equals("127.0.0.1")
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
                getLogger().info("bosshud-models="+accepted+" denied="+rejected);
                var adapter=field(field(core.getCombat(),"skills"),"valthera");
                check((Boolean)field(field(adapter,"arena"),"minimumContribution"),"setting");
                boolean warm=Boolean.getBoolean("qa.warm");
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
                            var kill=new ValtheraLoot.Kill(UUID.nameUUIDFromBytes("m4/guardian/bosshud".getBytes(java.nio.charset.StandardCharsets.UTF_8)),ids.getFirst(),1,region.guardian().id(),50,50);
                            var host=kill.encounter();
                            int hp=trial.hp(rules),threshold=Math.ceilDiv(hp,100);
                            trial.begin(host,members,threshold);
                            check(trial.damage(host,members.getFirst(),threshold-1),"before lethal");
                            check(trial.damage(host,members.get(3),threshold-1),"chip");
                            getLogger().info("bosshud-health="+hp+" threshold="+threshold+" warm="+warm);
                            check(trial.support(members.get(2),members.get(1),threshold),"early support");
                            var render=Class.forName("com.ashenrealms.rpg.listeners.GuardianContributionHud")
                                    .getDeclaredMethod("render",BossBar.class,Contribution.class);
                            render.setAccessible(true);
                            var tank=Bukkit.createBossBar("",BarColor.RED,BarStyle.SOLID);
                            var aid=Bukkit.createBossBar("",BarColor.RED,BarStyle.SOLID);
                            render.invoke(null,tank,trial.contribution(members.getFirst()).orElseThrow());
                            render.invoke(null,aid,trial.contribution(members.get(2)).orElseThrow());
                            check(tank.getTitle().endsWith("Còn 1") && tank.getProgress()<1 && tank.getProgress()>0.99,"near threshold");
                            check(aid.getTitle().endsWith("Hỗ trợ chờ "+threshold) && aid.getProgress()==0 && aid.getColor()==BarColor.YELLOW,"pending");
                            check(trial.damage(host,members.get(1),hp-3*threshold+1),"attacker");
                            check(!trial.support(members.get(3),members.get(0),0),"no overheal");
                            check(!trial.damage(UUID.randomUUID(),members.get(3),10),"wrong boss");
                            check(trial.damage(host,members.get(4),threshold),"departed");
                            render.invoke(null,aid,trial.contribution(members.get(2)).orElseThrow());
                            check(aid.getColor()==BarColor.GREEN && aid.getProgress()==1 && aid.getTitle().startsWith("Đủ đóng góp"),"earned");
                            check(tank.getColor()==BarColor.YELLOW && tank.getTitle().endsWith("Còn 1"),"independent");
                            var winners=trial.finish(kill,members.getFirst().life(),members.subList(0,4),1);
                            check(members.stream().allMatch(m->trial.contribution(m).isEmpty()),"closed");
                            getLogger().info("bosshud-bars=2 pending=0 earned=1 needed=1 closed=true");
                            check(winners.size()==3 && winners.stream().allMatch(v->v.partySize()==5 && members.subList(0,3).contains(v.recipient())),"credit");
                            check(trial.finish(kill,members.getFirst().life(),members).isEmpty(),"consumed");
                            Bukkit.getScheduler().runTaskAsynchronously(this,()->{
                                try{
                                    for(var v:winners){
                                        var r=loot.guardian(v).join();
                                        check(r.creditedNow()!=warm && !loot.guardian(v).join().creditedNow(),"replay");
                                        getLogger().info("bosshud-award="+v.recipient().owner()+" encounter="+host+" receipt="+r.receipt());
                                    }
                                    getLogger().info("bosshud-verified");
                                    getLogger().info("bosshud-finished");
                                }catch(Throwable e){fail(e);}
                            });
                        }catch(Throwable e){fail(e);}
                    }));
            }catch(Throwable e){fail(e);}
        },40);
    }
    void fail(Throwable e){
        getLogger().log(java.util.logging.Level.SEVERE,"bosshud-failed",e);
        getLogger().info("bosshud-finished");
    }
}

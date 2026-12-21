package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.GuardianTrial.*;
import java.util.*;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.*;
import static qa.BossHealthProbe.*;

/** Exercise actual party service on the world thread, then verify key admission on the DB worker. */
public final class PartyProbe extends JavaPlugin {
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.party") && Bukkit.getIp().equals("127.0.0.1")
                        && Bukkit.getOnlinePlayers().isEmpty(),"not isolated");
                boolean warm=Boolean.getBoolean("qa.warm");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                var skills=field(core.getCombat(),"skills");
                var party=field(field(skills,"party"),"manager");
                var adapter=field(skills,"valthera");
                var rules=(Valthera)field(adapter,"rules");
                var route=(FrontierRoute)field(adapter,"route");
                var journal=(ValtheraJournal)field(field(adapter,"givers"),"journal");
                var ids=Files.readAllLines(Path.of("owners.txt")).stream().map(UUID::fromString).toList();
                var worlds=TowerPortal.FLOORS.stream().map(n->Objects.requireNonNull(Bukkit.getWorld(n)).getUID()).toList();
                var seat=Class.forName(party.getClass().getName()+"$Seat",true,party.getClass().getClassLoader());
                var ctor=seat.getDeclaredConstructor(SessionKey.class,long.class);
                ctor.setAccessible(true);
                var seats=new ArrayList<Object>();
                int epoch=warm?44:42;
                for(UUID id:ids)seats.add(ctor.newInstance(new SessionKey(id,epoch),1L));
                var leader=seats.getFirst();
                check(((Collection<?>)call(party,"teams",new Class[]{})).isEmpty(),"previous parties leaked");
                check(call(party,"create",new Class[]{seat},leader).toString().equals("OK"),"create");
                var trials=new ArrayList<java.util.concurrent.CompletableFuture<GuardianTrial>>();
                for(int size=1;size<=5;size++){
                    if(size>1){
                        Object target=seats.get(size-1);
                        check(call(party,"invite",new Class[]{seat,seat,int.class},leader,target,200).toString().equals("OK"),"invite");
                        check(call(party,"answer",new Class[]{seat,seat,int.class,boolean.class},target,leader,201,true).toString().equals("OK"),"accept");
                    }
                    var roster=call(party,"roster",new Class[]{seat},leader);
                    var members=(List<?>)call(roster,"members",new Class[]{});
                    check(members.equals(seats.subList(0,size)),"wrong team");
                    check((boolean)call(party,"complete",new Class[]{roster.getClass(),Collection.class},roster,members),"party incomplete");
                    check(!(boolean)call(party,"compatible",new Class[]{roster.getClass(),seat},roster,seats.get(6)),"outsider");
                    for(int n=1;n<=7;n++){
                        UpperHunts r=switch(n){case 1->null;case 2->route.forest();case 3->route.mines();default->route.floor(n);};
                        var point=r==null?rules.arenaCenter():new Valthera.Point(r.arena().x(),r.arena().z());
                        var entries=new ArrayList<Entry>();
                        for(var m:members){
                            var key=(SessionKey)call(m,"session",new Class[]{});
                            entries.add(new Entry(new Member(new Life(key,1,worlds.get(n-1)),(long)call(m,"generation",new Class[]{}),50),point));
                        }
                        trials.add(GuardianTrial.prepare(rules,journal,entries,r,route.forest(),route));
                    }
                }
                check(call(party,"invite",new Class[]{seat,seat,int.class},leader,seats.get(5),210).toString().equals("FULL"),"sixth");
                Bukkit.getScheduler().runTaskAsynchronously(this,()->{
                    try{
                        for(int i=0;i<trials.size();i++){
                            int size=1+i/7,n=1+i%7;
                            var trial=trials.get(i).join();
                            var scale=trial.scale();
                            check(scale.aoe()==(size>=3) && scale.adds()==(size>=3),"adds");
                            check(trial.team().size()==size && trial.team().stream().allMatch(m->
                                m.life().world().equals(worlds.get(n-1)) && ids.subList(0,size).contains(m.owner())),"admission");
                            getLogger().info("party-floor="+n+" size="+size+" hp="+trial.hp(rules)+" hpScale="+scale.hpMultiplier()
                                    +" damageScale="+scale.damageMultiplier()+" adds="+scale.adds()+" aoe="+scale.aoe());
                        }
                        getLogger().info("party-verified warm="+warm+" cases="+trials.size());
                    }catch(Throwable t){fail(t);}
                    finally{getLogger().info("party-finished");}
                });
            }catch(Throwable t){fail(t);getLogger().info("party-finished");}
        },60);
    }
    void fail(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"party-failed",t);}
}

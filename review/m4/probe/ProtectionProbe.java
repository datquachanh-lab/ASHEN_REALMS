package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.MobModels;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.valthera.GuardianTrial.*;
import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.resources.*;
import com.ashenrealms.rpg.stats.*;
import com.ashenrealms.rpg.character.SessionRegistry;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.*;
import java.util.*;
import static qa.BossHealthProbe.*;

public final class ProtectionProbe extends JavaPlugin {
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.protection") && Bukkit.getIp().equals("127.0.0.1")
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
                getLogger().info("protection-models="+accepted+" denied="+rejected);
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
                var sessions=new SessionRegistry();
                var resources=new ResourceManager(ResourceMaxChangePolicy.CLAMP_CURRENT);
                var life=new CombatLife(sessions,resources,new CombatClock(System::nanoTime));
                var members=ids.stream().limit(5).map(id->new Member(new Life(sessions.beginSession(id),1,world),1,50)).toList();
                var roster=members.stream().map(m->new Entry(m,new Valthera.Point(region.arena().x(),region.arena().z()))).toList();
                GuardianTrial.prepare(rules,journal,roster,region,route.forest(),route).whenComplete((trial,error)->
                    Bukkit.getScheduler().runTask(this,()->{
                        try{
                            if(error!=null)throw new IllegalStateException(error);
                            var kill=new ValtheraLoot.Kill(UUID.randomUUID(),ids.getFirst(),1,region.guardian().id(),50,50);
                            var host=kill.encounter();
                            trial.begin(host,members);
                            intercept(trial,host,members,life,resources);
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
                                        getLogger().info("protection-award="+v.recipient().owner()+" encounter="+host+" receipt="+r.receipt());
                                    }
                                    getLogger().info("protection-verified");
                                    getLogger().info("protection-finished");
                                }catch(Throwable e){fail(e);}
                            });
                        }catch(Throwable e){fail(e);}
                    }));
            }catch(Throwable e){fail(e);}
        },40);
    }
    private void intercept(GuardianTrial trial,UUID host,List<Member> team,CombatLife life,ResourceManager resources){
        Member ally=team.get(1),protector=team.get(2);
        for(var m:List.of(ally,protector)){
            resources.initializeOrSync(m.owner(),new StatManager(null,null,null).recalculateUnassigned(m.owner()));
            life.enter(m.life().session());
        }
        var hits=new CombatHits(life,resources,new CombatHits.Hooks(){
            public SessionKey bondRecipient(SessionKey k){return protector.life().session();}
            public DamageInput.Armor armor(SessionKey k){return new DamageInput.Armor(0,0,0,0);}
            public void lethal(SessionKey k,boolean exempt){throw new AssertionError("lethal");}
        });
        var events=new ArrayList<CombatHits.Protection>();
        hits.observeProtection(events::add);
        var attack=new CombatHits.Attack(DamageType.TRUE,new DamageInput.Power(20,0,1),DamageInput.Critical.disabled(),0,0,1,false,false,null);
        var policy=new CombatHits.Policy(true,false,false,false,false);
        hits.mobHit(UUID.randomUUID(),ally.life().session(),CombatHits.Cause.DIRECT,policy,attack,0);
        hits.mobHit(host,ally.life().session(),CombatHits.Cause.PROJECTILE,policy,attack,0);
        check(events.size()==2 && !trial.protection(events.getFirst(),protector,ally),"unrelated hit");
        var e=events.getLast();
        check(!trial.protection(new CombatHits.Protection(e.ally(),e.protector(),e.primary(),events.getFirst().redirected()),protector,ally),"mixed strikes");
        check(!trial.protection(new CombatHits.Protection(e.ally(),new SessionKey(protector.owner(),e.protector().sessionEpoch()+1),e.primary(),e.redirected()),protector,ally),"stale");
        check(e.primary().appliedHp()==15 && e.redirected().appliedHp()==5 && trial.protection(e,protector,ally),"redirect");
        getLogger().info("protection-intercept="+protector.owner()+" ally="+ally.owner()+" hp=15+5");
    }
    void fail(Throwable e){
        getLogger().log(java.util.logging.Level.SEVERE,"protection-failed",e);
        getLogger().info("protection-finished");
    }
}

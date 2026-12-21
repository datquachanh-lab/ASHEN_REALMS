package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.EternalCouncil.*;
import com.ashenrealms.rpg.world.valthera.GuardianTrial.*;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.*;
import java.util.*;
import static qa.BossHealthProbe.*;

public final class PrestigeProbe extends JavaPlugin {
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.prestige") && Bukkit.getIp().equals("127.0.0.1")
                        && Bukkit.getOnlinePlayers().isEmpty(),"not isolated");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                var adapter=field(field(core.getCombat(),"skills"),"valthera");
                var givers=field(adapter,"givers");
                var journal=(ValtheraJournal)field(givers,"journal");
                var route=(FrontierRoute)field(givers,"route");
                var rules=(Valthera)field(adapter,"rules");
                var rep=(FactionReputation)field(givers,"reputation");
                var cycle=(Cycle)field(givers,"cycle");
                var loot=(ValtheraLoot)field(adapter,"loot");
                check(rep!=null && field(loot,"reputation")==rep,"reputation service");
                var ids=Files.readAllLines(Path.of("owners.txt")).stream().map(UUID::fromString).toList();
                check(new HashSet<>(ids).size()==7,"owners");
                var hub=Bukkit.getWorld("world_nexus");
                check(hub!=null && hub.getWorldType()==WorldType.FLAT,"hub");
                for(int n=1;n<=7;n++){
                    var block=hub.getBlockAt((n-4)*6,100,-32);
                    var old=block.getState();
                    try{
                        block.setType(Material.LECTERN,false);
                        check(block.getType()==Material.LECTERN && FactionReputation.desk(hub.getName(),block.getX(),
                                block.getY(),block.getZ())==n,"desk");
                    }finally{check(old.update(true,false),"restore");}
                }
                var region=route.floor(7);
                UUID world=Bukkit.getWorld(region.worldName()).getUID();
                Bukkit.getScheduler().runTaskAsynchronously(this,()->{
                    try{
                        for(int n=1;n<=7;n++){
                            var id=ids.get(n-1);
                            check(rep.view(id,1,n,null).join().faction()==null,"fresh");
                            var oath=new Altar(Faction.values()[(n-1)%6],null);
                            check(journal.council(id,1,route,cycle,oath,true).join().recorded(),"pledge");
                            var initial=rep.view(id,1,n,null).join();
                            check(initial.points()==0 && initial.faction()==oath.faction(),"no backfill");
                            var q=initial.quote();
                            var a=rep.view(id,1,n,q);
                            var b=rep.view(id,1,n,q);
                            check(a.join().paid()!=b.join().paid() && b.join().points()==5,"gift claim");
                            for(int i=0;i<6;i++){
                                var k=new ValtheraLoot.Kill(UUID.randomUUID(),id,1,"aetherion_astral_stag",region.book().require(
                                    region.worldName(),"aetherion_astral_stag").mob().maxLevel(),50);
                                check(loot.settle(k).join().creditedNow()&&!loot.settle(k).join().creditedNow(),"hunt");
                            }
                            var m=new Member(new Life(new SessionKey(id,77+n),1,world),1,50);
                            var roster=List.of(new Entry(m,new Valthera.Point(region.arena().x(),region.arena().z())));
                            for(int i=0;i<2;i++){
                                var trial=GuardianTrial.prepare(rules,journal,roster,region,route.forest(),route).join();
                                var k=new ValtheraLoot.Kill(UUID.randomUUID(),id,1,region.guardian().id(),50,50);
                                trial.begin(k.encounter(),List.of(m));
                                var win=trial.finish(k,m.life(),List.of(m)).getFirst();
                                check(loot.guardian(win).join().creditedNow() && !loot.guardian(win).join().creditedNow(),"boss");
                            }
                            var end=rep.view(id,1,n%7+1,null).join();
                            check(end.donated() && end.quote()==null && end.points()==40 && end.hunts()==5 && end.guardians()==1,"final");
                            getLogger().info("prestige-award="+id+" faction="+end.faction()+" material="+FactionReputation.material(n)
                                    +" before="+q.balance()+" points="+end.points()+" daily="+end.hunts()+" guardian="+end.guardians());
                        }
                        getLogger().info("prestige-verified");
                        getLogger().info("prestige-finished");
                    }catch(Throwable e){fail(e);}
                });
            }catch(Throwable e){fail(e);}
        },40);
    }
    void fail(Throwable e){
        getLogger().log(java.util.logging.Level.SEVERE,"prestige-failed",e);
        getLogger().info("prestige-finished");
    }
}

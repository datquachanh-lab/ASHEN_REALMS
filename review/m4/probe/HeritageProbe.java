package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.resources.ResourceType;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.*;
import java.util.*;
import static qa.BossHealthProbe.*;

/** No client. Real block placement on disposable flat copies; synthetic hits and timer. */
public final class HeritageProbe extends JavaPlugin {
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.heritage") && Bukkit.getIp().equals("127.0.0.1")
                        && Bukkit.getOnlinePlayers().isEmpty(),"not isolated");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                var adapter=field(field(core.getCombat(),"skills"),"valthera");
                var givers=field(adapter,"givers");
                check(Boolean.TRUE.equals(field(givers,"heritageEnabled")),"disabled");
                var journal=(ValtheraJournal)field(givers,"journal");
                var route=(FrontierRoute)field(givers,"route");
                var hunt=(AlphaHunt)field(adapter,"hunt");
                var loot=(ValtheraLoot)field(adapter,"loot");
                var ids=Files.readAllLines(Path.of("owners.txt")).stream().map(UUID::fromString).toList();
                check(new HashSet<>(ids).size()==7,"owners");
                for(var q:Heritage.values()){
                    var w=Bukkit.getWorld(q.world);
                    check(w!=null && w.getWorldType()==WorldType.FLAT && w.getPlayers().isEmpty(),"flat");
                    for(var s:q.sites){
                        var b=w.getBlockAt(s.x(),s.y(),s.z());
                        var original=b.getState();
                        try{
                            b.setType(Material.valueOf(s.material()),false);
                            check(q.index(b.getX(),b.getY(),b.getZ(),b.getType().name())==q.sites.indexOf(s),"site");
                            getLogger().info("heritage-site="+q.id+" "+s.x()+" "+s.y()+" "+s.z()+" "+s.material());
                        }finally{check(original.update(true,false),"restore");}
                    }
                }
                UUID world=Bukkit.getWorld(Heritage.ALPHA.world).getUID();
                Bukkit.getScheduler().runTaskAsynchronously(this,()->{
                    try{
                        var forest=route.forest();
                        for(var q:Heritage.values()){
                            UUID id=ids.get(q.floor-1);
                            check(journal.finale(id,1,route).join(),"eligibility");
                            check(journal.heritage(id,1,q,0,forest,route,false).join().award()==0,"start");
                            if(q==Heritage.ALPHA){
                                var spec=forest.book.require(q.world,Heritage.PREY).mob();
                                var life=new Life(new SessionKey(id,123),1,world);
                                for(int i=0;i<2;i++){
                                    var k=new ValtheraLoot.Kill(UUID.randomUUID(),id,1,Heritage.PREY,spec.maxLevel(),50);
                                    hunt.track(k.encounter(),spec.hp());
                                    hunt.damage(k.encounter(),life,1,spec.hp()/2d);
                                    if(i==0)hunt.onResourceRestored(id,ResourceType.HP,1,10);
                                    hunt.damage(k.encounter(),life,1,spec.hp()/2d);
                                    var proof=hunt.finish(k);
                                    check((proof==null)==(i==0),"alpha");
                                    var gain=loot.settleHunt(k,proof).join();
                                    check(gain.creditedNow(),"kill");
                                    if(i==0)check(journal.heritage(id,1,q,0,forest,route,false).join().award()==0,"early claim");
                                    getLogger().info("heritage-attack="+i+" kill="+k.encounter()+" eligible="+(proof!=null)+" gold="+gain.gold());
                                }
                            }else{
                                check(journal.heritage(id,1,q,1,forest,route,false).join().ignited()==(q==Heritage.FIRE),"ignite");
                                if(q==Heritage.FIRE)check(journal.heritage(id,1,q,2,forest,route,false).join().message().contains("Lửa đã tắt"),"time");
                                check(journal.heritage(id,1,q,2,forest,route,q==Heritage.FIRE).join().message().equals(q.hint(3)),"last");
                            }
                            var a=journal.heritage(id,1,q,0,forest,route,false);
                            var b=journal.heritage(id,1,q,0,forest,route,false);
                            check(a.join().award()+b.join().award()==q.gold,"credit");
                            check(journal.heritage(id,1,q,0,forest,route,false).join().award()==0,"duplicate");
                            getLogger().info("heritage-award="+q.id+" owner="+id+" gold="+q.gold+" balance="+b.join().gold());
                        }
                        getLogger().info("heritage-verified");
                        getLogger().info("heritage-finished");
                    }catch(Throwable e){fail(e);}
                });
            }catch(Throwable e){fail(e);}
        },40);
    }
    void fail(Throwable e){
        getLogger().log(java.util.logging.Level.SEVERE,"heritage-failed",e);
        getLogger().info("heritage-finished");
    }
}

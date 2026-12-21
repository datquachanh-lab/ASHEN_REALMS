package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.character.*;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.database.*;
import com.ashenrealms.rpg.world.valthera.*;
import org.bukkit.Bukkit;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import static qa.BossHealthProbe.check;

/** Disposable M4 server only. Exercises settlement with synthetic claims, never player kills. */
public final class GainProbe extends JavaPlugin {
    @Override public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            check(Boolean.getBoolean("qa.gain") && Bukkit.getOnlinePlayers().isEmpty()
                    && Bukkit.getIp().equals("127.0.0.1") && Bukkit.getWorld("floor_01_valthera")!=null,"isolation");
            var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
            var manager=core.getCharacterManager();
            var db=core.getDatabaseManager();
            Bukkit.getScheduler().runTaskAsynchronously(this,()->{
                try {
                    var rules=Valthera.load();
                    var loot=new ValtheraLoot(db,rules,manager);
                    var repo=new CharacterRepository();
                    var wallet=new MaterialWalletRepository();
                    int n=0;
                    for(var mob:rules.registry().values()){
                        UUID id=UUID.randomUUID();
                        String name="QAVal"+(++n);
                        check(manager.loadPlayer(id,name).join().isEmpty(),"new");
                        check(manager.selectRace(id,name,Race.HUMAN).join().name().equals("SUCCESS"),"race");
                        int lvl=mob.maxLevel();
                        var kill=new ValtheraLoot.Kill(UUID.randomUUID(),id,1,mob.id(),lvl,1);
                        var first=loot.settle(kill);
                        var next=loot.settle(kill);
                        var r=first.join();
                        var replay=next.join();
                        check(r.creditedNow() && !replay.creditedNow() && r.receipt().equals(replay.receipt())
                                && r.gold()==replay.gold() && r.xp()==replay.xp() && r.materials().equals(replay.materials()),"replay");
                        double f=lvl>=6?1.1:1;
                        check(r.gold()>=Math.round(mob.goldMin()*f) && r.gold()<=Math.round(mob.goldMax()*f)
                                && r.xp()==Math.round(mob.xp()*f),"ranges");
                        var cached=manager.getCached(id).orElseThrow();
                        manager.unloadPlayer(id).join();
                        var row=db.forGeneration(id,1,c->{
                            var m=wallet.getAllBalances(c,id);
                            check(m.size()==r.materials().size(),"wallet");
                            r.materials().forEach((k,v)->check(m.get(k)==v.longValue(),"qty"));
                            var receipt=new ItemTransactionLedger().findByTxId(c,r.receipt()).orElseThrow();
                            check(receipt.intact() && receipt.ownerUuid().equals(id) && receipt.generation()==1 &&
                                receipt.state()==ItemTransactionLedger.TxState.DELIVERED,"receipt");
                            return repo.findByUuid(c,id).orElseThrow();
                        }).join();
                        long total=row.getXp();
                        for(int i=1;i<row.getLevel();i++)total+=XpProgression.requiredXp(i);
                        check(total==r.xp() && row.getGold()==r.gold() && row.getGold()==cached.getGold()
                                && row.getXp()==cached.getXp() && row.getLevel()==cached.getLevel(),"cache");
                        getLogger().info("gain-row "+mob.id()+" "+id+" "+r);
                    }
                    check(n==23,"species");
                    getLogger().info("gain-verified="+n);
                }catch(Throwable e){getLogger().severe("gain-failed "+e);e.printStackTrace();}
                finally {getLogger().info("gain-finished");}
            });
        },60L);
    }
}

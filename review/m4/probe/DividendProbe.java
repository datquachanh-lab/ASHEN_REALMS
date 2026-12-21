package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.valthera.*;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.*;
import java.util.*;
import static qa.BossHealthProbe.*;

/** Four service settlements on a fresh synthetic SQLite fixture. No inventory, AI or client input. */
public final class DividendProbe extends JavaPlugin {
    @Override public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.dividend") && Bukkit.getIp().equals("127.0.0.1")
                        && Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_bossbook","dividend","server"))
                        && Bukkit.getPort()==25755 && Bukkit.getOnlinePlayers().isEmpty(),"not isolated");
                boolean warm=Boolean.getBoolean("qa.warm");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                var adapter=field(field(core.getCombat(),"skills"),"valthera");
                var loot=(ValtheraLoot)field(adapter,"loot");
                var ids=Files.readAllLines(Path.of("owners.txt")).stream().map(UUID::fromString).toList();
                check(ids.size()==5 && new HashSet<>(ids).size()==5,"owners");
                Bukkit.getScheduler().runTaskAsynchronously(this,()->{
                    try{
                        var peers=ids.subList(1,5).stream().map(id->new HuntShare.Member(id,1,1)).toList();
                        for(int size:new int[]{2,3,4,5}){
                            UUID encounter=UUID.nameUUIDFromBytes(("qa/m4/dividend/"+size).getBytes(java.nio.charset.StandardCharsets.UTF_8));
                            var kill=new ValtheraLoot.Kill(encounter,ids.getFirst(),1,"valthera_ashen_wolf",1,1);
                            var result=loot.settleHunt(kill,null,peers.subList(0,size-1)).join();
                            check(result.creditedNow()!=warm && result.xp()==25-(size-1)*(25/size),"payout");
                            check(!loot.settleHunt(kill,null,peers.reversed()).join().creditedNow(),"duplicate");
                            check(!loot.settle(kill).join().creditedNow(),"solo replay");
                            getLogger().info("dividend-size="+size+" encounter="+encounter+" tx="+result.receipt()+" granted="+result.creditedNow());
                        }
                        getLogger().info("dividend-verified warm="+warm+" encounters=4 owners=5");
                    }catch(Throwable t){fail(t);}
                    finally{getLogger().info("dividend-finished");}
                });
            }catch(Throwable t){fail(t);getLogger().info("dividend-finished");}
        },60);
    }
    void fail(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"dividend-failed",t);}
}

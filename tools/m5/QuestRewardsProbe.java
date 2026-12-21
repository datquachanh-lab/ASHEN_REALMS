package qa;

import com.ashenrealms.rpg.AshenRPG;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import static qa.BossHealthProbe.*;

public final class QuestRewardsProbe extends JavaPlugin {
    public void onEnable(){Bukkit.getScheduler().runTaskLater(this,this::sample,140);}
    @SuppressWarnings("unchecked")
    void sample(){
        try{
            check(Boolean.getBoolean("qa.fit") && Bukkit.getIp().equals("127.0.0.1") && Bukkit.getPort()==25755
                && Bukkit.getOnlinePlayers().isEmpty() && java.nio.file.Path.of("").toRealPath().endsWith(java.nio.file.Path.of(".runtime_sandbox","m4_summit05","server")),"sandbox");
            var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
            var service=field(field(core.getCombat(),"skills"),"valthera");
            var owners=new String(getResource("council-owners.txt").readAllBytes(),java.nio.charset.StandardCharsets.UTF_8)
                .lines().map(UUID::fromString).toList();
            check(owners.size()==7 && new HashSet<>(owners).size()==7,"fixture");
            var reads=new ArrayList<CompletableFuture<List<String>>>();
            for(var owner:owners)for(int floor=0;floor<=7;floor++){
                reads.add((CompletableFuture<List<String>>)call(service,"rewards",
                    new Class[]{UUID.class,long.class,int.class},owner,1L,floor));
            }
            CompletableFuture.allOf(reads.toArray(CompletableFuture[]::new)).whenComplete((ignored,error)->{
                try{
                    if(error!=null)throw new IllegalStateException(error);
                    for(int i=0;i<reads.size();i++){
                        var page=reads.get(i).join();
                        int floor=i%8;
                        check(page.size()==(floor==0?9:7),"page size "+i);
                        for(int line=0;line<page.size();line++){
                            getLogger().info("reward-line "+(i/8)+" "+floor+" "+line+" "+page.get(line));
                        }
                    }
                    getLogger().info("survey-ended summit 56 rewards");
                }catch(Throwable e){getLogger().log(java.util.logging.Level.SEVERE,"survey-error rewards",e);}
            });
        }catch(Throwable e){getLogger().log(java.util.logging.Level.SEVERE,"survey-error rewards",e);}
    }
}

package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.valthera.EternalCouncil.*;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import static qa.BossHealthProbe.*;

public final class CouncilReadProbe extends JavaPlugin {
    public void onEnable(){Bukkit.getScheduler().runTaskLater(this,this::sample,140);}
    @SuppressWarnings("unchecked")
    void sample(){
        try{
            check(Boolean.getBoolean("qa.fit") && Bukkit.getIp().equals("127.0.0.1") && Bukkit.getPort()==25755
                && Bukkit.getOnlinePlayers().isEmpty() && java.nio.file.Path.of("").toRealPath().endsWith(java.nio.file.Path.of(".runtime_sandbox","m4_summit05","server")),"sandbox");
            var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
            var service=field(field(core.getCombat(),"skills"),"valthera");
            var w=Bukkit.getWorld(TowerPortal.FINALE);
            for(var e:Ending.values()){
                int x=e.altarX();
                check(w.loadChunk(x>>4,-1,false) && w.getBlockAt(x,100,-12).getType()==Material.LECTERN,"lectern");
                check(Altar.at(w.getName(),x,100,-12).choice()==e,"alignment");
                check(w.getBlockAt(x,99,-11).getType().isSolid() && w.getBlockAt(x,100,-11).isEmpty()
                    && w.getBlockAt(x,101,-11).isEmpty(),"approach");
                getLogger().info("lectern-ok "+e+" "+x);
            }
            var owners=new String(getResource("council-owners.txt").readAllBytes(),java.nio.charset.StandardCharsets.UTF_8)
                .lines().map(UUID::fromString).toList();
            check(owners.size()==7 && new HashSet<>(owners).size()==7,"fixture");
            var reads=new ArrayList<CompletableFuture<List<String>>>();
            for(var owner:owners)reads.add((CompletableFuture<List<String>>)call(service,"councilGuide",
                new Class[]{UUID.class,long.class},owner,1L));
            CompletableFuture.allOf(reads.toArray(CompletableFuture[]::new)).whenComplete((ignored,error)->{
                try{
                    if(error!=null)throw new IllegalStateException(error);
                    for(int i=0;i<7;i++){
                        String page=String.join(" ",reads.get(i).join());
                        check(page.contains("2 phiếu") && page.contains("Mùa đã chốt") && page.contains(Ending.MORTAL_FREEDOM.title)
                            && page.contains("X 9") && page.contains("/ashen tower") && !page.contains("Shift"),"closed");
                        check(page.contains("Phiếu của bạn")== (i<2),"personal");
                        getLogger().info("guide-ok "+i+" "+page);
                    }
                    getLogger().info("survey-ended summit 7 council");
                }catch(Throwable e){getLogger().log(java.util.logging.Level.SEVERE,"survey-error guide",e);}
            });
        }catch(Throwable e){getLogger().log(java.util.logging.Level.SEVERE,"survey-error council",e);}
    }
}

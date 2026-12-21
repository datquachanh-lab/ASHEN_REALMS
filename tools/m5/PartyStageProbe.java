package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.valthera.EndlessTower.Stage;
import java.nio.file.Path;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import org.bukkit.Bukkit;
import org.bukkit.plugin.java.JavaPlugin;
import static qa.BossHealthProbe.*;

public final class PartyStageProbe extends JavaPlugin {
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{start();}catch(Throwable t){fail(t);}
        },140);
    }
    private void fail(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"survey-error stage",t);}
    @SuppressWarnings("unchecked")
    private void start()throws Exception{
        check(Boolean.getBoolean("qa.fit") && Bukkit.getIp().equals("127.0.0.1") && Bukkit.getPort()==25755
                && Bukkit.getOnlinePlayers().isEmpty() && Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_summit05","server")),"sandbox");
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        var skills=field(core.getCombat(),"skills");
        check((boolean)call(skills,"endlessActive",new Class[]{}),"season");
        var adapter=field(skills,"valthera");
        List<UUID> ids;
        try(var in=new java.io.BufferedReader(getTextResource("council-owners.txt"))){ids=in.lines().map(UUID::fromString).toList();}
        check(ids.size()==7 && new HashSet<>(ids).size()==7,"owners");
        var results=new ArrayList<CompletableFuture<Stage>>();
        for(var id:ids)results.add((CompletableFuture<Stage>)call(adapter,"endlessStage",new Class[]{UUID.class,long.class},id,1L));
        var compare=Class.forName("com.ashenrealms.rpg.listeners.PartyReadiness",true,core.getClass().getClassLoader())
                .getDeclaredMethod("comparison",int.class,List.class);
        compare.setAccessible(true);
        CompletableFuture.allOf(results.toArray(CompletableFuture[]::new)).whenComplete((v,error)->
            Bukkit.getScheduler().runTask(this,()->{
                try{
                    if(error!=null)throw new IllegalStateException(error);
                    check(Bukkit.getOnlinePlayers().isEmpty(),"unexpected login");
                    int same=0,diff=0;
                    for(int i=0;i<7;i++){
                        var step=results.get(i).join();
                        check(step.floor()==1 && step.number()==(i<2?1:8) && step.lap()==(i<2?1:2),"stage "+i);
                        getLogger().info("stage-read "+i+" "+step.number()+" "+step.label());
                        for(int j=0;j<i;j++){
                            String text=(String)compare.invoke(null,2,List.of(results.get(j).join().number(),step.number()));
                            if(j<2 && i>=2){check(text.contains("Khác chặng"),"mismatch");diff++;}
                            else{check(text.contains("cùng chặng"),"match");same++;}
                        }
                    }
                    check(same==11 && diff==10,"pairs");
                    getLogger().info("survey-ended summit 21 stage pairs aligned="+same+" mismatch="+diff);
                }catch(Throwable t){fail(t);}
            }));
    }
}

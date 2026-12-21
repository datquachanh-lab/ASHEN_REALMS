package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.world.TowerPortal;
import org.bukkit.Bukkit;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.Path;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import static qa.BossHealthProbe.*;

public final class PartyKeyProbe extends JavaPlugin {
    public void onEnable(){Bukkit.getScheduler().runTaskLater(this,this::start,140);}
    private void fail(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"survey-error keys",t);}
    @SuppressWarnings("unchecked")
    private void start(){
        try{
            check(Boolean.getBoolean("qa.fit") && Bukkit.getIp().equals("127.0.0.1") && Bukkit.getPort()==25755
                    && Bukkit.getOnlinePlayers().isEmpty() && Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_summit05","server")),"sandbox");
            var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
            var adapter=field(field(core.getCombat(),"skills"),"valthera");
            var arenas=new ArrayList<Object>();
            for(var name:List.of("arena","grove","forge"))arenas.add(field(adapter,name));
            for(int i=3;i<7;i++)arenas.add(((Map<?,?>)field(adapter,"frontierArenas")).get(TowerPortal.FLOORS.get(i)));
            var seat=Class.forName("com.ashenrealms.rpg.listeners.PartyManager$Seat",true,core.getClass().getClassLoader());
            var ctor=seat.getDeclaredConstructor(SessionKey.class,long.class);
            ctor.setAccessible(true);
            var session=new SessionKey(UUID.fromString("30a42e28-5dc5-4046-9436-f37d9b09b834"),1);
            var checks=new ArrayList<CompletableFuture<Boolean>>();
            var denied=new ArrayList<CompletableFuture<String>>();
            for(var arena:arenas){
                check(((Map<?,?>)field(arena,"queued")).isEmpty(),"not empty");
                checks.add((CompletableFuture<Boolean>)call(arena,"checkKey",new Class[]{seat},ctor.newInstance(session,1L)));
                var stale=(CompletableFuture<Boolean>)call(arena,"checkKey",new Class[]{seat},ctor.newInstance(session,2L));
                denied.add(stale.handle((ok,error)->{
                    if(error==null)throw new AssertionError("expected generation fence");
                    while(error.getCause()!=null)error=error.getCause();
                    return error.getClass().getSimpleName()+" "+error.getMessage();
                }));
            }
            var all=new ArrayList<CompletableFuture<?>>(checks);
            all.addAll(denied);
            CompletableFuture.allOf(all.toArray(CompletableFuture[]::new)).whenComplete((v,e)->Bukkit.getScheduler().runTask(this,()->{
                try{
                    if(e!=null)throw new IllegalStateException(e);
                    for(int i=0;i<7;i++){
                        var arena=arenas.get(i);
                        check(checks.get(i).join()==(i<4),"key "+i);
                        check(((Map<?,?>)field(arena,"queued")).isEmpty() && field(arena,"trial")==null && field(arena,"verification")==null,"registration");
                        String hint=(String)call(arena,"missingKey",new Class[]{});
                        getLogger().info("key-read "+(i+1)+" "+checks.get(i).join()+" "+denied.get(i).join()+" | "+hint);
                    }
                    getLogger().info("survey-ended summit 7 keys");
                }catch(Throwable t){fail(t);}
            }));
        }catch(Throwable t){fail(t);}
    }
}

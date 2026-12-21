package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.*;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import static qa.BossHealthProbe.*;

public final class EternalProbe extends JavaPlugin {
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{verify();}catch(Throwable e){fail(e);}
        },40);
    }
    void fail(Throwable e){
        getLogger().log(java.util.logging.Level.SEVERE,"eternal-failed",e);
        getLogger().info("eternal-finished");
    }
    void verify() throws Exception{
        check(Boolean.getBoolean("qa.eternal") && Bukkit.getIp().equals("127.0.0.1") && Bukkit.getOnlinePlayers().isEmpty(),"isolated");
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        var skills=field(core.getCombat(),"skills");
        var adapter=field(skills,"valthera");
        var gate=Class.forName("com.ashenrealms.rpg.listeners.TrainingGate",true,core.getClass().getClassLoader())
                .getDeclaredMethod("safeLanding",Location.class,Material.class,String.class);
        gate.setAccessible(true);
        for(var route:List.of(TowerPortal.Route.ETERNAL,TowerPortal.Route.ETERNAL_HOME)){
            check((Boolean)call(skills,"routeEnabled",new Class[]{TowerPortal.Route.class},route),"disabled");
            var d=route.destination(null);
            var w=Bukkit.getWorld(d.world());
            check(w!=null && w.getWorldType()==WorldType.FLAT && w.getPlayers().isEmpty(),"flat");
            var at=new Location(w,d.x()+.5,d.y(),d.z()+.5);
            var block=w.getBlockAt(d.x(),d.y()-1,d.z());
            var original=block.getType();
            check((original.isAir()||original==Material.GOLD_BLOCK) && at.getBlock().getType().isAir(),"unknown platform");
            block.setType(Material.AIR,false);
            check(!(Boolean)gate.invoke(null,at,Material.GOLD_BLOCK,d.world()),"void");
            block.setType(Material.GOLD_BLOCK,false);
            check((Boolean)gate.invoke(null,at,Material.GOLD_BLOCK,d.world()),"safe");
            at.getBlock().setType(Material.STONE,false);
            check(!(Boolean)gate.invoke(null,at,Material.GOLD_BLOCK,d.world()),"blocked");
            at.getBlock().setType(Material.AIR,false);
            block.setType(original,false);
            getLogger().info("eternal-landing="+d.world()+" uuid="+w.getUID()+" void=false gold=true obstructed=false");
        }
        int count=0;
        for(var world:TowerPortal.FLOORS)for(var line:Files.readAllLines(Path.of("models.txt"))){
            var id=line.split(" ")[1];
            if(MobModels.permits(world,id,id))count++;
            check(!MobModels.permits(TowerPortal.FINALE,id,id),"foreign");
        }
        check(count==161,"model count");
        var id=UUID.fromString(Files.readString(Path.of("owner.txt")).trim());
        var manager=core.getCharacterManager();
        Bukkit.getScheduler().runTaskAsynchronously(this,()->{
            try{
                long epoch=manager.sessions().beginSession(id).sessionEpoch();
                var row=manager.loadPlayer(id,"QA",epoch).join().orElseThrow();
                check(row.generation()==1 && row.getLevel()==50 && row.getCurrentFloor()==1,"profile");
                check(manager.mayEnterDawnwatch(id,1,epoch).join() && !manager.mayEnterDawnwatch(id,1,epoch+1).join()
                        && !manager.mayEnterDawnwatch(id,2,epoch).join(),"origin");
                for(int i=0;i<2;i++)check(Boolean.TRUE.equals(((CompletableFuture<?>)call(adapter,"finale",
                        new Class[]{UUID.class,long.class},id,1L)).join()),"finale");
                manager.unloadPlayer(id,epoch).join();
                getLogger().info("eternal-verified owner="+id+" gen=1 level=50 staleEpoch=false staleGen=false reads=2 forbiddenModels=161");
                getLogger().info("eternal-finished");
            }catch(Throwable e){fail(e);}
        });
    }
}

package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.TowerPortal;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import static qa.BossHealthProbe.*;

/** Real access reads and physical landing checks, synthetic character. No login. */
public final class SunfangProbe extends JavaPlugin {
    @Override public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{checkGate();}catch(Throwable e){fail(e);}
        },50);
    }
    private void fail(Throwable t){
        getLogger().log(java.util.logging.Level.SEVERE,"sunfang-failed",t);
        getLogger().info("sunfang-finished");
    }
    private void checkGate()throws Exception{
        check(Boolean.getBoolean("qa.sunfang") && Bukkit.getIp().equals("127.0.0.1")
            && Bukkit.getOnlinePlayers().isEmpty(),"sandbox");
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        var skills=field(core.getCombat(),"skills");
        check(core.getCombat().dawnwatchEnabled() && (Boolean)call(skills,"sylvarisEnabled",new Class[]{}),"toggle");
        for(var route:List.of(TowerPortal.Route.DRAKGOR,TowerPortal.Route.DRAKGOR_HOME))
            check((Boolean)call(skills,"routeEnabled",new Class[]{TowerPortal.Route.class},route),"closed");
        var adapter=field(skills,"valthera");
        var gate=Class.forName("com.ashenrealms.rpg.listeners.TrainingGate",true,core.getClass().getClassLoader())
                .getDeclaredMethod("safeLanding",Location.class,Material.class,String.class);
        gate.setAccessible(true);
        Set<UUID> ids=new HashSet<>();
        for(var arch:List.of(TowerPortal.HOME,TowerPortal.SUNFANG)){
            check(Files.exists(Path.of(arch.world(),"level.dat")),"copy");
            World w=Bukkit.createWorld(new WorldCreator(arch.world()).type(WorldType.FLAT).generateStructures(false));
            check(core.getCombat().dawnwatchEnabled() && w!=null && ids.add(w.getUID()) && w.getWorldType()==WorldType.FLAT,"world");
            var pos=new Location(w,arch.x()+.5,arch.y(),arch.z()+.5);
            var block=w.getBlockAt(arch.x(),arch.y()-1,arch.z());
            if(arch==TowerPortal.SUNFANG){
                for(int y=65;y<=68;y++)w.getBlockAt(0,y,0).setType(Material.AIR,false);
            }
            check(block.getType().isAir(),"empty");
            check(!(Boolean)gate.invoke(null,pos,Material.GOLD_BLOCK,arch.world()),"missing marker");
            block.setType(Material.GOLD_BLOCK,false);
            check((Boolean)gate.invoke(null,pos,Material.GOLD_BLOCK,arch.world()),"landing");
            pos.getBlock().setType(Material.STONE,false);
            check(!(Boolean)gate.invoke(null,pos,Material.GOLD_BLOCK,arch.world()),"obstructed");
            pos.getBlock().setType(Material.AIR,false);
            getLogger().info("sunfang-landing="+arch+" uuid="+w.getUID());
        }
        var manager=core.getCharacterManager();
        UUID id=UUID.fromString(Files.readString(Path.of("owner.txt")).trim());
        Bukkit.getScheduler().runTaskAsynchronously(this,()->{
            try{
                long epoch=manager.sessions().beginSession(id).sessionEpoch();
                var row=manager.loadPlayer(id,"QA",epoch).join().orElseThrow();
                check(row.generation()==1 && row.getLevel()==23 && row.getCurrentFloor()==1,"row");
                check(TowerPortal.profileSnapshot(row,TowerPortal.SUNFANG.world()).getCurrentFloor()==4
                        && row.getCurrentFloor()==1,"display");
                check(manager.mayEnterDawnwatch(id,1,epoch).join(),"origin");
                for(int n=0;n<2;n++){
                    var proof=(CompletableFuture<?>)call(adapter,"sunfang",new Class[]{UUID.class,long.class},id,1L);
                    check(Boolean.TRUE.equals(proof.join()),"sunfang");
                }
                check(!manager.mayEnterDawnwatch(id,1,epoch+1).join(),"wrong session");
                check(!manager.mayEnterDawnwatch(id,2,epoch).join(),"wrong generation");
                manager.unloadPlayer(id,epoch).join();
                getLogger().info("sunfang-proof="+id+" gen=1 level=23 reads=2");
                getLogger().info("sunfang-finished");
            }catch(Throwable e){fail(e);}
        });
    }
}

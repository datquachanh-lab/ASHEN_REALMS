package qa;
import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.world.TowerPortal;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import java.nio.file.Path;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import static qa.BossHealthProbe.*;

/** Actual server chunk request, synthetic permission ticket. No player or teleport. */
public final class PracticecoldProbe extends JavaPlugin {
    private Object combat,gate,pad,ticket;
    private long start;
    private boolean cold;
    public void onEnable(){Bukkit.getScheduler().runTaskLater(this,this::begin,50);}
    private void failed(Throwable e){
        getLogger().log(java.util.logging.Level.SEVERE,"practicecold-failed",e);
        getLogger().info("practicecold-finished");
    }
    private Object destination(){return call(combat,"trainingPad",new Class[]{});}
    private Location landing(Object expected,Chunk chunk){
        return (Location)call(pad,"landing",new Class[]{pad.getClass(),Chunk.class},expected,chunk);
    }
    private boolean finish(){
        return (boolean)call(gate,"finishLoad",new Class[]{ticket.getClass(),long.class},ticket,System.nanoTime());
    }
    @SuppressWarnings("unchecked")
    private void begin(){
        try{
            check(Boolean.getBoolean("qa.practicecold") && Bukkit.getOnlinePlayers().isEmpty()
                  && Bukkit.getIp().equals("127.0.0.1") && Bukkit.getPort()==25755
                  && Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_practiceload","practicecold","server")),"sandbox");
            var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
            check(core.getCombat().trainingGateEnabled() && core.getCombat().dawnwatchEnabled(),"flags");
            combat=core.getCombat();
            gate=field(field(combat,"skills"),"gate");
            var world=Bukkit.getWorld("floor_01_valthera");
            cold=!world.isChunkLoaded(12,4);
            pad=Objects.requireNonNull(destination());
            check(cold==!world.isChunkLoaded(12,4),"capture loaded terrain");
            var life=new Life(new SessionKey(UUID.randomUUID(),1),1,Bukkit.getWorld("world_nexus").getUID());
            start=System.nanoTime();
            ticket=Objects.requireNonNull(call(gate,"begin",new Class[]{Life.class,long.class,long.class,TowerPortal.Arch.class},
                    life,1L,start,TowerPortal.entrance(1)));
            check((boolean)call(gate,"beginPracticeLoad",new Class[]{ticket.getClass(),long.class,boolean.class},
                    ticket,System.nanoTime(),true),"begin load");
            var task=(CompletableFuture<Chunk>)call(pad,"load",new Class[]{});
            task.whenComplete((chunk,error)->Bukkit.getScheduler().runTask(this,()->{
                try{
                    if(error!=null)throw new IllegalStateException(error);
                    check(chunk!=null && chunk.getWorld()==world && chunk.getX()==12 && chunk.getZ()==4,"target");
                    check(finish() && !finish(),"ticket reuse");
                    var floor=world.getBlockAt(205,65,71);
                    var head=world.getBlockAt(205,67,71);
                    check(floor.getType()==Material.GRASS_BLOCK && head.getType()==Material.AIR,"baseline");
                    check(landing(destination(),chunk)==null,"wrong marker");
                    var old=floor.getBlockData();
                    try{
                        floor.setType(Material.LODESTONE,false);
                        check(landing(null,chunk)==null,"missing config");
                        check(new Location(world,205.5,66,71.5).equals(landing(destination(),chunk)),"landing");
                        head.setType(Material.STONE,false);
                        check(landing(destination(),chunk)==null,"blocked head");
                    }finally{
                        head.setType(Material.AIR,false);
                        floor.setBlockData(old,false);
                    }
                    check(floor.getBlockData().equals(old)&&head.getType()==Material.AIR,"restore");
                    getLogger().info("practicecold-verified warm="+Boolean.getBoolean("qa.warm")+" unloaded="+cold+" ms="+(System.nanoTime()-start)/1000000);
                    getLogger().info("practicecold-finished");
                }catch(Throwable e){failed(e);}
            }));
        }catch(Throwable e){failed(e);}
    }
}

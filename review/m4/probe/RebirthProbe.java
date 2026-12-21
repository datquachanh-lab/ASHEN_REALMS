package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.listeners.PlayerConnectionListener;
import com.ashenrealms.rpg.world.TowerPortal;
import java.nio.file.Path;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import java.util.function.BooleanSupplier;
import org.bukkit.*;
import org.bukkit.event.player.PlayerRespawnEvent;
import org.bukkit.plugin.java.JavaPlugin;
import static qa.BossHealthProbe.*;

public final class RebirthProbe extends JavaPlugin {
    public void onEnable(){Bukkit.getScheduler().runTaskLater(this,this::verify,50);}
    private void fail(Throwable t){
        getLogger().log(java.util.logging.Level.SEVERE,"rebirth-failed",t);
        getLogger().info("rebirth-finished");
    }
    private void verify(){
        try{
            check(Boolean.getBoolean("qa.rebirth")&&Bukkit.getIp().equals("127.0.0.1")&&Bukkit.getOnlinePlayers().isEmpty(),"sandbox");
            check(Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox/m4_rebirth/play/server")),"sandbox root");
            var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
            var listeners=Arrays.stream(PlayerRespawnEvent.getHandlerList().getRegisteredListeners())
                    .filter(l->l.getPlugin()==core&&l.getListener() instanceof PlayerConnectionListener).toList();
            check(listeners.size()==1,"respawn handler");
            var listener=(PlayerConnectionListener)listeners.getFirst().getListener();
            var manager=core.getCharacterManager();
            var resources=core.getResourceManager();
            UUID id=UUID.nameUUIDFromBytes("QA_M4_NO_PROFILE".getBytes(java.nio.charset.StandardCharsets.UTF_8));
            var session=manager.sessions().beginSession(id);
            long epoch=session.sessionEpoch();
            resources.openingSession(id,epoch);
            BooleanSupplier valid=()->manager.sessions().isCurrent(id,epoch)&&manager.isOnlineSession(id);
            var load=manager.loadPlayer(id,"QANew",epoch);
            var task=(CompletableFuture<?>)call(listener,"completeJoinAsync",
                    new Class[]{CompletableFuture.class,UUID.class,long.class,boolean.class,BooleanSupplier.class},load,id,epoch,true,valid);
            task.whenComplete((value,error)->Bukkit.getScheduler().runTask(this,()->{
                try{
                    if(error!=null)throw new IllegalStateException(error);
                    var result=(PlayerConnectionListener.JoinLoadResult)value;
                    check(result.outcome()==PlayerConnectionListener.JoinOutcome.NEW_PLAYER_PRE_RACE&&result.characterData()==null,"pre-race "+result);
                    check(valid.getAsBoolean()&&manager.generation(id)==0&&resources.hasActiveEntry(id)&&!resources.isCustodyPending(id),"unassigned");
                    verifyPad(core);
                    getLogger().info("rebirth-verified warm="+Boolean.getBoolean("qa.warm")+" preRace=true generation=0 origins=9 handlers=1");
                    getLogger().info("rebirth-finished");
                }catch(Throwable t){fail(t);}
            }));
        }catch(Throwable t){fail(t);}
    }
    private void verifyPad(AshenRPG core)throws Exception{
        var a=TowerPortal.HOME;
        var w=Objects.requireNonNull(Bukkit.getWorld(a.world()));
        check(w.getWorldType()==WorldType.FLAT,"flat only");
        w.getChunkAt(a.x()>>4,a.z()>>4);
        var pad=w.getBlockAt(a.x(),a.y()-1,a.z());
        var original=pad.getBlockData();
        check((pad.getType().isAir()||pad.getType()==Material.GOLD_BLOCK)
                &&pad.getRelative(0,1,0).getType()==Material.AIR&&pad.getRelative(0,2,0).getType()==Material.AIR,"clear pad");
        var origins=new ArrayList<>(TowerPortal.FLOORS);
        origins.add(TowerPortal.FINALE);
        origins.add(TowerPortal.HUB);
        try{
            for(boolean usable:new boolean[]{false,true}){
                pad.setType(usable?Material.GOLD_BLOCK:Material.AIR,false);
                for(String name:origins){
                    var world=Objects.requireNonNull(Bukkit.getWorld(name));
                    var target=(Location)call(core.getCombat(),"nexusLanding",new Class[]{World.class},world);
                    check(usable?new Location(w,a.x()+.5,a.y(),a.z()+.5).equals(target):target==null,"landing "+name);
                }
            }
        }finally{pad.setBlockData(original,false);}
        check(pad.getBlockData().equals(original),"restored");
    }
}

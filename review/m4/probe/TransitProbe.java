package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.TowerPortal.*;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import java.util.concurrent.*;
import static qa.BossHealthProbe.*;

/** Never generates chunks or places blocks. Observe the actual availability of the sandbox pads. */
public final class TransitProbe extends JavaPlugin {
    Object skills,gate;
    java.lang.reflect.Method safe;
    final Map<Arch,CompletableFuture<Chunk>> sites=new LinkedHashMap<>();
    final Map<Route,Arch> destinations=new LinkedHashMap<>();
    void fail(Throwable t){
        getLogger().log(java.util.logging.Level.SEVERE,"transit-failed",t);
        getLogger().info("transit-finished");
    }
    @Override public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.transit")&&Bukkit.getIp().equals("127.0.0.1")&&Bukkit.getOnlinePlayers().isEmpty(),"isolation");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                skills=field(core.getCombat(),"skills");
                gate=field(skills,"gate");
                safe=gate.getClass().getDeclaredMethod("safeLanding",Location.class,Material.class,String.class);
                safe.setAccessible(true);
                for(var route:Route.values()){
                    check((Boolean)call(skills,"routeEnabled",new Class[]{Route.class},route),"inactive "+route);
                    var origin=route.origin;
                    var dest=(Arch)call(skills,"destination",new Class[]{Route.class},route);
                    destinations.put(route,dest);
                    check(TowerPortal.route(origin.world(),origin.x(),origin.y(),origin.z())==route,"origin");
                    check(TowerPortal.route(dest.world(),dest.x(),dest.y(),dest.z())==null,"immediate bounce");
                    var life=new Life(new SessionKey(UUID.randomUUID(),1),1,Bukkit.getWorld(origin.world()).getUID());
                    var denied=begin(life,origin);
                    check(!load(denied,false),"denied");
                    var expired=begin(life,origin);
                    check(load(expired,true),"load");
                    call(gate,"moved",new Class[]{Life.class,String.class,int.class,int.class,int.class},
                            life,origin.world(),origin.x()+2,origin.y(),origin.z());
                    var fresh=begin(life,origin);
                    check(load(fresh,true)&&!finish(expired)&&finish(fresh)&&!finish(fresh),"replacement");
                    for(var at:List.of(origin,dest))sites.computeIfAbsent(at,a->
                        Objects.requireNonNull(Bukkit.getWorld(a.world())).getChunkAtAsync(a.x()>>4,a.z()>>4,false));
                }
                CompletableFuture.allOf(sites.values().toArray(CompletableFuture[]::new)).whenComplete((v,err)->
                    Bukkit.getScheduler().runTask(this,()->{
                        try{
                            if(err!=null)throw new IllegalStateException(err);
                            verify();
                        }catch(Throwable t){fail(t);}
                    }));
            }catch(Throwable t){fail(t);}
        },60);
    }
    Object begin(Life life,Arch origin){
        return Objects.requireNonNull(call(gate,"begin",new Class[]{Life.class,long.class,long.class,Arch.class},life,1L,10L,origin));
    }
    boolean load(Object ticket,boolean allowed){
        return (Boolean)call(gate,"beginLoad",new Class[]{ticket.getClass(),long.class,boolean.class},ticket,11L,allowed);
    }
    boolean finish(Object ticket){
        return (Boolean)call(gate,"finishLoad",new Class[]{ticket.getClass(),long.class},ticket,12L);
    }
    void verify()throws Exception{
        int ready=0;
        var result=new HashMap<Arch,String>();
        for(var entry:sites.entrySet()){
            Arch a=entry.getKey();
            World w=Bukkit.getWorld(a.world());
            Chunk chunk=entry.getValue().join();
            String status="MISSING";
            if(chunk!=null){
                check(chunk.getWorld()==w && chunk.getX()==(a.x()>>4)&&chunk.getZ()==(a.z()>>4),"wrong chunk");
                var loc=new Location(w,a.x()+.5,a.y(),a.z()+.5);
                boolean ok=(Boolean)safe.invoke(null,loc,Material.GOLD_BLOCK,a.world());
                check(!(Boolean)safe.invoke(null,loc,Material.GOLD_BLOCK,"wrong_world"),"foreign destination");
                if(w.isChunkLoaded(a.x()>>4,a.z()>>4)){
                    var ground=w.getBlockAt(a.x(),a.y()-1,a.z()).getType();
                    var feet=loc.getBlock().getType();
                    var head=loc.clone().add(0,1,0).getBlock().getType();
                    check(!ok||ground==Material.GOLD_BLOCK&&feet==Material.AIR&&head==Material.AIR,"unsafe");
                    status=ok?"READY":ground+"_"+feet+"_"+head;
                }else status="UNLOADED";
            }
            result.put(a,status);
        }
        for(var route:Route.values()){
            var d=destinations.get(route);
            var from=result.get(route.origin);
            var to=result.get(d);
            if(from.equals("READY")&&to.equals("READY"))ready++;
            var a=route.origin;
            getLogger().info("transit-route="+route+" from="+from+" to="+to+" origin="+a.world()+","+a.x()+","+a.y()+","+a.z()
                    +" dest="+d.world()+","+d.x()+","+d.y()+","+d.z());
        }
        check(destinations.size()==16&&sites.size()==25,"unique sites");
        getLogger().info("transit-verified routes=16 sites=25 ready="+ready+" warm="+Boolean.getBoolean("qa.warm"));
        getLogger().info("transit-finished");
    }
}

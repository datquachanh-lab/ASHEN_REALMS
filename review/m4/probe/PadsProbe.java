package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.TowerPortal.*;
import org.bukkit.*;
import org.bukkit.block.Block;
import org.bukkit.block.data.BlockData;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
import static qa.BossHealthProbe.*;

/** Disposable flat worlds only. No players or commands. Restore all blocks within one tick. */
public final class PadsProbe extends JavaPlugin {
    Object skills,adapter;
    java.lang.reflect.Method safe;
    final Map<Arch,Integer> sites=new LinkedHashMap<>();
    final Map<Block,BlockData> saved=new LinkedHashMap<>();
    final Map<Route,Arch> targets=new LinkedHashMap<>();
    final List<CompletableFuture<Boolean>> decisions=new ArrayList<>();
    void fail(Throwable t){
        getLogger().log(java.util.logging.Level.SEVERE,"pads-failed",t);
        getLogger().info("pads-finished");
    }
    @Override public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.pads")&&Bukkit.getIp().equals("127.0.0.1")&&Bukkit.getOnlinePlayers().isEmpty(),"sandbox");
                check(Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox/m4_transit/pads/server")),"sandbox root");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                skills=field(core.getCombat(),"skills");
                adapter=field(skills,"valthera");
                safe=field(skills,"gate").getClass().getDeclaredMethod("safeLanding",Location.class,Material.class,String.class);
                safe.setAccessible(true);
                var ids=Files.readAllLines(Path.of("owners.txt")).stream().map(UUID::fromString).toList();
                check(ids.size()==5,"profiles");
                for(var route:Route.values()){
                    check((Boolean)call(skills,"routeEnabled",new Class[]{Route.class},route),"inactive");
                    var dest=(Arch)call(skills,"destination",new Class[]{Route.class},route);
                    targets.put(route,dest);
                    sites.put(route.origin,1);sites.put(dest,0);
                    int n=route.destinationFloor();
                    if(n==0||n==1)continue;
                    for(UUID id:ids){
                        String method=switch(n){case 2->"passage";case 3->"ironhearth";case 4->"sunfang";case -1->"finale";default->"upperPassage";};
                        Object proof=n>=5?call(adapter,method,new Class[]{UUID.class,long.class,int.class},id,1L,n)
                            :call(adapter,method,new Class[]{UUID.class,long.class},id,1L);
                        decisions.add(((CompletableFuture<Boolean>)proof).thenApply(ok->{
                            check(Objects.equals(ok,id.equals(ids.getLast())),"access "+method);
                            return ok;
                        }));
                    }
                }
                CompletableFuture.allOf(decisions.toArray(CompletableFuture[]::new)).whenComplete((v,error)->
                    Bukkit.getScheduler().runTask(this,()->{
                        try{if(error!=null)throw new IllegalStateException(error);stage();}
                        catch(Throwable e){fail(e);}
                    }));
            }catch(Throwable t){fail(t);}
        },60);
    }
    boolean open(Location loc)throws Exception{
        return (Boolean)safe.invoke(null,loc,Material.GOLD_BLOCK,loc.getWorld().getName());
    }
    void stage()throws Exception{
        check(decisions.size()==35&&decisions.stream().filter(f->f.join()).count()==7,"decisions");
        check(sites.size()==25&&Bukkit.getOnlinePlayers().isEmpty(),"sites");
        List<Location> columns=new ArrayList<>();
        for(var e:sites.entrySet()){
            var a=e.getKey();
            World world=Objects.requireNonNull(Bukkit.getWorld(a.world()));
            check(world.getWorldType()==WorldType.FLAT,"flat worlds only");
            for(int x=-e.getValue();x<=e.getValue();x++)for(int z=-e.getValue();z<=e.getValue();z++){
                var at=new Location(world,a.x()+x+.5,a.y(),a.z()+z+.5);
                // Finish partial flat chunks on this disposable copy only.
                world.getChunkAt(at.getBlockX()>>4,at.getBlockZ()>>4);
                var route=TowerPortal.route(a.world(),at.getBlockX(),a.y(),at.getBlockZ());
                check(e.getValue()==1?route!=null&&route.origin.equals(a):route==null,"pad mismatch");
                for(int y=-1;y<=1;y++){
                    var block=at.getBlock().getRelative(0,y,0);
                    check(Set.of(Material.AIR,Material.DIRT,Material.GRASS_BLOCK,Material.COBBLESTONE,
                        Material.GOLD_BLOCK,Material.STONE,Material.BEDROCK).contains(block.getType()),"unexpected "+block);
                    check(saved.put(block,block.getBlockData())==null,"overlap");
                }
                columns.add(at);
            }
        }
        check(columns.size()==153&&saved.size()==459,"columns");
        try{
            for(var at:columns){
                var feet=at.getBlock();var base=feet.getRelative(0,-1,0);var head=feet.getRelative(0,1,0);
                feet.setType(Material.AIR,false);head.setType(Material.AIR,false);
                base.setType(Material.STONE,false);check(!open(at),"bad marker");
                base.setType(Material.GOLD_BLOCK,false);check(open(at),"gold rejected");
                feet.setType(Material.STONE,false);check(!open(at),"feet obstruction");
                feet.setType(Material.AIR,false);head.setType(Material.STONE,false);check(!open(at),"head obstruction");
                head.setType(Material.AIR,false);check(open(at),"cleared");
            }
            for(var route:Route.values()){
                for(var a:List.of(route.origin,targets.get(route)))
                    check(open(new Location(Bukkit.getWorld(a.world()),a.x()+.5,a.y(),a.z()+.5)),"pair "+route);
            }
        }finally{
            saved.forEach((b,data)->b.setBlockData(data,false));
            saved.forEach((b,data)->check(b.getBlockData().equals(data),"restore "+b));
        }
        getLogger().info("pads-verified routes=16 columns=153 negative=459 restored=459 allowed=7 denied=28 warm="+Boolean.getBoolean("qa.warm"));
        getLogger().info("pads-finished");
    }
}

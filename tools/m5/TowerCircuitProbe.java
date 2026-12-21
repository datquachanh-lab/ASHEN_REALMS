package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.TowerPortal.Arch;
import com.ashenrealms.rpg.world.TowerPortal.Route;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import static qa.BossHealthProbe.*;

/** Loaded block and chunk checks only. No player, teleport, generation or admission bypass. */
public final class TowerCircuitProbe extends JavaPlugin {
    private record Cell(int x,int z){}
    private static final List<Cell> DIR=List.of(new Cell(0,1),new Cell(1,0),new Cell(-1,0),new Cell(0,-1));
    private final List<Route> legs=new ArrayList<>();
    private Arch at=new Arch(TowerPortal.HUB,0,100,0);
    private int index;
    private Object skills;
    private java.lang.reflect.Method safe;
    public void onEnable(){Bukkit.getScheduler().runTaskLater(this,this::start,140);}
    void start(){
        try{
            check(Boolean.getBoolean("qa.fit") && Bukkit.getIp().equals("127.0.0.1") && Bukkit.getPort()==25755
                && Bukkit.getOnlinePlayers().isEmpty() && java.nio.file.Path.of("").toRealPath().endsWith(java.nio.file.Path.of(".runtime_sandbox","m4_summit05","server")),"sandbox");
            var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
            skills=field(core.getCombat(),"skills");
            safe=field(skills,"gate").getClass().getDeclaredMethod("safeLanding",Location.class,Material.class,String.class);
            safe.setAccessible(true);
            var worlds=new ArrayList<>(TowerPortal.FLOORS);
            worlds.add(TowerPortal.FINALE);
            for(var world:worlds){
                legs.add(TowerPortal.entryFor(world));
                legs.add(TowerPortal.returnFor(world));
            }
            check(legs.size()==16 && new HashSet<>(legs).size()==16,"route coverage");
            next();
        }catch(Throwable e){fail(e);}
    }
    void fail(Throwable e){getLogger().log(java.util.logging.Level.SEVERE,"survey-error circuit "+index,e);}
    private boolean stand(World w,int x,int y,int z){
        if(!w.isChunkLoaded(x>>4,z>>4))check(w.loadChunk(x>>4,z>>4,false),"missing "+w.getName()+" "+x+" "+z);
        var base=w.getBlockAt(x,y-1,z);
        return !base.isPassable() && base.getBoundingBox().getMaxY()==y && !base.isLiquid()
            && w.getBlockAt(x,y,z).isEmpty() && w.getBlockAt(x,y+1,z).isEmpty()
            && w.getWorldBorder().isInside(new Location(w,x+.5,y,z+.5));
    }
    private List<Cell> approach(World w,Arch gate){
        int y=at.y();
        var start=new Cell(at.x(),at.z());
        var goal=new Cell(gate.x(),gate.z()+(gate.z()<0?3:-3));
        check(stand(w,start.x,y,start.z) && TowerPortal.route(w.getName(),start.x,y,start.z)==null,"start");
        var parent=new HashMap<Cell,Cell>();
        var todo=new ArrayDeque<Cell>();
        parent.put(start,start);todo.add(start);
        while(!todo.isEmpty()&&!parent.containsKey(goal)){
            var c=todo.removeFirst();
            for(var step:DIR){
                int x=c.x+step.x,z=c.z+step.z;
                if(x<Math.min(start.x,goal.x)-16 || x>Math.max(start.x,goal.x)+16 ||
                   z<Math.min(start.z,goal.z)-16 || z>Math.max(start.z,goal.z)+16)continue;
                var p=new Cell(x,z);
                if(parent.containsKey(p) || TowerPortal.route(w.getName(),x,y,z)!=null || !stand(w,x,y,z))continue;
                parent.put(p,c);todo.add(p);
            }
        }
        check(parent.containsKey(goal),"no walk "+at+" to "+goal);
        var path=new ArrayList<Cell>();
        for(Cell p=goal;!p.equals(start);p=parent.get(p))path.add(p);
        path.add(start);Collections.reverse(path);
        int dz=Integer.signum(gate.z()-goal.z);
        for(int j=1;j<=2;j++){
            int z=goal.z+j*dz;
            check(stand(w,goal.x,y,z),"threshold "+goal.x+" "+z);
            check(TowerPortal.route(w.getName(),goal.x,y,z)==(j==1?null:legs.get(index)),"threshold trigger");
            path.add(new Cell(goal.x,z));
        }
        return path;
    }
    void next(){
        try{
            check(Bukkit.getOnlinePlayers().isEmpty(),"unexpected login");
            if(index==legs.size()){
                check(at.equals(TowerPortal.HOME),"not home");
                getLogger().info("survey-ended summit 16 circuit");
                return;
            }
            var r=legs.get(index);
            var origin=r.origin;
            check(origin.world().equals(at.world()) && origin.y()==at.y(),"continuity");
            var w=Objects.requireNonNull(Bukkit.getWorld(at.world()));
            check((boolean)call(skills,"routeAvailable",new Class[]{Route.class},r),"unavailable "+r);
            var dest=(Arch)call(skills,"destination",new Class[]{Route.class},r);
            check(TowerPortal.protectedCrossing(at.world(),dest.world()),"unprotected");
            for(int x=origin.x()-1;x<=origin.x()+1;x++)for(int z=origin.z()-1;z<=origin.z()+1;z++){
                check(stand(w,x,at.y(),z) && w.getBlockAt(x,at.y()-1,z).getType()==Material.GOLD_BLOCK
                    && TowerPortal.route(w.getName(),x,at.y(),z)==r,"pad "+r+" "+x+" "+z);
            }
            var path=approach(w,origin);
            var target=Objects.requireNonNull(Bukkit.getWorld(dest.world()));
            check(!w.getUID().equals(target.getUID()),"same world");
            target.getChunkAtAsync(dest.x()>>4,dest.z()>>4,false).whenComplete((chunk,error)->
                Bukkit.getScheduler().runTask(this,()->{
                    try{
                        if(error!=null)throw new IllegalStateException(error);
                        check(chunk!=null && chunk.getWorld()==target && chunk.getX()==dest.x()>>4 && chunk.getZ()==dest.z()>>4,"chunk");
                        var landing=new Location(target,dest.x()+.5,dest.y(),dest.z()+.5);
                        check((boolean)safe.invoke(null,landing,Material.GOLD_BLOCK,dest.world()),"landing "+dest);
                        check(!(boolean)safe.invoke(null,landing,Material.GOLD_BLOCK,origin.world()),"foreign");
                        check(!(boolean)safe.invoke(null,landing.clone().add(.25,0,0),Material.GOLD_BLOCK,dest.world()),"offset");
                        check(TowerPortal.route(dest.world(),dest.x(),dest.y(),dest.z())==null,"bounce");
                        int exits=0;
                        for(var step:DIR)if(stand(target,dest.x()+step.x,dest.y(),dest.z()+step.z) &&
                            TowerPortal.route(dest.world(),dest.x()+step.x,dest.y(),dest.z()+step.z)==null)exits++;
                        check(exits>0,"trapped");
                        StringBuilder line=new StringBuilder("circuit-ok ").append(index).append(' ').append(r).append(' ')
                            .append(w.getName()).append(' ').append(at.y()).append(' ').append(dest.world()).append(' ')
                            .append(dest.x()).append(' ').append(dest.y()).append(' ').append(dest.z()).append(' ').append(exits);
                        for(var p:path)line.append(' ').append(p.x).append(',').append(p.z);
                        getLogger().info(line.toString());
                        at=dest;index++;
                        Bukkit.getScheduler().runTaskLater(this,this::next,2);
                    }catch(Throwable e){fail(e);}
                }));
        }catch(Throwable e){fail(e);}
    }
}

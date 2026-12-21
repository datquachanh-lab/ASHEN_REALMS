package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.Valthera.Point;
import com.ashenrealms.rpg.world.valthera.ValtheraLairs.Viewer;
import org.bukkit.*;
import org.bukkit.attribute.Attribute;
import org.bukkit.entity.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import static qa.BossHealthProbe.*;

/** No players or damage. Probe the Core spawn pipeline and the actual Husk navigator on saved chunks. */
public final class MobWakeupProbe extends JavaPlugin {
    private Object adapter;
    private Valthera rules;
    private Map<?,?> hosts,bindings;
    private World world;
    private Location center;
    private HuntingAtlas.Floor atlas;
    private UpperHunts upper;
    private int index;
    private boolean stopped;
    public void onEnable(){
        getServer().getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.fit") && Bukkit.getIp().equals("127.0.0.1") && Bukkit.getPort()==25755
                    && Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_townwalk17","economy","server")),"sandbox");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                adapter=field(field(core.getCombat(),"skills"),"valthera");
                hosts=(Map<?,?>)field(adapter,"hosts");
                rules=(Valthera)field(adapter,"rules");
                bindings=(Map<?,?>)field(Bukkit.getServicesManager().load(ValtheraHost.Visuals.class),"tracked");
                var names=new ArrayList<>(TowerPortal.FLOORS);
                names.add(TowerPortal.HUB);
                names.add(TowerPortal.FINALE);
                for(String name:names){
                    var map=Objects.requireNonNull(Bukkit.getWorld(name));
                    getLogger().info("before-settings "+name+" "+map.getDifficulty()+" "+map.getGameRuleValue(GameRule.DO_MOB_SPAWNING));
                    check(map.getDifficulty()==Difficulty.NORMAL && !map.getGameRuleValue(GameRule.DO_MOB_SPAWNING),"environment "+name);
                }
                load();
            }catch(Throwable t){finish(t);}
        },150L);
    }
    private void load()throws Exception{
        check(Bukkit.getOnlinePlayers().isEmpty() && hosts.isEmpty(),"not empty");
        var w=world=Objects.requireNonNull(Bukkit.getWorld(TowerPortal.FLOORS.get(index/6)));
        upper=index<6?null:(UpperHunts)call(adapter,"upper",new Class[]{World.class},w);
        atlas=upper==null?rules.atlas():upper.atlas();
        check(atlas.terrainV4() && w.getDifficulty()==Difficulty.NORMAL,"environment");
        var p=atlas.waypoint(index%6).orElseThrow();
        center=new Location(w,p.x()+.5,atlas.city().y(),p.z()+.5);
        var chunks=new ArrayList<CompletableFuture<Chunk>>();
        for(int i=(p.x()-50)>>4;i<=((p.x()+50)>>4);i++)
            for(int j=(p.z()-50)>>4;j<=((p.z()+50)>>4);j++)chunks.add(w.getChunkAtAsync(i,j,false));
        getServer().getScheduler().runTaskTimer(this,task->{
            if(stopped){task.cancel();return;}
            if(chunks.stream().anyMatch(f->!f.isDone()))return;
            task.cancel();
            try{
                for(var f:chunks){
                    Chunk c=Objects.requireNonNull(f.join(),"unsaved terrain");
                    w.addPluginChunkTicket(c.getX(),c.getZ(),this);
                }
                measure();
            }catch(Throwable t){finish(t);}
        },1,1);
    }
    private void spawn(String key,int x,int z)throws Exception{
        var pos=new Location(world,x+.5,66,z+.5);
        call(adapter,"spawnHost",new Class[]{Location.class,Valthera.Mob.class,int.class},pos,
             Objects.requireNonNull(rules.registry().get(key)),rules.sector(new Point(x+.5,z+.5)));
    }
    private void measure()throws Exception{
        check(Bukkit.getOnlinePlayers().isEmpty() && hosts.isEmpty(),"unexpected activity");
        spawn("valthera_ash_boar",14,-83);
        spawn("valthera_hollow_archer",-13,-70);
        check(hosts.size()==2,"expected both hosts");
        var start=new HashMap<UUID,Location>();
        for(Object key:hosts.keySet()){
            var id=(UUID)key;
            var h=(Husk)world.getEntity(id);
            var at=h.getLocation();
            start.put(id,at);
            var goal=at.clone().add(center.toVector().subtract(at.toVector()).normalize().multiply(12));
            var direct=h.getPathfinder().findPath(goal);
            getLogger().info("newborn "+id+" "+h.isOnGround()+" "+(direct!=null && direct.canReachFinalPoint()));
        }
        int began=Bukkit.getCurrentTick();
        getServer().getScheduler().runTaskTimer(this,task->{
            try{
                int elapsed=Bukkit.getCurrentTick()-began;
                boolean ready=true;
                for(var id:start.keySet()){
                    var h=(Husk)world.getEntity(id);
                    var at=start.get(id);
                    var goal=at.clone().add(center.toVector().subtract(at.toVector()).normalize().multiply(12));
                    var path=h.getPathfinder().findPath(goal);
                    getLogger().info("wake-tick "+elapsed+" "+id+" "+h.getTicksLived()+" "+h.isOnGround()+" "+
                        at.getChunk().getLoadLevel()+" "+(path!=null && path.canReachFinalPoint()));
                    ready &= h.getTicksLived()>0 && h.isOnGround();
                }
                if(elapsed<5 || (!ready && elapsed<40))return;
                task.cancel();
                getLogger().info("settled "+index+" "+(Bukkit.getCurrentTick()-began));
                settled(start);
            }catch(Throwable t){task.cancel();finish(t);}
        },1L,1L);
    }
    private void settled(Map<UUID,Location> start)throws Exception{
        check(Bukkit.getOnlinePlayers().isEmpty() && hosts.keySet().equals(start.keySet()),"changed hosts");
        for(var entry:List.copyOf(hosts.entrySet())){
            UUID id=(UUID)entry.getKey();
            var h=(Husk)world.getEntity(id);
            check(h!=null && h.isValid() && !h.isDead(),"missing host");
            var spec=(Valthera.Mob)field(field(entry.getValue(),"agent"),"spec");
            int level=(int)field(entry.getValue(),"level");
            var binding=Objects.requireNonNull(bindings.get(id),"missing binding "+spec.id());
            check(spec.id().equals(field(binding,"model")) && field(binding,"tracker")!=null
                    && ValtheraHost.owns(h,spec.id()),"wrong model "+spec.id());
            var zone=atlas.zones().get(index%6);
            var at=start.get(id);
            check(at.distanceSquared(h.getLocation())<.01,"position before route "+id);
            var distance=new Point(center.getX(),center.getZ()).distance(new Point(at.getX(),at.getZ()));
            check(distance>=18 && distance<=44 && atlas.zone(at.getX(),at.getZ())==zone,"zone "+index+" "+at);
            check((zone.elite().equals(spec.id()) || zone.normal().contains(spec.id())) && level>=atlas.low(index%6)
                    && level<=atlas.high(index%6) && level>=spec.minLevel() && level<=spec.maxLevel(),"roster "+spec.id());
            check(h.getAttribute(Attribute.ATTACK_DAMAGE).getBaseValue()==spec.damage()
                    && h.getAttribute(Attribute.MOVEMENT_SPEED).getBaseValue()==spec.speed(),"stats "+spec.id());
            var shape=upper==null?rules.clearance(spec.id()):upper.book().require(world.getName(),spec.id()).clearance();
            check(ValtheraHost.fits(at,shape),"spawn bounds");
            var toward=center.toVector().subtract(at.toVector()).normalize().multiply(12);
            var goal=at.clone().add(toward);
            var local=h.getPathfinder().findPath(goal);
            var full=h.getPathfinder().findPath(center);
            int steps=0,blocked=0;
            if(local!=null)for(var point:local.getPoints()){
                steps++;
                if(!ValtheraHost.fits(point,shape))blocked++;
            }
            getLogger().info("navigation "+index+" "+id+" "+spec.id()+" "+level+" "+spec.tier()+" "+
                at.getBlockX()+" "+at.getBlockY()+" "+at.getBlockZ()+" "+distance+" "+steps+" "+blocked+" "+
                (local!=null && local.canReachFinalPoint())+" "+(full!=null && full.canReachFinalPoint())+" "+
                h.getAttribute(Attribute.FOLLOW_RANGE).getValue()+" "+h.isOnGround()+" "+h.getTicksLived()+" "+
                (local!=null && local.canReachFinalPoint() && h.getPathfinder().moveTo(local,1)));
        }
        getServer().getScheduler().runTaskLater(this,()->{
            try{moved(start);}catch(Throwable t){finish(t);}
        },5L);
    }
    private void moved(Map<UUID,Location> start)throws Exception{
        check(Bukkit.getOnlinePlayers().isEmpty() && hosts.keySet().equals(start.keySet()),"changed hosts");
        for(var id:start.keySet()){
            var h=(Husk)world.getEntity(id);
            var at=start.get(id);
            getLogger().info("motion "+id+" "+at.distance(h.getLocation())+" "+
                (at.distance(center)-h.getLocation().distance(center))+" "+h.getTicksLived());
        }
        release(start);
    }
    private void release(Map<UUID,Location> start)throws Exception{
        for(var id:start.keySet()){
            var h=(Husk)world.getEntity(id);
            call(adapter,"retire",new Class[]{Mob.class},h);
            check(!h.isValid(),"retire");
        }
        check(hosts.isEmpty(),"host leak");
        world.removePluginChunkTickets(this);
        index++;
        finish(null);
    }
    private void finish(Throwable failure){
        if(stopped)return;
        stopped=true;
        if(world!=null)world.removePluginChunkTickets(this);
        if(failure==null)getLogger().info("survey-ended wake "+index);
        else getLogger().log(java.util.logging.Level.SEVERE,"survey-error wake "+index,failure);
    }
}

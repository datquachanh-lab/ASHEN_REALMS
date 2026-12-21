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
public final class SummitHuntProbe extends JavaPlugin {
    private Object adapter;
    private Valthera rules;
    private Map<?,?> hosts,bindings;
    private World world;
    private Location center;
    private HuntingAtlas.Floor atlas;
    private UpperHunts upper;
    private int index;
    private boolean stopped;
    private boolean rangeControl;
    private boolean turns;

    public void onEnable(){
        getServer().getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.fit") && Bukkit.getIp().equals("127.0.0.1") && Bukkit.getPort()==25755
                    && Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_summit05","server")),"sandbox");
                try(var marker=getResource("range-control.txt")){rangeControl=marker!=null;}
                try(var marker=getResource("turns.txt")){turns=marker!=null;}
                if(turns)index=2;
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
        },160L);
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
    private void measure()throws Exception{
        var origin=new Point(center.getX(),center.getZ());
        var viewers=List.of(new Viewer(origin,center.getY(),true));
        check(Bukkit.getOnlinePlayers().isEmpty() && hosts.isEmpty(),"unexpected activity");
        int attempts=0;
        while(attempts<100 && hosts.size()<6){
            attempts++;
            call(adapter,"spawnHunts",new Class[]{World.class,List.class},world,viewers);
        }
        getLogger().info("field "+index+" "+attempts+" "+hosts.size());
        check(hosts.size()==6,"density");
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
                if(Bukkit.getCurrentTick()-began<40 && start.keySet().stream().anyMatch(id->{
                    var h=world.getEntity(id);
                    return h!=null && (h.getTicksLived()==0 || !h.isOnGround());
                }))return;
                task.cancel();
                getLogger().info("settled "+index+" "+(Bukkit.getCurrentTick()-began));
                settled(start);
            }catch(Throwable t){task.cancel();finish(t);}
        },5L,1L);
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
            if(rangeControl){
                var follow=h.getAttribute(Attribute.FOLLOW_RANGE);
                var original=follow.getBaseValue();
                check(original==35 && follow.getValue()==35,"unexpected follow range");
                int tick=Bukkit.getCurrentTick();
                boolean extended;
                try{
                    follow.setBaseValue(56);
                    check(follow.getValue()==56,"range control");
                    var longer=h.getPathfinder().findPath(center);
                    extended=longer!=null && longer.canReachFinalPoint();
                }finally{follow.setBaseValue(original);}
                var restored=h.getPathfinder().findPath(center);
                check(follow.getValue()==35 && tick==Bukkit.getCurrentTick(),"restore");
                getLogger().info("range "+id+" "+center.getBlockX()+" "+center.getBlockZ()+" "+
                    extended+" "+(restored!=null && restored.canReachFinalPoint())+" "+
                    (restored==null?0:restored.getPoints().size())+" "+follow.getValue()+" "+
                    (restored!=null && h.getPathfinder().moveTo(restored,1)));
            }
            int steps=0,blocked=0;
            if(local!=null)for(var point:local.getPoints()){
                steps++;
                if(!ValtheraHost.fits(point,shape))blocked++;
            }
            getLogger().info("navigation "+index+" "+id+" "+spec.id()+" "+level+" "+spec.tier()+" "+
                at.getBlockX()+" "+at.getBlockY()+" "+at.getBlockZ()+" "+distance+" "+steps+" "+blocked+" "+
                (local!=null && local.canReachFinalPoint())+" "+(full!=null && full.canReachFinalPoint())+" "+
                h.getAttribute(Attribute.FOLLOW_RANGE).getValue()+" "+h.isOnGround()+" "+h.getTicksLived()+" "+
                (!turns && !rangeControl && local!=null && local.canReachFinalPoint() && h.getPathfinder().moveTo(local,1)));
        }
        if(turns){trackTurns(start);return;}
        getServer().getScheduler().runTaskLater(this,()->{
            try{moved(start);}catch(Throwable t){finish(t);}
        },5L);
    }
    // Inject positions only at the movement decision. No player, target lock or damage.
    private void trackTurns(Map<UUID,Location> start){
        int began=Bukkit.getCurrentTick();
        getServer().getScheduler().runTaskTimer(this,task->{
            try{
                int elapsed=Bukkit.getCurrentTick()-began;
                check(Bukkit.getOnlinePlayers().isEmpty() && hosts.keySet().equals(start.keySet()),"changed hosts");
                for(var id:start.keySet()){
                    var h=(Husk)world.getEntity(id);
                    check(h!=null && h.isValid() && !h.isDead(),"lost "+id);
                    var agent=field(hosts.get(id),"agent");
                    long tick=((Number)field(agent,"now")).longValue();
                    boolean steer=elapsed<=80 && tick%5==(int)field(agent,"offset");
                    if(!steer && elapsed%5!=0)continue;
                    var home=start.get(id);
                    var axis=center.toVector().subtract(home.toVector()).setY(0).normalize();
                    var side=new org.bukkit.util.Vector(-axis.getZ(),0,axis.getX());
                    var delta=h.getLocation().subtract(home).toVector();
                    var goal=home.clone().add(axis.clone().multiply(10+Math.min(40,elapsed)*.10))
                        .add(side.clone().multiply(Math.max(0,elapsed-40)*.22));
                    if(steer){
                        var at=h.getLocation();
                        call(agent,"navigate",new Class[]{Location.class,Location.class,double.class,long.class},
                            at,goal,at.distance(goal),tick);
                    }
                    getLogger().info("turn "+id+" "+elapsed+" "+tick+" "+steer+" "+
                        delta.dot(axis)+" "+delta.dot(side)+" "+delta.length()+" "+h.getTicksLived());
                }
                if(elapsed>=240){task.cancel();release(start);}
            }catch(Throwable t){task.cancel();finish(t);}
        },1,1);
    }
    private void moved(Map<UUID,Location> start)throws Exception{
        check(Bukkit.getOnlinePlayers().isEmpty() && hosts.keySet().equals(start.keySet()),"changed hosts");
        for(var id:start.keySet()){
            var h=(Husk)world.getEntity(id);
            var at=start.get(id);
            getLogger().info("motion "+id+" "+at.distance(h.getLocation())+" "+
                (at.distance(center)-h.getLocation().distance(center))+" "+h.getTicksLived());
        }
        if(rangeControl || index<30){release(start);return;}
        var peaks=new HashMap<UUID,Double>();
        int began=Bukkit.getCurrentTick();
        getServer().getScheduler().runTaskTimer(this,task->{
            try{
                check(Bukkit.getOnlinePlayers().isEmpty() && hosts.keySet().equals(start.keySet()),"lost host");
                int elapsed=Bukkit.getCurrentTick()-began;
                for(var id:start.keySet()){
                    var h=(Husk)world.getEntity(id);
                    var dist=start.get(id).distance(h.getLocation());
                    peaks.merge(id,dist,Math::max);
                    if(elapsed>=160)getLogger().info("home "+id+" "+peaks.get(id)+" "+dist+" "+h.getTicksLived());
                }
                if(elapsed>=160){task.cancel();release(start);}
            }catch(Throwable t){task.cancel();finish(t);}
        },1L,1L);
    }
    private void release(Map<UUID,Location> start)throws Exception{
        for(var id:start.keySet()){
            var h=(Husk)world.getEntity(id);
            call(adapter,"retire",new Class[]{Mob.class},h);
            check(!h.isValid(),"retire");
        }
        check(hosts.isEmpty(),"host leak");
        world.removePluginChunkTickets(this);
        index+=turns?6:1;
        if(index>=42)finish(null);
        else load();
    }
    private void finish(Throwable failure){
        if(stopped)return;
        stopped=true;
        if(world!=null)world.removePluginChunkTickets(this);
        if(failure==null)getLogger().info("survey-ended summit "+(turns?"7 turns":index));
        else getLogger().log(java.util.logging.Level.SEVERE,"survey-error summit "+index,failure);
    }
}

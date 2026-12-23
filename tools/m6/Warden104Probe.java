package qa;

import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.world.valthera.*;
import org.bukkit.*;
import org.bukkit.entity.Husk;
import org.bukkit.event.player.PlayerInteractEvent;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.util.Vector;

import java.nio.file.*;
import java.util.*;

public final class Warden104Probe extends JavaPlugin {
    static Object read(Object o,String key) throws Exception {
        var f=o.getClass().getDeclaredField(key);
        f.setAccessible(true);
        return f.get(o);
    }
    static void assign(Object o,String key,Object value) throws Exception {
        var f=o.getClass().getDeclaredField(key);
        f.setAccessible(true);
        f.set(o,value);
    }
    int waits;
    Class<?> fight;
    public void onEnable(){
        try{
            fight=Class.forName("com.ashenrealms.rpg.listeners.WardenFight",true,Valthera.class.getClassLoader());
            getLogger().info("W104 awaiting observer");
            Bukkit.getScheduler().runTaskLater(this,this::measure,20);
        }catch(Exception ex){throw new IllegalStateException(ex);}
    }
    int floor=2;
    final List<String> cases=new ArrayList<>();
    void measure(){
        String name=com.ashenrealms.rpg.world.TowerPortal.FLOORS.get(floor-1);
        World world=Bukkit.getWorld(name);
        if(world==null || !Files.exists(Path.of("../attached"))){
            if(++waits>80){getLogger().severe("observation unavailable");return;}
            Bukkit.getScheduler().runTaskLater(this,this::measure,10);
            return;
        }
        try{
            for(var l:PlayerInteractEvent.getHandlerList().getRegisteredListeners()){
                var a=l.getListener();
                if(a.getClass().getSimpleName().equals("GuardianArena") && read(a,"forest") instanceof UpperHunts region
                        && name.equals(region.worldName())){
                    inspect(world,a,region);
                    if(++floor<=7)Bukkit.getScheduler().runTaskLater(this,this::measure,5);
                    else {
                        Files.write(Path.of("../cases.csv"),cases,StandardOpenOption.CREATE_NEW);
                        Files.createFile(Path.of("../observed"));
                        getLogger().info("W104 finished 48 moves 6 floors");
                    }
                    return;
                }
            }
            throw new IllegalStateException("missing arena "+name);
        }catch(Exception e){getLogger().log(java.util.logging.Level.SEVERE,"measurement failed",e);}
    }

    void inspect(World world,Object arena,UpperHunts region)throws Exception{
        var rules=(Valthera)read(arena,"rules");
        var c=region.arena();
        int radius=(int)read(region.atlas(),"radius");
        Location start=new Location(world,c.x(),c.y(),c.z());
        Location rim=start.clone().add(radius-1.25,0,0);
        for(var p:List.of(start,rim))for(int i=-2;i<=2;i++)for(int j=-2;j<=2;j++)
            world.getChunkAt((p.getBlockX()>>4)+i,(p.getBlockZ()>>4)+j);
        var id=UUID.randomUUID();
        var mob=region.guardian();
        var m=new GuardianTrial.Member(new Life(new SessionKey(id,1),1,world.getUID()),1,mob.maxLevel());
        var ctor=GuardianTrial.class.getDeclaredConstructor(Map.class,Valthera.Guardian.class,UUID.class,Valthera.Mob.class);
        ctor.setAccessible(true);
        var trial=ctor.newInstance(Map.of(id,m),rules.challenge(rules.arenaCenter(),1,true).orElseThrow(),world.getUID(),mob);
        var spawn=arena.getClass().getDeclaredMethod("spawn",Location.class,Valthera.Mob.class);
        spawn.setAccessible(true);
        var h=(Husk)spawn.invoke(arena,start,mob);
        try{
            var make=fight.getDeclaredConstructors()[0];
            make.setAccessible(true);
            var game=make.newInstance(arena,read(arena,"combat"),read(arena,"skills"),h,trial,rules,region);
            var warn=fight.getDeclaredMethod("warn");
            var trace=Class.forName("com.ashenrealms.rpg.listeners.WardenWarning",true,fight.getClassLoader())
                    .getDeclaredMethod("trace",ValtheraBehaviour.Area.class);
            trace.setAccessible(true);
            warn.setAccessible(true);
            var moves=(List<?>)read(read(game,"clock"),"attacks");
            if(moves.size()!=8)throw new IllegalStateException("moves");
            for(var item:moves){
                var move=(ValtheraBehaviour.Move)item;
                var a=move.area();
                var dots=(List<?>)trace.invoke(null,a);
                assign(game,"warning",dots);
                for(var site:List.of(start,rim)){
                    var dir=site==start?new Vector(-.6,0,.8):new Vector(1,0,0);
                    assign(game,"aim",dir);
                    assign(game,"sites",List.of(site));
                    cases.add(String.join(",",Integer.toString(floor),move.clip(),a.shape().name(),
                        Double.toString(a.range()),Double.toString(a.width()),Integer.toString(a.hits()),
                        Integer.toString(c.x()),Integer.toString(c.y()),Integer.toString(c.z()),Integer.toString(radius),
                        Double.toString(site.getX()),Double.toString(dir.getX()),Double.toString(dir.getZ()),Integer.toString(dots.size())));
                    warn.invoke(game);
                }
            }
            ((AutoCloseable)game).close();
            getLogger().info("W104 checked "+world.getName()+" "+mob.id());
        }finally{
            Object adapter=read(arena,"adapter");
            var retire=adapter.getClass().getDeclaredMethod("retireArena",UUID.class);
            retire.setAccessible(true);
            retire.invoke(adapter,h.getUniqueId());
            if(h.isValid())throw new IllegalStateException("host not retired");
        }
    }
}

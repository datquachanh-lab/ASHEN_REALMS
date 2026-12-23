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

public final class Eclipse102Probe extends JavaPlugin {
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
            fight=Class.forName("com.ashenrealms.rpg.listeners.GuardianFight",true,Valthera.class.getClassLoader());
            getLogger().info("E102 awaiting observer");
            Bukkit.getScheduler().runTaskLater(this,this::measure,20);
        }catch(Exception ex){throw new IllegalStateException(ex);}
    }
    void measure(){
        World world=Bukkit.getWorld("floor_01_valthera");
        if(world==null || !Files.exists(Path.of("../attached"))){
            if(++waits>80){
                getLogger().severe("observation unavailable");
                return;
            }
            Bukkit.getScheduler().runTaskLater(this,this::measure,10);
            return;
        }
        try{
            Object arena=null;
            for(var l:PlayerInteractEvent.getHandlerList().getRegisteredListeners()){
                var a=l.getListener();
                if(a.getClass().getSimpleName().equals("GuardianArena") && read(a,"forest")==null)arena=a;
            }
            var rules=(Valthera)read(arena,"rules");
            var c=rules.arenaCenter();
            Location start=new Location(world,c.x(),rules.arenaHeight(),c.z());
            for(int i=-1;i<=1;i++) for(int j=-1;j<=1;j++)
                world.getChunkAt((start.getBlockX()>>4)+i,(start.getBlockZ()>>4)+j);
            var id=UUID.randomUUID();
            var m=new GuardianTrial.Member(new Life(new SessionKey(id,1),1,world.getUID()),1,8);
            var ctor=GuardianTrial.class.getDeclaredConstructor(Map.class,Valthera.Guardian.class,UUID.class,Valthera.Mob.class);
            ctor.setAccessible(true);
            var base=rules.registry().get(GuardianTrial.ID);
            var trial=ctor.newInstance(Map.of(id,m),rules.challenge(c,1,true).orElseThrow(),world.getUID(),base);
            var mob=new Valthera.Mob(base.id(),base.tier(),base.minLevel(),base.maxLevel(),trial.hp(rules),
                    base.xp(),base.goldMin(),base.goldMax(),base.name(),base.defense(),base.resistance(),
                    420,base.damage(),.20);
            var spawn=arena.getClass().getDeclaredMethod("spawn",Location.class,Valthera.Mob.class);
            spawn.setAccessible(true);
            var h=(Husk)spawn.invoke(arena,start,mob);
            try{
                var make=fight.getDeclaredConstructors()[0];
                make.setAccessible(true);
                var game=make.newInstance(arena,read(arena,"combat"),read(arena,"skills"),h,trial,rules);
                var warn=fight.getDeclaredMethod("warnArea",ValtheraBehaviour.Move.class);
                var outline=fight.getDeclaredMethod("landingOutline",Location.class);
                warn.setAccessible(true);
                outline.setAccessible(true);
                var move=FallenGuardian.profile().moves().stream().filter(v->v.clip().equals(FallenGuardian.ECLIPSE)).findFirst().orElseThrow();
                getLogger().info("E102 origin "+start.getX()+" "+start.getY()+" "+start.getZ());
                assign(game,"origin",start);
                for(var v:List.of(new Vector(1,0,0),new Vector(0,0,-1),new Vector(-.6,0,.8))){
                    assign(game,"aim",v);
                    for(double d:new double[]{0,2,5,6.5}){
                        assign(game,"landing",start.clone().add(v.clone().multiply(d)));
                        warn.invoke(game,move);
                    }
                    outline.invoke(game,start.clone().add(v.clone().multiply(6.66)).add(0,.08,0));
                }
                ((AutoCloseable)game).close();
            }finally{
                Object adapter=read(arena,"adapter");
                var retire=adapter.getClass().getDeclaredMethod("retireArena",UUID.class);
                retire.setAccessible(true);
                retire.invoke(adapter,h.getUniqueId());
                if(h.isValid())throw new IllegalStateException("host not retired");
            }
            Files.createFile(Path.of("../observed"));
            getLogger().info("E102 finished 12 casts 3 drift outlines");
        }catch(Exception e){getLogger().log(java.util.logging.Level.SEVERE,"measurement failed",e);}
    }
}

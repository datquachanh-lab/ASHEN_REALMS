package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.combat.*;
import org.bukkit.*;
import org.bukkit.entity.Husk;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.Path;
import java.util.*;

public final class Pursuit125Probe extends JavaPlugin {
    private final Map<Husk,Double> bodies=new LinkedHashMap<>();
    private Object scene;
    private NonPlayerCombatRegistry registry;
    private int since;
    private int sampled;
    private final Map<Husk,List<Integer>> jumps=new LinkedHashMap<>();
    private static Object read(Object owner,String name)throws Exception{
        var field=owner.getClass().getDeclaredField(name);
        field.setAccessible(true);
        return Objects.requireNonNull(field.get(owner));
    }
    private static void check(boolean ok,String msg){if(!ok)throw new IllegalStateException(msg);}
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{start();}catch(Throwable t){fail(t);}
        },60L);
    }
    private void fail(Throwable t){
        getLogger().log(java.util.logging.Level.SEVERE,"Pursuit probe failed",t);
        Bukkit.getScheduler().cancelTasks(this);
    }
    private void start()throws Exception{
        check(Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_pursuit125b","server"))
                && Bukkit.getIp().equals("127.0.0.1") && Bukkit.getPort()==25757
                && Bukkit.getOnlinePlayers().isEmpty() && Bukkit.getPluginManager().isPluginEnabled("NMinimap"),"sandbox");
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        var skills=read(core.getCombat(),"skills");
        scene=read(skills,"scene");
        registry=(NonPlayerCombatRegistry)read(scene,"registry");
        var adapter=read(skills,"valthera");
        var rules=(Valthera)read(adapter,"rules");
        var register=adapter.getClass().getDeclaredMethod("registerArena",Husk.class,Valthera.Mob.class);
        register.setAccessible(true);
        var w=Objects.requireNonNull(Bukkit.getWorld("floor_01_valthera"));
        var bear=rules.lairs().stream().filter(l->l.mob().equals(Warbear.ID)).findFirst().orElseThrow();
        for(var point:List.of(new Valthera.Lair("valthera_ash_boar",36,66,-43),bear)){
            int x=point.x(),z=point.z();
            for(int dx=-1;dx<=1;dx++)for(int dz=-1;dz<=1;dz++){
                int cx=(x>>4)+dx,cz=(z>>4)+dz;
                check(w.isChunkGenerated(cx,cz),"missing chunk");
                w.addPluginChunkTicket(cx,cz,this);
            }
            var spec=rules.registry().get(point.mob());
            var mob=ValtheraHost.spawnHunt(core,new Location(w,x+.5,point.y(),z+.5),spec,spec.minLevel());
            mob.setGravity(false);
            register.invoke(adapter,mob,spec);
            double max=mob.getHealth();
            bodies.put(mob,max);
            jumps.put(mob,new ArrayList<>());
            mob.setHealth(max*.5);
            observe(mob);
        }
        since=Bukkit.getCurrentTick();
        Bukkit.getScheduler().runTaskTimer(this,()->{
            try{sample();}catch(Throwable t){fail(t);}
        },1,1);
    }
    private double observe(Husk body)throws Exception{
        var method=scene.getClass().getDeclaredMethod("target",UUID.class);
        method.setAccessible(true);
        var t=(CombatTarget.NonPlayerTarget)method.invoke(scene,body.getUniqueId());
        var s=registry.snapshot(t).orElseThrow();
        return s.hp()/s.maxHp();
    }
    private void sample()throws Exception{
        int n=Bukkit.getCurrentTick()-since;
        check(n==++sampled && Bukkit.getOnlinePlayers().isEmpty(),"tick gap");
        for(var mob:bodies.keySet()){
            check(mob.isValid() && !mob.isDead(),"host removed at "+n);
            var steps=jumps.get(mob);
            double ratio=mob.getHealth()/bodies.get(mob);
            double expected=.5+steps.size()*.1;
            if(ratio>expected+.001){
                check(Math.abs(ratio-expected-.1)<.001 && (steps.isEmpty()?n>=60 && n<=66:n-steps.getLast()==20),"tick "+n+" ratio "+ratio);
                steps.add(n);
            }
            check(Math.abs(ratio-(.5+steps.size()*.1))<.001 && Math.abs(observe(mob)-ratio)<.001,"HP mismatch "+n);
        }
        if(n==152){
            for(var ticks:jumps.values())check(ticks.size()==5,"missing pulse "+ticks);
            getLogger().info("Pursuit125 pulses "+jumps.values());
            Bukkit.getScheduler().cancelTasks(this);
            bodies.keySet().forEach(Husk::remove);
            getLogger().info("Pursuit125 matched Core and Paper HP for boar and warbear");
        }
    }
}

package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.combat.CombatTarget.NonPlayerTarget;
import com.ashenrealms.rpg.skills.CombatSkillBridge;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.ValtheraBehaviour.Brain;
import org.bukkit.*;
import org.bukkit.entity.*;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.util.Vector;
import org.bukkit.util.BoundingBox;
import java.util.*;
import static qa.BossHealthProbe.*;

/** Separate nonpersistent hosts on a flat, empty Paper sandbox. No player, drops or packet emulation. */
public final class ColossusProbe extends JavaPlugin {
    private final List<Husk> bodies=new ArrayList<>();
    private final List<Lane> lanes=new ArrayList<>();
    private World floor;
    private boolean done;
    private int tick;
    private record Lane(int n,Husk body,Object agent,Colossus state,NonPlayerTarget target){}
    private NonPlayerCombatRegistry registry;
    private MobCombatSink sink;
    private Object scene;
    @Override public void onEnable() {
        Bukkit.getScheduler().runTaskLater(this,()->{
            try { prepare(); } catch(Throwable t) { fail(t); }
        },60);
    }
    private void prepare() throws Exception {
        floor=Objects.requireNonNull(Bukkit.getWorld("floor_01_valthera"));
        check(floor.getWorldType()==WorldType.FLAT && Bukkit.getOnlinePlayers().isEmpty()
                && floor.getDifficulty()==Difficulty.NORMAL,"isolated");
        floor.addPluginChunkTicket(0,0,this);
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        var combat=core.getCombat();
        Object skills=field(combat,"skills"), adapter=Objects.requireNonNull(field(skills,"valthera"));
        scene=field(skills,"scene");
        var bridge=(CombatSkillBridge)call(skills,"valtheraBridge",new Class[]{});
        registry=(NonPlayerCombatRegistry)field(scene,"registry");
        sink=new MobCombatSink(registry,CombatClock.system());
        var rules=Valthera.load();
        var spec=rules.registry().get(Colossus.ID);
        var ctor=Class.forName("com.ashenrealms.rpg.listeners.ValtheraAgent",true,core.getClass().getClassLoader())
            .getDeclaredConstructor(adapter.getClass(),combat.getClass(),skills.getClass(),Valthera.class,Valthera.Mob.class,int.class,Husk.class);
        ctor.setAccessible(true);
        for(int n=0;n<4;n++) {
            var h=ValtheraHost.spawn(core,new Location(floor,4.5,80,2.5+3*n),spec,8);
            bodies.add(h);
            h.setGravity(false);
            call(skills,"bindHost",new Class[]{LivingEntity.class,int.class},h,spec.hp());
            var agent=ctor.newInstance(adapter,combat,skills,rules,spec,8,h);
            var target=(NonPlayerTarget)call(scene,"target",new Class[]{UUID.class},h.getUniqueId());
            var state=(Colossus)field(agent,"colossus");
            var brain=(Brain)field(agent,"brain");
            check(registry.snapshot(target).orElseThrow().maxPoise()==260,"poise");
            if(n<3) h.setHealth(512);
            var chosen=state.choose(brain,n<3?5:8,bridge.hpFraction(h.getUniqueId()));
            check(chosen.clip().equals(n<3?Colossus.AEGIS:Colossus.CRASH),"choice");
            call(agent,"cue",new Class[]{String.class},chosen.clip());
            lanes.add(new Lane(n,h,agent,state,target));
        }
        Bukkit.getScheduler().runTaskTimer(this,()->{
            if(done)return;
            try { step(); } catch(Throwable t) { fail(t); }
        },1,1);
    }
    private boolean ray(Husk h,boolean front) {
        var box=h.getBoundingBox();
        var dir=new Vector(0,0,1).rotateAroundY(-Math.toRadians(h.getBodyYaw()));
        if(!front)dir.multiply(-1);
        var eye=box.getCenter().add(new Vector(0,.14*box.getHeight(),0)).add(dir.clone().multiply(3));
        return (boolean)call(scene,"chestRay",new Class[]{BoundingBox.class,float.class,Vector.class,Vector.class,double.class},
                box,h.getBodyYaw(),eye,dir.multiply(-1),4d);
    }
    private void step() {
        check(Bukkit.getOnlinePlayers().isEmpty(),"unexpected login");
        tick++;
        for(var lane:lanes) {
            var h=lane.body();
            var s=lane.state();
            int n=lane.n();
            var target=lane.target();
            check(h.isValid() && !h.isDead(),"missing body");
            if(tick==18 && n<3) {
                sink.apply(target,0,n==0?119.99:n==1?120:80,false);
                if(n==2)sink.control(target,new CcInput(CcInput.Kind.HARD_CC,1,true,0,40));
            }
            call(lane.agent(),"tick",new Class[]{long.class},(long)tick);
            if(n==3) {
                if(tick==12)s.overheat();
                check(s.hot()==(tick>=12 && tick<56),"overheat");
                if(tick==55 || tick==56) {
                    boolean front=ray(h,true),back=ray(h,false);
                    check(front && !back,"body orientation");
                    var hit=sink.apply(target,100,10,false,true,false,front);
                    check(hit.hp()==(tick==55?175:85) && hit.poise()==(tick==55?20:10),"core");
                    getLogger().info("colossus-core tick="+tick+" front="+front+" rear="+back+" loss="+hit.hp()+" poise="+hit.poise());
                }
            } else {
                if(n==0 && tick==20) check(sink.apply(target,100,0,false).hp()==0,"absorption");
                double expected=n!=0 || tick<19 || tick>=219?0:tick==19?232.8:147.8;
                check(Math.abs(s.shield()-expected)<1e-8,"shield lane "+n+" tick "+tick);
                if(Set.of(19,20,218,219).contains(tick))
                    getLogger().info("colossus-bell lane="+n+" tick="+tick+" shield="+s.shield()
                        +" poise="+registry.snapshot(target).orElseThrow().poise());
            }
        }
        if(tick==219) {
            getLogger().info("colossus-verified=876");
            finish();
        }
    }
    private void fail(Throwable t) {
        getLogger().log(java.util.logging.Level.SEVERE,"colossus-failed",t);
        finish();
    }
    private void finish() {
        if(done)return;
        done=true;
        bodies.forEach(Entity::remove);
        if(floor!=null)floor.removePluginChunkTickets(this);
        getLogger().info("colossus-finished");
    }
    @Override public void onDisable() {finish();}
}

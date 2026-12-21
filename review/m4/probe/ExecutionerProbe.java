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
import java.util.*;
import static qa.BossHealthProbe.*;

/** Three standalone real bodies. No fake clients. Manually drive choice, release and displacement. */
public final class ExecutionerProbe extends JavaPlugin {
    private final List<Husk> bodies=new ArrayList<>();
    private final List<Lane> lanes=new ArrayList<>();
    private World floor;
    private boolean done;
    private int tick;
    private record Lane(int n,Husk body,Object agent,Executioner state,Brain brain,NonPlayerTarget target){}
    private NonPlayerCombatRegistry registry;
    private MobCombatSink sink;
    @Override public void onEnable() {
        Bukkit.getScheduler().runTaskLater(this,()->{
            try { prepare(); }
            catch(Throwable t) { fail(t); }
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
        Object scene=field(skills,"scene");
        CombatSkillBridge bridge=(CombatSkillBridge)call(skills,"valtheraBridge",new Class[]{});
        registry=(NonPlayerCombatRegistry)field(scene,"registry");
        sink=new MobCombatSink(registry,CombatClock.system());
        var rules=Valthera.load();
        var spec=rules.registry().get(Executioner.ID);
        var ctor=Class.forName("com.ashenrealms.rpg.listeners.ValtheraAgent",true,core.getClass().getClassLoader())
            .getDeclaredConstructor(adapter.getClass(),combat.getClass(),skills.getClass(),Valthera.class,Valthera.Mob.class,int.class,Husk.class);
        ctor.setAccessible(true);
        for(int n=0;n<3;n++) {
            var h=ValtheraHost.spawn(core,new Location(floor,2.5,80,2.5+5*n),spec,8);
            bodies.add(h);
            h.setGravity(false);
            call(skills,"bindHost",new Class[]{LivingEntity.class,int.class},h,spec.hp());
            var agent=ctor.newInstance(adapter,combat,skills,rules,spec,8,h);
            var target=(NonPlayerTarget)call(scene,"target",new Class[]{UUID.class},h.getUniqueId());
            var state=(Executioner)field(agent,"executioner");
            var brain=(Brain)field(agent,"brain");
            check(registry.snapshot(target).orElseThrow().maxPoise()==220,"poise");
            check(state.choose(brain,0,6,bridge.hpFraction(h.getUniqueId()))==null,"early");
            h.setHealth(562);
            double fraction=bridge.hpFraction(h.getUniqueId());
            check(fraction==562d/1024 && state.choose(brain,0,6,fraction).clip().equals(Executioner.BANNER),"threshold");
            call(agent,"cue",new Class[]{String.class},Executioner.BANNER);
            lanes.add(new Lane(n,h,agent,state,brain,target));
        }
        Bukkit.getScheduler().runTaskTimer(this,()->{
            if(done)return;
            try { step(); } catch(Throwable t) { fail(t); }
        },1,1);
    }
    private void step() {
        check(Bukkit.getOnlinePlayers().isEmpty(),"unexpected login");
        tick++;
        for(var lane:lanes) {
            var h=lane.body();
            var s=lane.state();
            check(h.isValid() && !h.isDead(),"missing body");
            if(lane.n()==0 && tick==8) {
                var cc=sink.control(lane.target(),new CcInput(CcInput.Kind.HARD_CC,1,true,0,10));
                check(cc.convertedPoiseDamage()==10 && s.disrupted(),"converted CC");
            }
            if(lane.n()!=0 && lane.brain().advance(tick)==0) {
                check(tick==9,"timing");
                var at=h.getLocation();
                s.raise(tick,at.getX(),at.getY(),at.getZ());
                call(lane.agent(),"bannerRing",new Class[]{});
            }
            if(lane.n()==1 && tick==30) check(h.teleport(h.getLocation().add(7,0,0)),"to edge");
            if(lane.n()==1 && tick==31) check(h.teleport(h.getLocation().add(.5,0,0)),"outside");
            if(lane.n()==1 && tick==32) check(h.teleport(h.getLocation().subtract(7.5,0,0)),"return");
            call(lane.agent(),"tick",new Class[]{long.class},(long)tick);
            boolean active=lane.n()!=0 && tick>=9 && tick<(lane.n()==1?31:249);
            boolean exposed=lane.n()==0?tick>=8 && tick<32:lane.n()==1 && tick>=31 && tick<55;
            check(s.active(tick)==active && s.exposed(tick)==exposed,"lane="+lane.n()+" tick="+tick);
            if(Set.of(8,9,30,31,32,55,248,249).contains(tick))
                getLogger().info("executioner-lane="+lane.n()+" tick="+tick+" active="+s.active(tick)+" exposed="+s.exposed(tick)
                    +" poise="+registry.snapshot(lane.target()).orElseThrow().poise());
        }
        if(tick==249) {
            getLogger().info("executioner-verified=747");
            finish();
        }
    }
    private void fail(Throwable t) {
        getLogger().log(java.util.logging.Level.SEVERE,"executioner-failed",t);
        finish();
    }
    private void finish() {
        if(done)return;
        done=true;
        bodies.forEach(Entity::remove);
        if(floor!=null)floor.removePluginChunkTickets(this);
        getLogger().info("executioner-finished");
    }
    @Override public void onDisable() {finish();}
}

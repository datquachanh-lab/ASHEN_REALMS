package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.combat.CombatTarget.NonPlayerTarget;
import com.ashenrealms.rpg.world.valthera.*;
import org.bukkit.*;
import org.bukkit.block.Block;
import org.bukkit.entity.*;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.util.Vector;
import java.util.*;
import static qa.BossHealthProbe.*;

/** Real Paper physics in a disposable flat world. Bypasses acquisition only. No simulated player. */
public final class WarbearProbe extends JavaPlugin {
    private final List<Block> blocks=new ArrayList<>();
    private final List<Husk> bodies=new ArrayList<>();
    private final List<Lane> lanes=new ArrayList<>();
    private World floor;
    private boolean done;
    private int tick;
    private record Lane(int n, Husk body, Object agent, Warbear bear, ValtheraRush rush, NonPlayerTarget target){}
    private NonPlayerCombatRegistry registry;
    private MobCombatSink sink;
    private void place(int x,int y,int z) {
        Block b=floor.getBlockAt(x,y,z);
        check(b.getType().isAir(),"air");
        b.setType(Material.STONE,false);
        blocks.add(b);
    }
    static void set(Object obj,String name,Object value) throws Exception {
        var f=obj.getClass().getDeclaredField(name);
        f.setAccessible(true);
        f.set(obj,value);
    }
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
        for(int x=0;x<15;x++) for(int z=0;z<15;z++) place(x,79,z);
        place(7,80,7); place(7,81,7);
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        var combat=core.getCombat();
        Object skills=field(combat,"skills"), adapter=Objects.requireNonNull(field(skills,"valthera"));
        Object scene=field(skills,"scene");
        registry=(NonPlayerCombatRegistry)field(scene,"registry");
        sink=new MobCombatSink(registry,CombatClock.system());
        var rules=Valthera.load();
        var spec=rules.registry().get(Warbear.ID);
        var move=rules.behaviour(spec.id()).moves().get(1);
        var ctor=Class.forName("com.ashenrealms.rpg.listeners.ValtheraAgent",true,core.getClass().getClassLoader())
            .getDeclaredConstructor(adapter.getClass(),combat.getClass(),skills.getClass(),Valthera.class,Valthera.Mob.class,int.class,Husk.class);
        ctor.setAccessible(true);
        for(int n=0;n<3;n++) {
            var h=ValtheraHost.spawn(core,new Location(floor,2.5,80,2.5+5*n),spec,8);
            bodies.add(h);
            call(skills,"bindHost",new Class[]{LivingEntity.class,int.class},h,spec.hp());
            var agent=ctor.newInstance(adapter,combat,skills,rules,spec,8,h);
            var target=(NonPlayerTarget)call(scene,"target",new Class[]{UUID.class},h.getUniqueId());
            var state=(Warbear)field(agent,"bear");
            var rush=new ValtheraRush(h,new Vector(1,0,0),move);
            set(agent,"rush",rush);
            set(agent,"charge",move);
            lanes.add(new Lane(n,h,agent,state,rush,target));
        }
        Bukkit.getScheduler().runTaskTimer(this,()->{
            if(done)return;
            try { step(); } catch(Throwable t) { fail(t); }
        },6,1);
    }
    private void step() {
        check(Bukkit.getOnlinePlayers().isEmpty(),"unexpected login");
        for(var lane:lanes) {
            var h=lane.body();
            if(tick==0) {
                lane.bear().launch();
                call(lane.agent(),"cue",new Class[]{String.class},Warbear.TRAMPLE);
            }
            if(!lane.rush().done()) {
                if(lane.n()==2) {
                    lane.rush().step(p->p.getX()<7);
                    if(lane.rush().done())lane.bear().cancel();
                } else call(lane.agent(),"advanceRush",new Class[]{});
            }
            if(tick==12) {
                var snap=registry.snapshot(lane.target()).orElseThrow();
                double dx=h.getLocation().getX()-2.5;
                boolean wall=lane.n()==1;
                double damage=sink.apply(lane.target(),100,0,false,true,false).hp();
                getLogger().info("warbear-lane="+lane.n()+" dx="+dx+" wall="+lane.rush().hitWall()
                    +" plates="+lane.bear().plates()+" stunned="+snap.stunned()+" physical="+damage+" poise="+snap.maxPoise());
                check(lane.rush().done() && lane.rush().hitWall()==wall && snap.stunned()==wall
                    && lane.bear().plates()==(wall?2:3) && damage==(wall?112.5:75) && snap.maxPoise()==250,"state");
                check(lane.n()==0?Math.abs(dx-9.5)<.1:dx>3 && dx<4.5,"distance");
            }
        }
        if(++tick==13) {
            getLogger().info("warbear-verified=3");
            finish();
        }
    }
    private void fail(Throwable t) {
        getLogger().log(java.util.logging.Level.SEVERE,"warbear-failed",t);
        finish();
    }
    private void finish() {
        if(done)return;
        done=true;
        bodies.forEach(Entity::remove);
        blocks.forEach(b->b.setType(Material.AIR,false));
        if(floor!=null)floor.removePluginChunkTickets(this);
        getLogger().info("warbear-finished");
    }
    @Override public void onDisable() {finish();}
}

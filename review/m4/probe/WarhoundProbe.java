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
public final class WarhoundProbe extends JavaPlugin {
    private final List<Block> blocks=new ArrayList<>();
    private final List<Husk> bodies=new ArrayList<>();
    private final List<Lane> lanes=new ArrayList<>();
    private World floor;
    private boolean done;
    private int tick;
    private record Lane(int n,Husk body,Object agent,HoundDash dash,Location sample,UUID id) {}
    private final int[] contacts=new int[5];
    private final double[] peak=new double[5],bend=new double[5];
    private final int[] ended=new int[5];
    private void place(int x,int y,int z) {
        Block b=floor.getBlockAt(x,y,z);
        check(b.getType().isAir(),"air");
        b.setType(Material.STONE,false);
        blocks.add(b);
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
        for(int y=80;y<84;y++) place(7,y,4);
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        var combat=core.getCombat();
        Object skills=field(combat,"skills"), adapter=Objects.requireNonNull(field(skills,"valthera"));
        var rules=Valthera.load();
        var spec=rules.registry().get(Warhound.ID);
        var moves=rules.behaviour(spec.id()).moves();
        var ctor=Class.forName("com.ashenrealms.rpg.listeners.ValtheraAgent",true,core.getClass().getClassLoader())
            .getDeclaredConstructor(adapter.getClass(),combat.getClass(),skills.getClass(),Valthera.class,Valthera.Mob.class,int.class,Husk.class);
        ctor.setAccessible(true);
        for(int n=0;n<5;n++) {
            double z=1.5+3*n;
            double x=n==3?12.5:2.5;
            var h=ValtheraHost.spawn(core,new Location(floor,x,80,z),spec,8);
            bodies.add(h);
            call(skills,"bindHost",new Class[]{LivingEntity.class,int.class},h,spec.hp());
            var agent=ctor.newInstance(adapter,combat,skills,rules,spec,8,h);
            var focus=new Location(floor,x+3,80,z,90,0);
            var move=moves.get(n==2?0:n==3?2:1);
            var dash=new HoundDash(h,move,new Vector(1,0,0),focus,n==3?-1:1,n==4?1.15:1);
            var sample=n==3?new Location(floor,x-3.7,80,z-4):new Location(floor,x+2,80,z+(n==2?1.3:0));
            lanes.add(new Lane(n,h,agent,dash,sample,UUID.randomUUID()));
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
            int n=lane.n();
            if(tick==0) call(lane.agent(),"cue",new Class[]{String.class},n==2?Warhound.FLANK:n==3?Warhound.TAIL:Warhound.JAW);
            if(!lane.dash().done()) {
                lane.dash().step(p->true);
                if(lane.dash().contact(lane.id(),lane.sample())) contacts[n]++;
                check(!lane.dash().contact(lane.id(),lane.sample()),"duplicate contact");
                var pos=h.getLocation();
                peak[n]=Math.max(peak[n],pos.getY()-80);
                bend[n]=Math.max(bend[n],Math.abs(pos.getZ()-(1.5+3*n)));
                if(lane.dash().done())ended[n]=tick;
            }
            if(tick==10) {
                var pos=h.getLocation();
                double dx=pos.getX()-(n==3?12.5:2.5),dz=pos.getZ()-(1.5+3*n);
                getLogger().info("warhound-lane="+n+" dx="+dx+" dz="+dz+" height="+peak[n]+" side="+bend[n]
                    +" contact="+contacts[n]+" tick="+ended[n]+" complete="+lane.dash().complete());
                check(lane.dash().done() && lane.dash().complete()==(n!=1) && contacts[n]==1,"contact/finish");
                check(switch(n) {
                    case 0,4 -> Math.abs(dx-7.5)<.15 && peak[n]>.65 && ended[n]==(n==0?6:5);
                    case 1 -> dx>2 && dx<4.5;
                    case 2 -> dx>4 && Math.abs(dz)<.2 && bend[n]>1;
                    default -> Math.abs(dz+4)<.15 && Math.abs(dx)<.15;
                },"physics");
            }
        }
        if(++tick==11) {
            getLogger().info("warhound-verified=5");
            finish();
        }
    }
    private void fail(Throwable t) {
        getLogger().log(java.util.logging.Level.SEVERE,"warhound-failed",t);
        finish();
    }
    private void finish() {
        if(done)return;
        done=true;
        bodies.forEach(Entity::remove);
        blocks.forEach(b->b.setType(Material.AIR,false));
        if(floor!=null)floor.removePluginChunkTickets(this);
        getLogger().info("warhound-finished");
    }
    @Override public void onDisable() {finish();}
}

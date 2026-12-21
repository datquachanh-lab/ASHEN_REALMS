package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.combat.CombatTarget.NonPlayerTarget;
import com.ashenrealms.rpg.world.valthera.*;
import org.bukkit.*;
import org.bukkit.entity.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import java.util.function.BiConsumer;
import static qa.BossHealthProbe.*;

/** Real arena ground, Paper hosts and Core combat sinks. No participant, receipt or loot simulation. */
public final class GuardianProbe extends JavaPlugin {
    private World floor;
    private Object adapter,arena;
    private final List<org.bukkit.block.Block> ground=new ArrayList<>();
    private final List<Husk> bodies=new ArrayList<>();
    @Override public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try { run(); }
            catch(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"guardian-failed",t);}
            finally {
                for(var h:bodies)if(h.isValid())h.remove();
                for(var b:ground)b.setType(Material.AIR,false);
                if(floor!=null)floor.removePluginChunkTickets(this);
                getLogger().info("guardian-finished");
            }
        },60);
    }
    private void run() throws Exception {
        floor=Objects.requireNonNull(Bukkit.getWorld("floor_01_valthera"));
        check(Bukkit.getOnlinePlayers().isEmpty() && floor.getDifficulty()==Difficulty.NORMAL
                && floor.getWorldType()==WorldType.FLAT,"QA only");
        for(int x=29;x<=30;x++)for(int z=29;z<=30;z++)floor.addPluginChunkTicket(x,z,this);
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        var skills=field(core.getCombat(),"skills");
        var scene=field(skills,"scene");
        var registry=(NonPlayerCombatRegistry)field(scene,"registry");
        var sink=new MobCombatSink(registry,CombatClock.system());
        adapter=field(skills,"valthera");
        arena=field(adapter,"arena");
        var siteArgs=new Class[]{World.class,int.class};
        check(call(arena,"site",siteArgs,floor,0)==null,"void spawn");
        for(int x=473;x<=487;x++)for(int z=473;z<=487;z++){
            var block=floor.getBlockAt(x,73,z);
            check(block.getType().isAir(),"ground");
            ground.add(block);block.setType(Material.STONE,false);
        }
        var rules=Valthera.load();
        var base=rules.registry().get(GuardianTrial.ID);
        var visuals=Objects.requireNonNull(Bukkit.getServicesManager().load(ValtheraHost.Visuals.class));
        for(int n=1;n<=5;n++){
            int hp=5320+(n-1)*3458;
            var spec=new Valthera.Mob(base.id(),base.tier(),8,8,hp,base.xp(),base.goldMin(),base.goldMax(),
                    base.name(),15,14,420,41,.20);
            var loc=(Location)call(arena,"site",siteArgs,floor,0);
            check(loc!=null && loc.getY()==74,"location");
            var h=(Husk)call(arena,"spawn",new Class[]{Location.class,Valthera.Mob.class},loc,spec);
            bodies.add(h);
            var id=h.getUniqueId();
            var target=(NonPlayerTarget)call(scene,"target",new Class[]{UUID.class},id);
            var boss=(FallenGuardian)call(skills,"bindGuardian",new Class[]{UUID.class,int.class},id,n);
            check(target.kind()==TargetKind.BOSS && registry.snapshot(target).orElseThrow().hp()==hp,"binding");
            check(h.getHealth()==1024,"host cap");
            if(n==5)for(var m:FallenGuardian.profile().moves())if(!m.clip().equals("attack"))visuals.cue(h,m.clip());
            boss.advance(360,1,false);
            var shield=sink.apply(target,100,0,false,true,false,false,UUID.randomUUID(),true,true,true);
            check(shield.hp()==40,"guard");
            var broken=sink.apply(target,100,420,false,true,false,false,UUID.randomUUID(),false,true,true);
            check(broken.hp()==100 && broken.stagger().durationNanos()==2000000000L && !boss.guarding(),"break");
            var loss=sink.apply(target,100,0,false);
            check(loss.hp()==150,"vulnerability");
            double display=(double)call(scene,"hostDisplay",new Class[]{NonPlayerTarget.class},target);
            BiConsumer<UUID,Double> observe=(u,value)->call(scene,"publishing",new Class[]{UUID.class,double.class},u,value);
            call(skills,"publishHealth",new Class[]{LivingEntity.class,UUID.class,double.class,Set.class,BiConsumer.class},
                    h,id,display,new HashSet<UUID>(),observe);
            check(h.getHealth()==display && registry.snapshot(target).orElseThrow().hp()==hp-290,"scaled hp");
            getLogger().info("guardian-size="+n+" hp="+hp+" after="+(hp-290)+" body="+display+" id="+id);
            call(arena,"reset",new Class[]{});
            check(!h.isValid(),"cleanup");
        }
        call(arena,"summon",new Class[]{World.class},floor);
        check(((Set<?>)field(arena,"entities")).size()==2,"adds");
        call(arena,"reset",new Class[]{});
        check(((Map<?,?>)field(adapter,"hosts")).isEmpty(),"cleanup");
        getLogger().info("guardian-verified=5 adds=2");
    }
}

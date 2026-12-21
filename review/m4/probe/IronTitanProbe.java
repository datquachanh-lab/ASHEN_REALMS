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
public final class IronTitanProbe extends JavaPlugin {
    private World floor;
    private Object adapter,arena;
    private final List<org.bukkit.block.Block> ground=new ArrayList<>();
    private final List<Husk> bodies=new ArrayList<>();
    @Override public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try { run(); }
            catch(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"titan-failed",t);}
            finally {
                for(var h:bodies)if(h.isValid())h.remove();
                for(var b:ground)b.setType(Material.AIR,false);
                if(floor!=null)floor.removePluginChunkTickets(this);
                getLogger().info("titan-finished");
            }
        },60);
    }
    private void run() throws Exception {
        check(Boolean.getBoolean("qa.titan") && Bukkit.getIp().equals("127.0.0.1")
                && new java.io.File("floor_03_khaz_drumm/level.dat").isFile(),"sandbox only");
        floor=Bukkit.createWorld(new WorldCreator("floor_03_khaz_drumm").type(WorldType.FLAT).generateStructures(false));
        check(Bukkit.getOnlinePlayers().isEmpty() && floor.getDifficulty()==Difficulty.NORMAL
                && floor.getWorldType()==WorldType.FLAT,"QA only");
        for(int x=-1;x<=0;x++)for(int z=52;z<=54;z++)floor.addPluginChunkTicket(x,z,this);
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        var skills=field(core.getCombat(),"skills");
        var scene=field(skills,"scene");
        var registry=(NonPlayerCombatRegistry)field(scene,"registry");
        var sink=new MobCombatSink(registry,CombatClock.system());
        adapter=field(skills,"valthera");
        arena=field(adapter,"forge");
        var siteArgs=new Class[]{World.class,int.class};
        check(call(arena,"site",siteArgs,floor,0)==null,"void spawn");
        for(int x=-12;x<=12;x++)for(int z=848;z<=872;z++){
            var block=floor.getBlockAt(x,61,z);
            check(floor.getHighestBlockYAt(x,z)==65,"ground");
            for(int y=62;y<=65;y++)floor.getBlockAt(x,y,z).setType(Material.AIR,false);
            ground.add(block);block.setType(Material.STONE,false);
        }
        var rules=Valthera.load();
        var forest=(Khazrund)field(adapter,"mines");
        var base=forest.guardian();
        var visuals=Objects.requireNonNull(Bukkit.getServicesManager().load(ValtheraHost.Visuals.class));
        for(int n=1;n<=5;n++){
            var scaling=(Valthera.Guardian)((Optional<?>)call(rules,"partyScale",new Class[]{int.class,boolean.class},n,true)).orElseThrow();
            int hp=(int)Math.round(base.hp()*scaling.hpMultiplier());
            var spec=new Valthera.Mob(base.id(),base.tier(),23,23,hp,base.xp(),base.goldMin(),base.goldMax(),
                    base.name(),base.defense(),base.resistance(),base.poise(),base.damage(),base.speed());
            var loc=(Location)call(arena,"site",siteArgs,floor,0);
            check(loc!=null && loc.getY()==62,"location");
            var h=(Husk)call(arena,"spawn",new Class[]{Location.class,Valthera.Mob.class},loc,spec);
            bodies.add(h);
            var id=h.getUniqueId();
            var target=(NonPlayerTarget)call(scene,"target",new Class[]{UUID.class},id);
            check(target.kind()==TargetKind.BOSS && registry.snapshot(target).orElseThrow().hp()==hp,"binding");
            check(h.getHealth()==1024 && ValtheraHost.owns(h,Khazrund.GUARDIAN),"host cap/model");
            if(n==5)for(var move:ForestWarden.IRON){
                getLogger().info("titan-cast="+move.clip()+" ticks="+move.duration());
                visuals.cue(h,move.clip());
            }
            var lost=sink.apply(target,290,0,false);
            check(lost.hp()==290,"damage");
            double display=(double)call(scene,"hostDisplay",new Class[]{NonPlayerTarget.class},target);
            BiConsumer<UUID,Double> observe=(u,value)->call(scene,"publishing",new Class[]{UUID.class,double.class},u,value);
            call(skills,"publishHealth",new Class[]{LivingEntity.class,UUID.class,double.class,Set.class,BiConsumer.class},
                    h,id,display,new HashSet<UUID>(),observe);
            check(h.getHealth()==display && registry.snapshot(target).orElseThrow().hp()==hp-290,"scaled hp");
            getLogger().info("titan-size="+n+" hp="+hp+" after="+(hp-290)+" body="+display+" id="+id);
            call(arena,"reset",new Class[]{});
            check(!h.isValid(),"cleanup");
        }
        call(arena,"summon",new Class[]{World.class},floor);
        var adds=(Set<?>)field(arena,"entities");
        check(adds.size()==2,"adds");
        for(var id:adds)check(ValtheraHost.owns((Husk)floor.getEntity((UUID)id),"khazdrumm_clockwork_scarab"),"foreign add");
        call(arena,"reset",new Class[]{});
        check(((Map<?,?>)field(adapter,"hosts")).isEmpty(),"cleanup");
        getLogger().info("titan-verified=5 adds=2");
    }
}

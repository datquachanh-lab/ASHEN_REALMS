package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.combat.CombatTarget.NonPlayerTarget;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.Valthera.Point;
import com.ashenrealms.rpg.world.valthera.ValtheraLairs.Viewer;
import org.bukkit.*;
import com.ashenrealms.rpg.world.TowerPortal;
import java.util.function.BiConsumer;
import org.bukkit.entity.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import static qa.BossHealthProbe.*;

/** Synthetic viewer positions. Temporary supports in an isolated flat world. No clients or real kills. */
public final class SummitBossProbe extends JavaPlugin {
    private World w;
    private int number=5;
    private Object adapter;
    @Override public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try {run();}
            catch(Throwable err){getLogger().info("summitboss-finished");getLogger().log(java.util.logging.Level.SEVERE,"summitboss-failed",err);}
            
        },50);
    }
    @SuppressWarnings("unchecked") private void run() throws Exception {
        check(Boolean.getBoolean("qa.summitboss") && Bukkit.getIp().equals("127.0.0.1") &&
                new java.io.File(TowerPortal.FLOORS.get(number-1)+"/level.dat").isFile(),"sandbox only");
        w=Bukkit.createWorld(new WorldCreator(TowerPortal.FLOORS.get(number-1)).type(WorldType.FLAT).generateStructures(false));
        check("127.0.0.1".equals(Bukkit.getIp()) && Bukkit.getOnlinePlayers().isEmpty()
                && w.getWorldType()==WorldType.FLAT && w.getDifficulty()==Difficulty.NORMAL
                && Boolean.getBoolean("qa.summitboss"),"isolated");

        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        Object skills=field(core.getCombat(),"skills");
        adapter=field(skills,"valthera");
        var rules=((FrontierRoute)field(adapter,"route")).floor(number);


        var live=(Map<UUID,?>)field(adapter,"hosts");
        var visuals=Bukkit.getServicesManager().load(ValtheraHost.Visuals.class);
        var viewers=new ArrayList<Viewer>();
        var actors=new LinkedHashMap<Valthera.Lair,Husk>();
        World first=Bukkit.getWorld("floor_01_valthera");
        int sector=0;
        for(var den:rules.lairs()){
            sector--;
            for(int dx=-12;dx<=12;dx++)for(int dz=-12;dz<=12;dz++){
                int x=den.x()+dx,z=den.z()+dz;
                w.addPluginChunkTicket(x>>4,z>>4,this);
                var support=w.getBlockAt(x,den.y()-1,z);
                check(!support.isLiquid() && w.getHighestBlockYAt(x,z)==65,"plain fixture");
                for(int y=den.y();y<=65;y++)w.getBlockAt(x,y,z).setType(Material.AIR,false);
                support.setType(Material.STONE,false);
            }
            var origin=new Point(den.x()+24.5,den.z()+.5);
            int before=live.size();
            pulse(List.of(new Viewer(origin,den.y(),false)));
            pulse(List.of(new Viewer(origin,den.y()+30,true)));
            pulse(List.of(new Viewer(origin,den.y(),true),new Viewer(den.center(),den.y(),false)));
            check(live.size()==before,"admission");
            var old=Set.copyOf(live.keySet());
            viewers.add(new Viewer(origin,den.y(),true));
            pulse(viewers);
            var fresh=new HashSet<>(live.keySet());
            fresh.removeAll(old);
            check(fresh.size()==1,"lair "+den.mob());
            var id=fresh.iterator().next();
            var h=(Husk)w.getEntity(id);
            check(h!=null && h.isValid() && ValtheraHost.owns(h,den.mob()),"native");
            var binding=((Map<?,?>)field(visuals,"tracked")).get(id);
            check(binding!=null && field(binding,"tracker")!=null && den.mob().equals(field(binding,"model")),"model");
            check(field(live.get(id),"level").equals(rules.guardian().maxLevel()),"level");
            check(!(boolean)call(adapter,"miniReady",new Class[]{World.class,int.class},w,sector),"cooldown");
            check((boolean)call(adapter,"miniReady",new Class[]{World.class,int.class},first,sector),"foreign lock");
            check((boolean)call(adapter,"forbidden",new Class[]{Entity.class,Location.class},h,new Location(w,230,den.y(),220)),"leash");
            check(!(boolean)call(adapter,"forbidden",new Class[]{Entity.class,Location.class},h,h.getLocation()),"native habitat");
            actors.put(den,h);
            getLogger().info("summitboss-host="+den.mob()+" uuid="+id+" level="+rules.guardian().maxLevel()+" sector="+sector);
        }
        pulse(viewers);
        check(live.size()==4,"duplicate");
        for(int n=0;n<=4;n++){
            int move=n;
            Bukkit.getScheduler().runTaskLater(this,()->{
                try{
                    check(Bukkit.getOnlinePlayers().isEmpty() && live.size()==4,"isolation");
                    for(var pair:actors.entrySet()){
                        var mob=pair.getKey().mob();
                        var h=pair.getValue();
                        check(h.isValid() && ValtheraHost.owns(h,mob),"persistent");
                        var action=rules.style(mob).moves().get(move);
                        getLogger().info("summitboss-move="+mob+" clip="+action.clip()+" ticks="+action.duration());
                        visuals.cue(h,action.clip());
                    }
                    if(move==4){
                        for(var h:actors.values())call(adapter,"retire",new Class[]{Mob.class},h);
                        pulse(viewers);
                        check(live.isEmpty(),"cooldown after retirement");
                        guardian(rules,core,skills);
                        w.removePluginChunkTickets(this);
                        if(++number<=7){run();return;}
                        getLogger().info("summitboss-verified");
                        getLogger().info("summitboss-finished");
                    }
                }catch(Throwable err){getLogger().log(java.util.logging.Level.SEVERE,"summitboss-failed",err);getLogger().info("summitboss-finished");}
            },1L+move*56L);
        }
    }
    private void guardian(Frontier forest,AshenRPG core,Object skills)throws Exception{
        var floor=w;
        var center=forest.arena();
        int radius=Math.max(15,forest.book().require(forest.worldName(),forest.guardian().id()).clearance().radius());
        for(int x=-radius;x<=radius;x++)for(int z=center.z()-radius;z<=center.z()+radius;z++){
            floor.addPluginChunkTicket(x>>4,z>>4,this);
            var block=floor.getBlockAt(x,center.y()-1,z);
            check(block.getType().isAir(),"clear arena");
            block.setType(Material.STONE,false);
        }
        var scene=field(skills,"scene");
        var registry=(NonPlayerCombatRegistry)field(scene,"registry");
        var sink=new MobCombatSink(registry,CombatClock.system());
        adapter=field(skills,"valthera");
        var arena=((Map<?,?>)field(adapter,"frontierArenas")).get(floor.getName());
        var siteArgs=new Class[]{World.class,int.class};
        var edge=floor.getBlockAt(center.x()+radius,center.y()-1,center.z()+radius);
        if(radius>=27){
            edge.setType(Material.AIR,false);
            check(call(arena,"site",siteArgs,floor,0)==null,"missing corner");
            edge.setType(Material.STONE,false);
        }
        check(call(arena,"site",siteArgs,floor,0)!=null,"flat spawn");
        var rules=Valthera.load();

        var base=forest.guardian();
        var visuals=Objects.requireNonNull(Bukkit.getServicesManager().load(ValtheraHost.Visuals.class));
        for(int n=1;n<=5;n++){
            var scaling=(Valthera.Guardian)((Optional<?>)call(rules,"partyScale",new Class[]{int.class,boolean.class},n,true)).orElseThrow();
            int hp=(int)Math.round(base.hp()*scaling.hpMultiplier());
            var spec=new Valthera.Mob(base.id(),base.tier(),base.minLevel(),base.maxLevel(),hp,base.xp(),base.goldMin(),base.goldMax(),
                    base.name(),base.defense(),base.resistance(),base.poise(),base.damage(),base.speed());
            var loc=(Location)call(arena,"site",siteArgs,floor,0);
            check(loc!=null && loc.getY()==center.y(),"location");
            var h=(Husk)call(arena,"spawn",new Class[]{Location.class,Valthera.Mob.class},loc,spec);

            var id=h.getUniqueId();
            var target=(NonPlayerTarget)call(scene,"target",new Class[]{UUID.class},id);
            check(target.kind()==TargetKind.BOSS && registry.snapshot(target).orElseThrow().hp()==hp,"binding");
            check(h.getHealth()==1024 && ValtheraHost.owns(h,base.id()),"host cap/model");
            if(n==5)for(var move:forest.style(base.id()).moves().subList(0,8)){
                getLogger().info("summitboss-cast="+number+"/"+move.clip()+" ticks="+move.duration());
                visuals.cue(h,move.clip());
            }
            var lost=sink.apply(target,290,0,false);
            check(lost.hp()==290,"damage");
            double display=(double)call(scene,"hostDisplay",new Class[]{NonPlayerTarget.class},target);
            BiConsumer<UUID,Double> observe=(u,value)->call(scene,"publishing",new Class[]{UUID.class,double.class},u,value);
            call(skills,"publishHealth",new Class[]{LivingEntity.class,UUID.class,double.class,Set.class,BiConsumer.class},
                    h,id,display,new HashSet<UUID>(),observe);
            check(h.getHealth()==display && registry.snapshot(target).orElseThrow().hp()==hp-290,"scaled hp");
            getLogger().info("summitboss-size="+number+"/"+n+" hp="+hp+" after="+(hp-290)+" body="+display+" id="+id);
            call(arena,"reset",new Class[]{});
            check(!h.isValid(),"cleanup");
        }
        call(arena,"summon",new Class[]{World.class},floor);
        var adds=(Set<?>)field(arena,"entities");
        check(adds.size()==2,"adds");
        for(var id:adds)check(ValtheraHost.owns((Husk)floor.getEntity((UUID)id),forest.reinforcement()),"foreign add");
        call(arena,"reset",new Class[]{});
        check(((Map<?,?>)field(adapter,"hosts")).isEmpty(),"cleanup");
        getLogger().info("summitboss-guardian="+number+" adds=2 model="+forest.reinforcement());
    }
    private void pulse(List<Viewer> viewers){
        call(adapter,"spawnLairs",new Class[]{World.class,List.class},w,viewers);
    }
}

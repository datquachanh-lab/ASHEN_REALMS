package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.world.valthera.GuardianTrial.*;
import com.ashenrealms.rpg.world.TowerPortal;

import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.EternalCouncil.*;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.*;
import java.util.*;
import static qa.BossHealthProbe.*;

/** Synthetic profiles. No players, service trial completions, votes on the DB worker. */
public final class ChamberProbe extends JavaPlugin {
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.chamber") && Bukkit.getIp().equals("127.0.0.1")
                        && Bukkit.getOnlinePlayers().isEmpty(),"not isolated");
                boolean warm=Boolean.getBoolean("qa.warm");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                var skills=field(core.getCombat(),"skills");
                var givers=field(field(skills,"valthera"),"givers");
                var journal=(ValtheraJournal)field(givers,"journal");
                var route=(FrontierRoute)field(givers,"route");
                var cycle=(Cycle)field(givers,"cycle");
                var season=(CouncilSeason)field(givers,"season");
                var surge=(AshenSurge)field(givers,"surge");
                check(field(skills,"recovery")!=null && season!=null && surge!=null && cycle.quorum()==2,"config");
                var ids=Files.readAllLines(Path.of("owners.txt")).stream().map(UUID::fromString).toList();
                check(new HashSet<>(ids).size()==7,"owners");
                var adapter=field(skills,"valthera");
                var rules=(Valthera)field(adapter,"rules");
                var loot=(ValtheraLoot)field(adapter,"loot");
                var worlds=TowerPortal.FLOORS.stream().map(n->Objects.requireNonNull(Bukkit.getWorld(n)).getUID()).toList();
                Bukkit.getScheduler().runTaskAsynchronously(this,()->{
                    try{

                        check(season.active(Ending.MORTAL_FREEDOM)==warm && !surge.active(),"start");
                        if(!warm){
                            var altar=new Altar(null,Ending.MORTAL_FREEDOM);
                            check(journal.council(ids.get(0),1,route,cycle,altar,true).join().winner()==null,"quorum");
                            check(season.refresh().join()==null,"early endless");
                            check(journal.council(ids.get(1),1,route,cycle,altar,true).join().winner()==Ending.MORTAL_FREEDOM,"winner");
                            call(givers,"refreshSeason",new Class<?>[0]);
                            core.getDatabaseManager().supplyAsync(c->true).join();
                        }
                        check(season.active(Ending.MORTAL_FREEDOM) && !surge.active(),"winner active");
                        if(!warm)for(int n=1;n<=7;n++){
                            UpperHunts r=switch(n){case 1->null;case 2->route.forest();case 3->route.mines();default->route.floor(n);};
                            var point=r==null?rules.arenaCenter():new Valthera.Point(r.arena().x(),r.arena().z());
                            var boss=r==null?rules.registry().get(GuardianTrial.ID):r.guardian();
                            var world=worlds.get(n-1);
                            var entries=new ArrayList<Entry>();
                            for(int i=2;i<7;i++)entries.add(new Entry(new Member(new Life(new SessionKey(ids.get(i),100+n),1,world),1,50),point));
                            var trial=EndlessTower.prepare(rules,journal,entries,r,route.forest(),route,season).join();
                            var stage=trial.stage();
                            check(stage.number()==n && stage.boss().equals(boss.id()),"native");
                            final int floor=n;
                            UUID host=Bukkit.getScheduler().callSyncMethod(this,()->
                                    physical(skills,adapter,trial,boss,rules,r,floor,world)).get();
                            var first=entries.getFirst().member();
                            var claim=new ValtheraLoot.Kill(host,first.owner(),1,boss.id(),boss.maxLevel(),50);
                            for(var e:entries)check(trial.damage(host,e.member(),1),"damage participation");
                            var wins=trial.finish(claim,first.life(),trial.team());
                            check(wins.size()==5,"participants");
                            for(var win:wins)check(loot.guardian(win).join().creditedNow(),"stage settle");
                        }
                        for(int i=2;i<7;i++)
                            check(journal.endless(ids.get(i),1,route,season).join().number()==8,"loop");
                        getLogger().info("chamber-verified warm="+warm+" participants=5 stages=7");
                        getLogger().info("chamber-finished");
                    }catch(Throwable e){fail(e);}
                });
            }catch(Throwable e){fail(e);}
        },40);
    }

    private UUID physical(Object skills,Object adapter,GuardianTrial trial,Valthera.Mob base,Valthera rules,
                          UpperHunts region,int floor,UUID world)throws Exception{
        var w=Objects.requireNonNull(Bukkit.getWorld(world));
        check(Bukkit.isPrimaryThread() && w.getWorldType()==org.bukkit.WorldType.FLAT && w.getPlayers().isEmpty(),"sandbox");
        Object arena=switch(floor){
            case 1->field(adapter,"arena");
            case 2->field(adapter,"grove");
            case 3->field(adapter,"forge");
            default->((Map<?,?>)field(adapter,"frontierArenas")).get(w.getName());
        };
        int x=region==null?(int)rules.arenaCenter().x():region.arena().x();
        int y=region==null?rules.arenaHeight():region.arena().y();
        int z=region==null?(int)rules.arenaCenter().z():region.arena().z();
        var shape=region==null?rules.clearance(base.id()):region.book().require(w.getName(),base.id()).clearance();
        int rad=shape.radius();
        int rz=region instanceof Frontier f?f.rally().z():z-8;
        List<org.bukkit.entity.Husk> group=new ArrayList<>();
        try{
            for(int bx=x-Math.max(rad,4);bx<=x+Math.max(rad,4);bx++)for(int bz=rz-4;bz<=z+rad;bz++){
                w.addPluginChunkTicket(bx>>4,bz>>4,this);
                if(floor==3)for(int dy=0;dy<4;dy++){
                    var soil=w.getBlockAt(bx,y+dy,bz);
                    check(soil.getType()==(dy==3?Material.GRASS_BLOCK:Material.DIRT),"flat soil changed");
                    soil.setType(Material.AIR,false);
                }
                var block=w.getBlockAt(bx,y-1,bz);
                if(bx==x && bz==rz){
                    check(block.getType().isAir() || block.getType().isOccluding(),"marker");
                    block.setType(Material.CRYING_OBSIDIAN,false);
                }else if(block.getType().isAir())block.setType(Material.STONE,false);
                else check(block.getType().isOccluding(),"unsafe surface "+block.getType());
            }
            for(int dx=-rad-8;dx<=rad+8;dx++)for(int dz=-rad-8;dz<=rad+8;dz++)
                w.addPluginChunkTicket((x+dx)>>4,(z+dz)>>4,this);
            if(floor==1)check(w.getBlockAt(x,y+2,z).getType()==Material.SOUL_CAMPFIRE,"original brazier");
            var top=new Location(w,x+.5,y,rz+.5);
            for(int i=-2;i<=2;i++){
                var spot=top.clone().add(i*1.4,0,0);
                check((boolean)call(arena,"inside",new Class[]{Location.class},spot),"inside");
                check(spot.getBlock().isEmpty() && spot.clone().add(0,1,0).getBlock().isEmpty(),"headroom");
                var point=new Valthera.Point(spot.getX(),spot.getZ());
                check(region instanceof Frontier f?f.atRally(point):point.distance(new Valthera.Point(x,z))<=10,"rally");
                group.add(w.spawn(spot,org.bukkit.entity.Husk.class,h->{
                    h.setAI(false);h.setGravity(false);h.setPersistent(false);h.setInvulnerable(true);
                }));
            }
            var loc=(Location)call(arena,"site",new Class[]{World.class,int.class},w,0);
            check(loc!=null && ValtheraHost.fits(loc,shape) && group.stream().allMatch(h->h.getLocation().distance(loc)>rad+.85),
                    "clearance "+floor);
            if(floor==1)check(loc.distanceSquared(new Location(w,x+.5,y,z+.5))>0,"brazier avoided");
            var mob=new Valthera.Mob(base.id(),base.tier(),base.minLevel(),base.maxLevel(),trial.hp(rules),
                    base.xp(),base.goldMin(),base.goldMax(),base.name(),base.defense(),base.resistance(),
                    region==null?420:base.poise(),base.damage(),region==null?.20:base.speed());
            var h=(org.bukkit.entity.Husk)call(arena,"spawn",new Class[]{Location.class,Valthera.Mob.class},loc,mob);
            check(h.isValid() && ValtheraHost.owns(h,base.id()),"native");
            var scene=field(skills,"scene");
            var registry=(com.ashenrealms.rpg.combat.NonPlayerCombatRegistry)field(scene,"registry");
            var target=(com.ashenrealms.rpg.combat.CombatTarget.NonPlayerTarget)call(scene,"target",new Class[]{UUID.class},h.getUniqueId());
            check(registry.snapshot(target).orElseThrow().hp()==trial.hp(rules),"logical hp");
            trial.begin(h.getUniqueId(),trial.team());
            getLogger().info("chamber-site="+floor+" world="+world+" mob="+base.id()+" encounter="+h.getUniqueId()
                    +" hp="+trial.hp(rules)+" radius="+rad+" height="+shape.height()+" block="+x+","+(y-1)+","+rz
                    +" spawn="+loc.getBlockX()+","+loc.getBlockY()+","+loc.getBlockZ());
            return h.getUniqueId();
        }finally{
            for(var h:group)h.remove();
            call(arena,"reset",new Class[]{});
            w.removePluginChunkTickets(this);
        }
    }
    void fail(Throwable e){
        getLogger().log(java.util.logging.Level.SEVERE,"chamber-failed",e);
        getLogger().info("chamber-finished");
    }
}

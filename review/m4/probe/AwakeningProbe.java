package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.Valthera.Point;
import com.ashenrealms.rpg.world.valthera.ValtheraLairs.Viewer;
import org.bukkit.*;
import org.bukkit.block.Block;
import org.bukkit.entity.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import java.nio.file.*;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.world.valthera.GuardianTrial.*;
import com.ashenrealms.rpg.world.valthera.ValtheraBehaviour.Move;
import static qa.BossHealthProbe.*;

public final class AwakeningProbe extends JavaPlugin {
    private int cursor;

    private boolean warm;
    private void fail(Throwable error){
        getLogger().log(java.util.logging.Level.SEVERE,"awakening-failed",error);
        getLogger().info("awakening-finished");
    }
    public void onEnable(){
        warm=Boolean.getBoolean("qa.warm");
        Bukkit.getScheduler().runTaskLater(this,this::next,50);
    }
    private void next(){
        try{
            check(Boolean.getBoolean("qa.awakening") && Bukkit.getOnlinePlayers().isEmpty() && Bukkit.getIp().equals("127.0.0.1"),"sandbox");
            var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
            var skills=field(core.getCombat(),"skills");
            var a=field(skills,"valthera");
            var givers=field(a,"givers");
            var journal=(ValtheraJournal)field(givers,"journal");
            var route=(FrontierRoute)field(givers,"route");
            var rules=(Valthera)field(a,"rules");
            int f=cursor/5+1,n=cursor%5+1;
            var w=Objects.requireNonNull(Bukkit.getWorld(TowerPortal.FLOORS.get(f-1)));
            var u=(UpperHunts)call(a,"upper",new Class[]{World.class},w);
            var point=f==1?rules.arenaCenter():new Valthera.Point(u.arena().x(),u.arena().z());
            var roster=Files.readAllLines(Path.of("owners.txt")).stream().limit(n).map(UUID::fromString)
                .map(uuid->new Entry(new Member(new Life(new SessionKey(uuid,101+cursor),1,w.getUID()),1,50),point)).toList();
            GuardianTrial.prepare(rules,journal,roster,u,route.forest(),route).whenComplete((trial,error)->
                Bukkit.getScheduler().runTask(this,()->{
                    try{
                        if(error!=null)throw new IllegalStateException("key "+f,error);
                        check(trial.team().size()==n && trial.scale().adds()==(n>=3),"scale");
                        exercise(f,n,core,skills,a,rules,w,u,trial);
                        if(++cursor<35){Bukkit.getScheduler().runTaskLater(this,this::next,2);return;}
                        getLogger().info("awakening-verified warm="+warm);
                        getLogger().info("awakening-finished");
                    }catch(Throwable t){fail(t);}
                }));
        }catch(Throwable t){fail(t);}
    }
    private void exercise(int f,int n,AshenRPG core,Object skills,Object a,Valthera rules,World w,UpperHunts u,GuardianTrial trial)throws Exception{
                var hosts=(Map<?,?>)field(a,"hosts");
                Object arena=switch(f){
                    case 1->field(a,"arena");
                    case 2->field(a,"grove");
                    case 3->field(a,"forge");
                    default->((Map<?,?>)field(a,"frontierArenas")).get(w.getName());
                };
                var boss=f==1?rules.registry().get(GuardianTrial.ID):u.guardian();
                var id=f==1?"valthera_fallen_militia":u.reinforcement();
                var main=f==1?rules.clearance(boss.id()):u.book().require(w.getName(),boss.id()).clearance();
                var side=f==1?rules.clearance(id):u.book().require(w.getName(),id).clearance();
                int x=f==1?(int)rules.arenaCenter().x():u.arena().x();
                int y=f==1?rules.arenaHeight():u.arena().y();
                int z=f==1?(int)rules.arenaCenter().z():u.arena().z();
                check(w.getWorldType()==WorldType.FLAT&&hosts.isEmpty(),"preset");
                int l=Math.max(16,main.radius()+side.radius()*2+10);
                var touched=new LinkedHashMap<Block,org.bukkit.block.data.BlockData>();
                try{
                    for(int dx=-l;dx<=l;dx++)for(int dz=-main.radius()-8;dz<=main.radius()+8;dz++){
                        int bx=x+dx,bz=z+dz;
                        w.addPluginChunkTicket(bx>>4,bz>>4,this);
                        for(int h=-1;h<Math.max(main.height(),side.height());h++){
                            var b=w.getBlockAt(bx,y+h,bz);
                            if(h<0?b.getType().isOccluding():b.getType().isAir())continue;
                            check(!(b.getState() instanceof org.bukkit.block.Container),"container");
                            touched.put(b,b.getBlockData());b.setType(h<0?Material.STONE:Material.AIR,false);
                        }
                    }
                    var pos=new Location(w,x+.5+(warm?4:0),y,z+.5);
                    check(ValtheraHost.fits(pos,main),"support");
                    var spec=new Valthera.Mob(boss.id(),boss.tier(),boss.minLevel(),boss.maxLevel(),trial.hp(rules),boss.xp(),
                        boss.goldMin(),boss.goldMax(),boss.name(),boss.defense(),boss.resistance(),boss.poise(),boss.damage(),boss.speed());
                    var guardian=(Husk)call(arena,"spawn",new Class[]{Location.class,Valthera.Mob.class},pos,spec);

                    var members=List.copyOf(trial.team());
                    trial.begin(guardian.getUniqueId(),members);
                    check(Math.abs(trial.damage(rules)-boss.damage()*(1+.15*(n-1)))<1e-7,"power");
                    check(trial.hp(rules)==Math.round(boss.hp()*new double[]{1,1.65,2.3,2.95,3.6}[n-1]),"hp");
                    var ctor=Class.forName(arena.getClass().getPackageName()+(f==1?".GuardianFight":".WardenFight"),
                        true,arena.getClass().getClassLoader()).getDeclaredConstructors()[0];
                    ctor.setAccessible(true);
                    Object fight=f==1?ctor.newInstance(arena,core.getCombat(),skills,guardian,trial,rules):
                        ctor.newInstance(arena,core.getCombat(),skills,guardian,trial,rules,u);
                    String clip;
                    try{
                        Move move;
                        if(f==1){
                            var clock=(FallenGuardian)field(fight,"boss");
                            clock.advance(1,.65,false);
                            move=clock.begin(2);
                            check(move.clip().equals(FallenGuardian.AWAKEN),"awaken");
                            for(int tick=1;tick<=move.duration();tick++){
                                clock.advance(tick+1,.65,false);
                                int hit=clock.impact();
                                if(hit>=0)call(fight,"release",new Class[]{Move.class,int.class,List.class},move,hit,members);
                                check(hosts.size()==(tick>=move.impact(0)&&n>=3?3:1),"first timing");
                            }
                        }else{
                            var clock=(ForestWarden)field(fight,"clock");
                            clock.advance(.65,false);
                            move=clock.start(2);
                            check(ForestWarden.awakening(move),"upper awaken");
                            for(int tick=1;tick<=move.duration();tick++){
                                int hit=clock.advance(.65,false);
                                if(hit>=0)call(fight,"impact",new Class[]{List.class,Move.class,int.class},members,move,hit);
                                check(hosts.size()==(tick>=move.impact(0)&&n>=3?3:1),"upper timing");
                            }
                        }
                        clip=move.clip();
                    }finally{call(fight,"close",new Class[]{});}
                    var places=new ArrayList<Location>();
                    for(var k:hosts.keySet()){
                        if(k.equals(guardian.getUniqueId()))continue;
                        var add=w.getEntity((UUID)k);
                        var soldier=(Valthera.Mob)field(field(hosts.get(k),"agent"),"spec");
                        check(add!=null&&add.isValid()&&id.equals(soldier.id()),"native");
                        var p=add.getLocation();
                        check(ValtheraHost.fits(p,side)&&(boolean)call(arena,"inside",new Class[]{Location.class},p),"site");
                        places.add(p);
                    }

                    if(n>=3)check(places.size()==2&&space(places.get(0),places.get(1))>2*side.radius()&&
                        places.stream().allMatch(p->space(p,pos)>main.radius()+side.radius()),"space");
                    getLogger().info("awakening-site "+f+" "+n+" "+clip+" "+trial.hp(rules)+" "+trial.damage(rules)+" "+places.size());
                }finally{
                    trial.abandon();
                    call(arena,"reset",new Class[]{});
                    touched.forEach((b,data)->b.setBlockData(data,false));
                    w.removePluginChunkTickets(this);
                }
                check(hosts.isEmpty(),"cleanup");
    }
    static int space(Location a,Location b){
        return Math.max(Math.abs(a.getBlockX()-b.getBlockX()),Math.abs(a.getBlockZ()-b.getBlockZ()));
    }
}

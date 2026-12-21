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
import com.ashenrealms.rpg.gui.HuntDirectory.Camp;
import static qa.BossHealthProbe.*;

public final class FlanksProbe extends JavaPlugin {
    private int cursor;
    public void onEnable(){
        Bukkit.getScheduler().runTaskTimer(this,task->{
            try{
                check(Boolean.getBoolean("qa.flanks")&&Bukkit.getOnlinePlayers().isEmpty()&&Bukkit.getIp().equals("127.0.0.1"),"sandbox");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                var a=field(field(core.getCombat(),"skills"),"valthera");
                var hosts=(Map<?,?>)field(a,"hosts");
                int f=++cursor;
                boolean warm=Boolean.getBoolean("qa.warm");
                var w=Objects.requireNonNull(Bukkit.getWorld(TowerPortal.FLOORS.get(f-1)));
                var rules=(Valthera)field(a,"rules");
                var u=(UpperHunts)call(a,"upper",new Class[]{World.class},w);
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
                    var guardian=(Husk)call(arena,"spawn",new Class[]{Location.class,Valthera.Mob.class},pos,boss);
                    call(arena,"summon",new Class[]{World.class},w);
                    check(hosts.size()==3,"count "+f);
                    var places=new ArrayList<Location>();
                    for(var k:hosts.keySet()){
                        if(k.equals(guardian.getUniqueId()))continue;
                        var add=w.getEntity((UUID)k);
                        var spec=(Valthera.Mob)field(field(hosts.get(k),"agent"),"spec");
                        check(add!=null&&add.isValid()&&id.equals(spec.id()),"native");
                        var p=add.getLocation();
                        check(ValtheraHost.fits(p,side)&&(boolean)call(arena,"inside",new Class[]{Location.class},p),"site");
                        places.add(p);
                    }
                    int gap=Math.min(space(places.get(0),pos),space(places.get(1),pos))-main.radius()-side.radius()-1;
                    int mutual=space(places.get(0),places.get(1))-2*side.radius()-1;
                    getLogger().info("flanks-site "+f+" "+boss.id()+" "+id+" "+main.radius()+" "+side.radius()+" "+gap+" "+mutual);
                }finally{
                    call(arena,"reset",new Class[]{});
                    touched.forEach((b,data)->b.setBlockData(data,false));
                    w.removePluginChunkTickets(this);
                }
                check(hosts.isEmpty(),"cleanup");
                if(cursor<7)return;
                getLogger().info("flanks-verified warm="+warm);
            }catch(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"flanks-failed",t);}
            task.cancel();getLogger().info("flanks-finished");
        },50,4);
    }
    static int space(Location a,Location b){
        return Math.max(Math.abs(a.getBlockX()-b.getBlockX()),Math.abs(a.getBlockZ()-b.getBlockZ()));
    }
}

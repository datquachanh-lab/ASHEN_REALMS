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

public final class ExpiryProbe extends JavaPlugin {
    @SuppressWarnings("unchecked")
    static Map<String,Camp> all(Object a,World w){
        return (Map<String,Camp>)call(a,"camps",new Class[]{World.class},w);
    }
    static Camp state(Object a,World w,String id)throws Exception{
        return (Camp)((Map<?,?>)call(a,"camps",new Class[]{World.class},w)).get(id);
    }
    static void spawn(Object a,World w,Viewer... v)throws Exception{
        call(a,"spawnLairs",new Class[]{World.class,List.class},w,List.of(v));
    }

    private record Watch(int floor,int slot,World world,String id,Viewer viewer,long start,UUID first){}
    private final List<Watch> watches=new ArrayList<>();
    private int tick;
    private UUID inspect(Object a,World w,Valthera rules,UpperHunts u,int f,HuntingAtlas.Territory area,
                         Viewer viewer,boolean allowed,boolean delay)throws Exception{
        var hosts=(Map<?,?>)field(a,"hosts");
        check(hosts.isEmpty()&&w.getWorldType()==WorldType.FLAT,"isolated flat");
        var s=(f==1?rules.lairs():u.lairs()).stream().filter(v->v.mob().equals(area.mob())).findFirst().orElseThrow();
        var touched=new LinkedHashMap<Block,org.bukkit.block.data.BlockData>();
        try{
            var shape=f==1?rules.clearance(s.mob()):u.book().require(w.getName(),s.mob()).clearance();
            int r=shape.radius();
            for(int x=s.x()-r;x<=s.x()+r;x++)for(int z=s.z()-r;z<=s.z()+r;z++){
                w.addPluginChunkTicket(x>>4,z>>4,this);
                var b=w.getBlockAt(x,s.y()-1,z);
                for(int h=0;h<shape.height();h++){
                    var above=w.getBlockAt(x,s.y()+h,z);
                    if(!above.getType().isAir()){
                        check(!above.getType().name().contains("CHEST"),"unexpected container");
                        touched.put(above,above.getBlockData());above.setType(Material.AIR,false);
                    }
                }
                touched.put(b,b.getBlockData());b.setType(Material.STONE,false);
            }
            check(ValtheraHost.fits(new Location(w,s.x()+.5,s.y(),s.z()+.5),shape),"support");

            if(delay){
                spawn(a,w);
                spawn(a,w,new Viewer(viewer.point(),viewer.y(),false));
                spawn(a,w,new Viewer(viewer.point(),viewer.y()+13,true));
                spawn(a,w,viewer,new Viewer(new Point(s.x()+.5,s.z()+.5),s.y(),false));
                check(hosts.isEmpty() && state(a,w,s.mob()).ticks()==0,"blocked observers");
                return null;
            }
            spawn(a,w,viewer);
            if(!allowed){
                check(hosts.isEmpty() && !state(a,w,s.mob()).active(),"early spawn");
                return null;
            }
            check(hosts.size()==1 && state(a,w,s.mob()).active(),"missing "+s);
            var host=hosts.values().iterator().next();
            var spec=(Valthera.Mob)field(field(host,"agent"),"spec");
            var entity=(Mob)field(host,"entity");
            check(spec.id().equals(s.mob())&&entity.isValid()&&entity.getWorld()==w,"species");
            spawn(a,w,viewer,viewer);
            check(hosts.size()==1 && hosts.containsKey(entity.getUniqueId()),"duplicate");
            call(a,"retire",new Class[]{Mob.class},entity);
            spawn(a,w,viewer);
            check(hosts.isEmpty()&&state(a,w,s.mob()).ticks()==12000,"reopen");
            return entity.getUniqueId();
        }finally{
            for(Object id:List.copyOf(hosts.keySet()))call(a,"retire",new Class[]{Mob.class},w.getEntity((UUID)id));
            touched.forEach((b,data)->b.setBlockData(data,false));
            w.removePluginChunkTickets(this);
        }
    }

    public void onEnable(){
        Bukkit.getScheduler().runTaskTimer(this,task->{
            try{
                check(Boolean.getBoolean("qa.expiry")&&Bukkit.getOnlinePlayers().isEmpty()&&Bukkit.getIp().equals("127.0.0.1"),"sandbox");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                var a=field(field(core.getCombat(),"skills"),"valthera");
                var rules=(Valthera)field(a,"rules");
                boolean warm=Boolean.getBoolean("qa.warm");
                if(tick%3==0 && tick<84){
                    int f=tick/12+1,i=(tick/3)%4;
                    var w=Objects.requireNonNull(Bukkit.getWorld(TowerPortal.FLOORS.get(f-1)));
                    var u=(UpperHunts)call(a,"upper",new Class[]{World.class},w);
                    var atlas=f==1?rules.atlas():u.atlas();
                    var area=atlas.territories().get(i);
                    var guide=(com.ashenrealms.rpg.gui.HuntDirectory)((Map<?,?>)field(a,"guides")).get(w.getName());
                    int slot=new int[]{28,29,33,34}[i];
                    String label=guide.targets().get(slot).detail().getLast();
                    var m=java.util.regex.Pattern.compile("Điểm chờ · X (-?\\d+) Y (-?\\d+) Z (-?\\d+)").matcher(label);
                    check(m.matches(),"stand");
                    var v=new Viewer(new Point(Integer.parseInt(m.group(1))+.5,Integer.parseInt(m.group(3))+.5),Integer.parseInt(m.group(2)),true);
                    var camp=state(a,w,area.mob());
                    check(camp!=null&&!camp.active()&&(warm?camp.ticks()>0:camp.ticks()==0),"initial");
                    long now=w.getGameTime();
                    var id=inspect(a,w,rules,u,f,area,v,!warm,false);
                    getLogger().info("expiry-start "+area.mob()+" "+now+" "+camp.ticks()+" "+id);
                    watches.add(new Watch(f,i,w,area.mob(),v,now,id));
                }
                if(!warm){
                    if(tick%1200==0)getLogger().info("expiry-progress "+tick);
                    for(Watch job:watches){
                        var w=job.world;
                        long elapsed=w.getGameTime()-job.start;
                        long late=job.slot%2;
                        if(elapsed<11999 || elapsed>12000+late)continue;
                        var u=(UpperHunts)call(a,"upper",new Class[]{World.class},w);
                        var area=(job.floor==1?rules.atlas():u.atlas()).territories().get(job.slot);
                        var c=state(a,w,job.id);
                        check(!c.active() && c.ticks()==Math.max(0,12000-elapsed),"countdown");
                        var next=inspect(a,w,rules,u,job.floor,area,job.viewer,elapsed>=12000,elapsed==12000 && late==1);
                        if(next!=null)check(!job.first.equals(next),"same UUID");
                        getLogger().info("expiry-edge "+job.id+" "+elapsed+" "+c.ticks()+" "+next);
                    }
                }
                if(++tick<(warm?84:12085))return;
                check(watches.size()==28,"count");
                getLogger().info("expiry-verified warm="+warm);
            }catch(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"expiry-failed",t);}
            task.cancel();getLogger().info("expiry-finished");
        },50,1);
    }
}

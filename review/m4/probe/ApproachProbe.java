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

public final class ApproachProbe extends JavaPlugin {
    private int cursor;
    private static final net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer PLAIN=
            net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer.plainText();
    // Observe only what the plugin requests from the Player API. No client, packets or player registration.
    private void walk(int f,int src,int dst,int slot,int level,String mob,Map<String,Camp> camps,World w,com.ashenrealms.rpg.gui.HuntDirectory guide,HuntingAtlas.Site start,HuntingAtlas.Site end){
        var pos=new Location(w,start.x()+.5,end.y(),start.z()+.5);
        List<String> messages=new ArrayList<>();
        List<Location> particles=new ArrayList<>();
        Player proxy=(Player)java.lang.reflect.Proxy.newProxyInstance(Player.class.getClassLoader(),new Class[]{Player.class},
            (receiver,method,args)->switch(method.getName()){
                case "getWorld"->w;
                case "getLocation"->pos.clone();
                case "sendMessage"->{messages.add(PLAIN.serialize((net.kyori.adventure.text.Component)args[0]));yield null;}
                case "spawnParticle"->{check(args[0]==Particle.END_ROD,"particle");particles.add(((Location)args[1]).clone());yield null;}
                default->throw new UnsupportedOperationException(method.getName());
            });
        var trail=guide.route(17,slot,level,pos.getX(),pos.getZ(),camps);
        check(trail!=null && trail.sameDestination(guide.route(17,slot,level,pos.getX(),pos.getZ(),camps)),"toggle");
        check(!trail.sameDestination(guide.route(18,slot,level,pos.getX(),pos.getZ(),camps)),"generation");
        check(!trail.sameDestination(guide.route(17,31,level,pos.getX(),pos.getZ())),"switch");
        check(trail.matches(guide,17)&&!trail.matches(guide,18)&&!trail.matches(null,17),"binding");
        if(src==0){
            check(guide.route(17,slot,level,pos.getX(),pos.getZ(),Map.of())==null,"unknown camp");
            trail.reportCamp(proxy,Map.of(mob,new Camp(true,0,end.y(),31)));
            check(messages.size()==1&&messages.getFirst().contains("hiện diện"),"live notice");
            trail.reportCamp(proxy,Map.of(mob,new Camp(false,201,end.y(),31)));
            check(messages.size()==2&&messages.getLast().contains("11 giây"),"cooldown notice");
            messages.clear();
        }
        int count=0,lights=0;
        while(true){
            check(++count<2000,"loop "+pos);
            particles.clear();
            boolean running=trail.advance(proxy,count*10);
            if(!running)break;
            check(messages.size()==1&&!particles.isEmpty()&&particles.size()<=8,"pulse "+pos);
            int n=particles.size();
            check(trail.advance(proxy,count*10+9)&&particles.size()==n,"throttle");
            lights+=n;
            var next=particles.get(Math.min(n,4)-1);
            check(pos.distance(next)<=2.1,"step");
            pos.setX(next.getX());pos.setZ(next.getZ());
        }
        check(messages.size()==2&&messages.getLast().startsWith("Đã đến điểm chờ X "+end.x()+" Y "+end.y()+" Z "+end.z()+".")&&particles.isEmpty(),"finish "+pos);
        check(Math.hypot(pos.getX()-end.x()-.5,pos.getZ()-end.z()-.5)<=1.5,"destination");
        getLogger().info("approach-route "+f+" "+src+" "+dst+" "+count+" "+end.x()+" "+end.y()+" "+end.z()+" "+lights);
        pos.setX(-950);pos.setZ(950);
        check(guide.route(17,slot,level,-950,950,camps)==null,"outside");
    }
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
    private void checkHost(Object a,World w,Valthera rules,UpperHunts u,boolean warm,int f,com.ashenrealms.rpg.gui.HuntDirectory guide,
         HuntingAtlas.Territory area,int slot,HuntingAtlas.Site stand,HuntingAtlas.Site city)throws Exception{
        var hosts=(Map<?,?>)field(a,"hosts");
        check(hosts.isEmpty()&&w.getWorldType()==WorldType.FLAT,"isolated flat");
        var s=(f==1?rules.lairs():u.lairs()).stream().filter(v->v.mob().equals(area.mob())).findFirst().orElseThrow();
        var viewer=new Viewer(new Point(stand.x()+.5,stand.z()+.5),stand.y(),true);
        double cx=city.x()+.5,cz=city.z()+.5;
        var original=guide.route(17,slot,1,cx,cz,all(a,w));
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
            getLogger().info("approach-pad "+s.mob()+" "+(2*r+1)+" "+shape.height());
            spawn(a,w,viewer);
            if(!warm){
                var live=all(a,w);
                check(hosts.size()==1 && live.get(s.mob()).active(),"spawn "+s);
                var host=hosts.values().iterator().next();
                var spec=(Valthera.Mob)field(field(host,"agent"),"spec");
                var entity=(Mob)field(host,"entity");
                check(spec.id().equals(s.mob())&&entity.isValid()&&entity.getWorld()==w,"species");
                check(original.sameDestination(guide.route(17,slot,1,cx,cz,live)),"live approach");
                check(guide.route(17,slot,1,stand.x()+.5,stand.z()+.5,live)==null,"inside");
                spawn(a,w,viewer);
                check(hosts.size()==1,"duplicate");
                call(a,"retire",new Class[]{Mob.class},entity);
                spawn(a,w,viewer);
            }
            var after=all(a,w);
            var state=after.get(s.mob());
            check(hosts.isEmpty()&&!state.active()&&state.ticks()>0&&state.ticks()<=12000,"lock");
            check(original.sameDestination(guide.route(17,slot,1,cx,cz,after)),"cooldown approach");
            getLogger().info("approach-host "+s.mob()+" ticks="+state.ticks()+" warm="+warm);
        }finally{
            for(Object id:List.copyOf(hosts.keySet()))call(a,"retire",new Class[]{Mob.class},w.getEntity((UUID)id));
            touched.forEach((b,data)->b.setBlockData(data,false));
            w.removePluginChunkTickets(this);
        }
    }
    public void onEnable(){
        Bukkit.getScheduler().runTaskTimer(this,task->{
            try{
                check(Boolean.getBoolean("qa.approach")&&Bukkit.getOnlinePlayers().isEmpty()&&Bukkit.getIp().equals("127.0.0.1"),"sandbox");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                var a=field(field(core.getCombat(),"skills"),"valthera");
                int f=cursor/28+1, dest=cursor%28/7,source=cursor%7;
                var w=Objects.requireNonNull(Bukkit.getWorld(TowerPortal.FLOORS.get(f-1)));
                var rules=(Valthera)field(a,"rules");
                var u=(UpperHunts)call(a,"upper",new Class[]{World.class},w);
                var atlas=f==1?rules.atlas():u.atlas();
                var guide=(com.ashenrealms.rpg.gui.HuntDirectory)((Map<?,?>)field(a,"guides")).get(w.getName());
                var start=source==0?atlas.city():atlas.waypoint(source-1).orElseThrow();
                int[] slots={28,29,33,34};
                int slot=slots[dest];
                var area=atlas.territories().get(dest);
                @SuppressWarnings("unchecked")
                var camps=(Map<String,Camp>)call(a,"camps",new Class[]{World.class},w);
                var state=camps.get(area.mob());
                boolean warm=Boolean.getBoolean("qa.warm");
                check(state!=null && !state.active() && (warm?state.ticks()>0:state.ticks()==0) && state.standOff()==31,"fresh lair");
                String label=guide.targets().get(slot).detail().getLast();
                var m=java.util.regex.Pattern.compile("Điểm chờ · X (-?\\d+) Y (-?\\d+) Z (-?\\d+)").matcher(label);
                check(m.matches(),"stand "+label);
                var end=new HuntingAtlas.Site(Integer.parseInt(m.group(1)),Integer.parseInt(m.group(2)),Integer.parseInt(m.group(3)));
                if(source==0){
                    var item=guide.create(start.x()+.5,start.z()+.5,core.getItemRegistry(),1,0,camps).getItem(slot);
                    var lines=item.lore().stream().map(PLAIN::serialize).toList();
                    check(item.getType()==Material.GOLDEN_AXE && lines.contains(label) &&
                           lines.get(lines.size()-2).contains("mốc tiếp cận") && lines.getLast().contains("  Z "),"menu "+lines);
                }
                walk(f,source,dest+1,slot,1,area.mob(),camps,w,guide,start,end);
                if(source==6)checkHost(a,w,rules,u,warm,f,guide,area,slot,end,atlas.city());
                if(++cursor<196)return;
                getLogger().info("approach-verified warm="+Boolean.getBoolean("qa.warm"));
            }catch(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"approach-failed",t);}
            task.cancel();getLogger().info("approach-finished");
        },50,1);
    }
}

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

public final class FarmProbe extends JavaPlugin {
    private int cursor;
    private static final net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer PLAIN=
            net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer.plainText();
    // Observe only what the plugin requests from the Player API. No client, packets or player registration.
    private void walk(int f,int src,int dst,int slot,int level,World w,com.ashenrealms.rpg.gui.HuntDirectory guide,HuntingAtlas.Site start,HuntingAtlas.Site end){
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
        var trail=guide.route(17,slot,level,pos.getX(),pos.getZ());
        check(trail!=null && trail.sameDestination(guide.route(17,slot,level,pos.getX(),pos.getZ())),"toggle");
        check(!trail.sameDestination(guide.route(18,slot,level,pos.getX(),pos.getZ())),"generation");
        check(!trail.sameDestination(guide.route(17,31,level,pos.getX(),pos.getZ())),"switch");
        check(trail.matches(guide,17)&&!trail.matches(guide,18)&&!trail.matches(null,17),"binding");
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
        check(messages.size()==2&&messages.getLast().startsWith("Đã đến lối vào bãi "+dst+" ·")&&particles.isEmpty(),"finish "+pos);
        check(Math.hypot(pos.getX()-end.x()-.5,pos.getZ()-end.z()-.5)<=1.5,"destination");
        getLogger().info("farm-route "+f+" "+src+" "+dst+" "+count+" "+end.x()+" "+end.z()+" "+lights);
        pos.setX(-950);pos.setZ(950);
        check(guide.route(17,slot,level,-950,950)==null,"outside");
    }
    public void onEnable(){
        Bukkit.getScheduler().runTaskTimer(this,task->{
            try{
                check(Boolean.getBoolean("qa.farm")&&Bukkit.getOnlinePlayers().isEmpty()&&Bukkit.getIp().equals("127.0.0.1"),"sandbox");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                var a=field(field(core.getCombat(),"skills"),"valthera");
                int f=cursor/36+1;
                int dest=cursor%36/6,source=cursor%6;
                if(source>dest)source++;
                var w=Objects.requireNonNull(Bukkit.getWorld(TowerPortal.FLOORS.get(f-1)));
                var rules=(Valthera)field(a,"rules");
                var u=(UpperHunts)call(a,"upper",new Class[]{World.class},w);
                var atlas=f==1?rules.atlas():u.atlas();
                var guide=(com.ashenrealms.rpg.gui.HuntDirectory)((Map<?,?>)field(a,"guides")).get(w.getName());
                var start=source==0?atlas.city():atlas.waypoint(source-1).orElseThrow();
                int[] slots={10,11,12,14,15,16};
                int level=atlas.low(dest);
                if(source==0){
                    double x=start.x()+.5,z=start.z()+.5;
                    var menu=guide.create(x,z,core.getItemRegistry(),level,0,Map.of());
                    var item=menu.getItem(slots[dest]);
                    check(item.getType()==Material.MAP && item.lore().stream().map(PLAIN::serialize).anyMatch(s->s.contains("Nhấp để dẫn tới lối vào")),"field lore");
                    var compass=menu.getItem(22);
                    check(compass.getType()==Material.COMPASS && compass.lore().stream().map(PLAIN::serialize).anyMatch(s->s.contains("Nhấp để theo ánh sáng")),"compass lore");
                    var selected=guide.route(17,22,level,x,z);
                    int pair=dest/2*2;
                    check(selected!=null && (selected.sameDestination(guide.route(17,slots[pair],level,x,z))
                         ^ selected.sameDestination(guide.route(17,slots[pair+1],level,x,z))),"level pair");
                }
                walk(f,source,dest+1,slots[dest],level,w,guide,start,atlas.gate(dest));
                if(++cursor<252)return;
                getLogger().info("farm-verified warm="+Boolean.getBoolean("qa.warm"));
            }catch(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"farm-failed",t);}
            task.cancel();getLogger().info("farm-finished");
        },50,1);
    }
}

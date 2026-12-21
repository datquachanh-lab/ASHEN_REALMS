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

public final class TrailProbe extends JavaPlugin {
    private int cursor;
    private static final net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer PLAIN=
            net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer.plainText();
    // Observe only what the plugin requests from the Player API. No client, packets or player registration.
    private void walk(int f, World w,com.ashenrealms.rpg.gui.HuntDirectory guide,HuntingAtlas.Site start,HuntingAtlas.Site end){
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
        var trail=guide.new Trail(17);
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
        check(messages.size()==2&&messages.getLast().startsWith("Đã đến")&&particles.isEmpty(),"finish "+pos);
        check(Math.hypot(pos.getX()-end.x()-.5,pos.getZ()-end.z()-.5)<=1.5,"destination");
        getLogger().info("trail-route "+f+" "+count+" "+end.x()+" "+end.y()+" "+end.z()+" "+lights);
        pos.setX(-950);pos.setZ(950);
        check(!guide.new Trail(17).advance(proxy,1)&&messages.getLast().startsWith("Về đầu")&&particles.isEmpty(),"outside");
    }
    public void onEnable(){
        Bukkit.getScheduler().runTaskTimer(this,task->{
            try{
                check(Boolean.getBoolean("qa.trail")&&Bukkit.getOnlinePlayers().isEmpty()&&Bukkit.getIp().equals("127.0.0.1"),"sandbox");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                var a=field(field(core.getCombat(),"skills"),"valthera");
                int f=cursor+1;
                var w=Objects.requireNonNull(Bukkit.getWorld(TowerPortal.FLOORS.get(cursor)));
                var rules=(Valthera)field(a,"rules");
                var u=(UpperHunts)call(a,"upper",new Class[]{World.class},w);
                var atlas=f==1?rules.atlas():u.atlas();
                var guide=(com.ashenrealms.rpg.gui.HuntDirectory)((Map<?,?>)field(a,"guides")).get(w.getName());
                var start=atlas.city();
                var arena=atlas.arena();
                var end=u instanceof Frontier frontier?frontier.rally():new HuntingAtlas.Site(arena.x(),arena.y(),arena.z()-8);
                walk(f,w,guide,start,end);
                if(++cursor<7)return;
                getLogger().info("trail-verified warm="+Boolean.getBoolean("qa.warm"));
            }catch(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"trail-failed",t);}
            task.cancel();getLogger().info("trail-finished");
        },50,4);
    }
}

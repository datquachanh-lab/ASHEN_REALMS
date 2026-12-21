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

public final class NexusReturnProbe extends JavaPlugin {
    private int cursor;
    private static final net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer PLAIN=
            net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer.plainText();
    // Observe only what the plugin requests from the Player API. No client, packets or player registration.

    public void onEnable(){Bukkit.getScheduler().runTaskLater(this,this::sample,140);}
    void sample(){
        try{
            check(Boolean.getBoolean("qa.fit") && Bukkit.getIp().equals("127.0.0.1") && Bukkit.getPort()==25755
                && Bukkit.getOnlinePlayers().isEmpty() && java.nio.file.Path.of("").toRealPath().endsWith(java.nio.file.Path.of(".runtime_sandbox","m4_summit05","server")),"sandbox");
            var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
            var a=field(field(core.getCombat(),"skills"),"valthera");
            int floor=cursor/18,i=cursor%18;
            var w=Bukkit.getWorld(TowerPortal.FLOORS.get(floor));
            var guide=(com.ashenrealms.rpg.gui.HuntDirectory)((Map<?,?>)field(a,"guides")).get(w.getName());
            var atlas=(HuntingAtlas.Floor)field(guide,"atlas");
            HuntingAtlas.Site s;
            if(i==0)s=atlas.city();
            else if(i<=6)s=atlas.gate(i-1);
            else if(i<=12)s=atlas.waypoint(i-7).orElseThrow();
            else if(i<=16){
                var map=(Map<?,?>)field(guide,"arenaRoads");
                var road=map.get(atlas.territories().get(i-13).mob());
                s=(HuntingAtlas.Site)call(field(road,"arena"),"waiting",new Class[]{});
            }else s=(HuntingAtlas.Site)call(field(guide,"guardianRoad"),"rally",new Class[]{});
            walk(w,guide,s,atlas.city());
            if(++cursor<126)Bukkit.getScheduler().runTaskLater(this,this::sample,1);
            else getLogger().info("survey-ended summit 126 returns");
        }catch(Throwable e){getLogger().log(java.util.logging.Level.SEVERE,"survey-error return "+cursor,e);}
    }
    private void walk(World w,com.ashenrealms.rpg.gui.HuntDirectory guide,HuntingAtlas.Site start,HuntingAtlas.Site end){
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

        var gate=TowerPortal.returnFor(w.getName()).origin;
        var trail=guide.toNexus(17,pos.getX(),pos.getZ());
        check(trail!=null && trail.toNexus() && trail.sameDestination(guide.toNexus(17,pos.getX(),pos.getZ()))
            && !trail.sameDestination(guide.toNexus(18,pos.getX(),pos.getZ())),"binding "+cursor);
        var path=new StringBuilder(start.x()+","+start.z());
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

            for(var q:particles)check(q.getWorld()==w && !gate.inside(w.getName(),q.getBlockX(),end.y(),q.getBlockZ()),"portal crossing");
            for(var q:particles.subList(0,Math.min(n,4))){
                pos.setX(q.getX());pos.setZ(q.getZ());
                path.append(' ').append(pos.getBlockX()).append(',').append(pos.getBlockZ());
            }
        }
        check(messages.size()==2 && messages.getFirst().contains("/ashen tower") && messages.getLast().startsWith("Đã tới trước cổng")
              && Math.hypot(pos.getX()-gate.x()-.5,pos.getZ()-gate.z()+2.5)<=1.5,"end "+cursor+" "+messages);
        getLogger().info("return-route "+cursor+" "+lights+" "+count+" "+path);
    }
}

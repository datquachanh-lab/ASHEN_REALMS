package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.*;
import org.bukkit.*;
import org.bukkit.entity.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import static qa.BossHealthProbe.*;

public final class ObjectiveProbe extends JavaPlugin {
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
            int floor=cursor/28,i=cursor%7;
            var w=Bukkit.getWorld(TowerPortal.FLOORS.get(floor));
            var guide=(com.ashenrealms.rpg.gui.HuntDirectory)((Map<?,?>)field(a,"guides")).get(w.getName());
            var atlas=(HuntingAtlas.Floor)field(guide,"atlas");
            var start=i==0?atlas.city():atlas.waypoint(i-1).orElseThrow();
            walk(w,guide,start,atlas.city());
            if(++cursor<196)Bukkit.getScheduler().runTaskLater(this,this::sample,1);
            else getLogger().info("survey-ended summit 196 objectives");
        }catch(Throwable e){getLogger().log(java.util.logging.Level.SEVERE,"survey-error objective "+cursor,e);}
    }
    private void walk(World w,com.ashenrealms.rpg.gui.HuntDirectory guide,HuntingAtlas.Site start,HuntingAtlas.Site end)throws Exception{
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
        int done=(cursor/7)%4;
        var chain=(ValtheraQuests)field(guide,"chain");
        Map<String,Integer> counts=new HashMap<>();
        for(var o:chain.objectives())if(o.step()==done+1)counts.put(o.name(),o.required());
        @SuppressWarnings("unchecked")
        var required=(Map<String,Integer>)call(chain,"materials",new Class[]{});
        var stock=required.entrySet().stream().map(e->new ValtheraJournal.Supply(e.getKey(),e.getValue(),e.getValue())).toList();
        var v=new ValtheraJournal.Visit(done,null,counts,0,0,50,50,false,false,false,false,false,stock,null,
                done==2?ValtheraJournal.ForgeCheck.READY:ValtheraJournal.ForgeCheck.UNCHECKED);
        var hint=guide.objective(v,pos.getX(),pos.getZ(),Map.of(),null);
        int slot=new int[]{38,38,39,41}[done];
        check(hint.slot()==slot,"objective "+cursor+" "+hint);
        var trail=guide.route(17,slot,50,pos.getX(),pos.getZ());
        check(trail!=null && !trail.toNexus() && !trail.matches(guide,18)
                && hint.lines().stream().anyMatch(l->l.contains(trail.destination())),"binding "+cursor+" "+hint);
        var npc=(HuntingAtlas.Site)field(((Map<?,?>)field(guide,"services")).get(slot),"end");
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
        check(messages.size()==2 && messages.getLast().startsWith("Đã tới vị trí "+trail.destination())
                && Math.hypot(pos.getX()-npc.x()-.5,pos.getZ()-npc.z()-.5)<=1.5,"end "+cursor+" "+messages);
        getLogger().info("objective-route "+cursor+" "+lights+" "+count+" "+npc.x()+" "+npc.z()+" "+path);
    }
}

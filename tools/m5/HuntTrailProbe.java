package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.*;
import org.bukkit.*;
import org.bukkit.entity.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import static qa.BossHealthProbe.*;

public final class HuntTrailProbe extends JavaPlugin {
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
            walk(w,guide,atlas,i);
            if(++cursor<126)Bukkit.getScheduler().runTaskLater(this,this::sample,1);
            else getLogger().info("survey-ended summit 126 hunts");
        }catch(Throwable e){getLogger().log(java.util.logging.Level.SEVERE,"survey-error hunt "+cursor,e);}
    }
    private void walk(World w,com.ashenrealms.rpg.gui.HuntDirectory guide,HuntingAtlas.Floor atlas,int index)throws Exception{
        var start=atlas.city();
        int[] slots={10,11,12,14,15,16};
        boolean guardian=index>=16,endless=index==17;
        var camps=new HashMap<String,com.ashenrealms.rpg.gui.HuntDirectory.Camp>();
        int level=atlas.low(2*(index%3)),slot;
        var chain=(ValtheraQuests)field(guide,"chain");
        if(index<6)slot=slots[index];
        else{
            int done=index<9?1:guardian?4:3;
            var counts=new HashMap<String,Integer>();
            for(var o:chain.objectives())if(o.step()==done+1)counts.put(o.name(),index>=12 && o.name().equals("elite")?o.required():0);
            if(index>=12 && !guardian){
                var t=atlas.territories().get(index-12);
                camps.put(t.mob(),new com.ashenrealms.rpg.gui.HuntDirectory.Camp(false,0,t.center().y(),31));
            }
            var visit=new ValtheraJournal.Visit(done,null,counts,0,0,level,50,false);
            var hint=guide.objective(visit,start.x()+.5,start.z()+.5,camps,null);
            slot=hint.slot();
            if(guardian)check(slot==31,"guardian");
            else if(index>=12)check(slot==new int[]{28,29,33,34}[index-12],"arena "+hint);
            else{
                var zone=(HuntingAtlas.Zone)guide.targets().get(slot).region();
                var species=chain.objectives().get(index<9?0:1).species();
                check(index<9?!Collections.disjoint(zone.normal(),species):species.contains(zone.elite()),"species");
                int n=atlas.zones().indexOf(zone);
                check(hint.lines().getLast().contains("Bãi "+(n+1)+" ·"),"field "+hint);
            }
        }
        HuntingAtlas.Site end;
        if(guardian)end=(HuntingAtlas.Site)call(field(guide,"guardianRoad"),"rally",new Class[]{});
        else if(index>=12){
            var road=((Map<?,?>)field(guide,"arenaRoads")).get(atlas.territories().get(index-12).mob());
            end=(HuntingAtlas.Site)call(field(road,"arena"),"waiting",new Class[]{});
        }else end=atlas.gate(atlas.zones().indexOf(guide.targets().get(slot).region()));
        int[] padHints={0};

        var pos=new Location(w,start.x()+.5,end.y(),start.z()+.5);
        List<String> messages=new ArrayList<>();
        List<Location> particles=new ArrayList<>();
        Player proxy=(Player)java.lang.reflect.Proxy.newProxyInstance(Player.class.getClassLoader(),new Class[]{Player.class},
            (receiver,method,args)->switch(method.getName()){
                case "getWorld"->w;
                case "getLocation"->pos.clone();
                case "sendMessage"->{messages.add(PLAIN.serialize((net.kyori.adventure.text.Component)args[0]));yield null;}
                case "sendActionBar"->null;
                case "spawnParticle"->{if(args[1] instanceof Double){padHints[0]++;yield null;}check(args[0]==Particle.END_ROD,"particle");particles.add(((Location)args[1]).clone());yield null;}
                default->throw new UnsupportedOperationException(method.getName());
            });

        var gate=TowerPortal.returnFor(w.getName()).origin;
        var trail=guide.route(17,slot,level,pos.getX(),pos.getZ(),camps);
        check(trail!=null && !trail.toNexus() && !trail.matches(guide,18),"binding "+cursor);
        var path=new StringBuilder(start.x()+","+start.z());
        int count=0,lights=0;
        while(true){
            check(++count<2000,"loop "+pos);
            particles.clear();
            boolean running=trail.advance(proxy,count*10,List::of,endless);
            if(!running)break;
            check(messages.size()==1&&!particles.isEmpty()&&particles.size()<=8,"pulse "+pos);
            int n=particles.size();
            check(trail.advance(proxy,count*10+9,List::of,endless)&&particles.size()==n,"throttle");
            lights+=n;

            for(var q:particles)check(q.getWorld()==w && !gate.inside(w.getName(),q.getBlockX(),gate.y(),q.getBlockZ()),"portal crossing");
            for(var q:particles.subList(0,Math.min(n,4))){
                pos.setX(q.getX());pos.setZ(q.getZ());
                path.append(' ').append(pos.getBlockX()).append(',').append(pos.getBlockZ());
            }
        }
        check(messages.size()==2 && messages.getLast().startsWith("Đã đến"),"end "+cursor+" "+messages);
        if(guardian){
            int offset=Math.abs(pos.getBlockX()-end.x());
            check(pos.getBlockZ()==end.z() && offset<=2 && (offset==0)==endless,"pad "+cursor);
        }else check(Math.hypot(pos.getX()-end.x()-.5,pos.getZ()-end.z()-.5)<=1.5,"arrival "+cursor);
        getLogger().info("hunt-trail "+cursor+" "+lights+" "+count+" "+slot+" "+end.x()+" "+end.z()+" "+padHints[0]+" "+path);
    }
}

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

public final class BeaconProbe extends JavaPlugin {
    private int cursor;
    private static final net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer PLAIN=
            net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer.plainText();
    // Observe only what the plugin requests from the Player API. No client, packets or player registration.
    private HuntingAtlas.Site inspect(AshenRPG core,World w,com.ashenrealms.rpg.gui.HuntDirectory guide,
                                      double x,double z,boolean off){
        String line=guide.guardianHint(x,z);
        var item=guide.create(x,z,core.getItemRegistry(),1,0,Map.of()).getItem(31);
        check(item.getType()==Material.NETHER_STAR && item.getItemMeta().lore().stream().map(PLAIN::serialize).toList().contains(line),"star");
        int slot=31;
        Map<String,Camp> camps=Map.of();
        List<String> messages=new ArrayList<>();
        List<Location> particles=new ArrayList<>();
        Player proxy=(Player)java.lang.reflect.Proxy.newProxyInstance(Player.class.getClassLoader(),new Class[]{Player.class},
            (receiver,method,args)->switch(method.getName()){
                case "getWorld"->w;
                case "getEyeLocation"->new Location(w,x,91,z);
                case "sendMessage"->{messages.add(PLAIN.serialize((net.kyori.adventure.text.Component)args[0]));yield null;}
                case "spawnParticle"->{check(args[0]==Particle.END_ROD,"particle");particles.add(((Location)args[1]).clone());yield null;}
                default->throw new UnsupportedOperationException(method.getName());
            });
        guide.point(proxy,slot,1,camps);
        check(messages.size()==1&&messages.getFirst().endsWith(line),"message");
        if(off){
            check(line.startsWith("Về đầu đường")&&particles.isEmpty(),"unmarked");
            return null;
        }
        var m=java.util.regex.Pattern.compile("X (-?[0-9]+)  Z (-?[0-9]+)").matcher(line);
        check(m.find(),"bearing");
        double dx=Integer.parseInt(m.group(1))+.5-x,dz=Integer.parseInt(m.group(2))+.5-z,d=Math.hypot(dx,dz);
        check(particles.size()==(d<1?0:(int)Math.min(24,d*2)),"count");
        for(int n=1;n<=particles.size();n++){
            var at=particles.get(n-1);
            check(Math.abs(at.getX()-x-.5*n*dx/d)<1e-6&&Math.abs(at.getZ()-z-.5*n*dz/d)<1e-6,"direction");
        }

        return new HuntingAtlas.Site(Integer.parseInt(m.group(1)),0,Integer.parseInt(m.group(2)));
    }
    public void onEnable(){
        Bukkit.getScheduler().runTaskTimer(this,task->{
            try{
                check(Boolean.getBoolean("qa.beacon")&&Bukkit.getOnlinePlayers().isEmpty()&&Bukkit.getIp().equals("127.0.0.1"),"sandbox");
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
                inspect(core,w,guide,-950,950,true);
                var pos=start;
                Set<HuntingAtlas.Site> seen=new LinkedHashSet<>();
                while(seen.add(pos)){
                    check(seen.size()<=70,"route overflow");
                    var next=inspect(core,w,guide,pos.x()+.5,pos.z()+.5,false);
                    getLogger().info("beacon-hop "+f+" "+pos.x()+" "+pos.z()+" "+next.x()+" "+next.z());
                    if(next.equals(pos))break;
                    check(!seen.contains(next),"route loop");
                    pos=next;
                }
                var hint=guide.guardianHint(pos.x()+.5,pos.z()+.5);
                check(pos.x()==end.x()&&pos.z()==end.z()&&hint.contains("Điểm đăng ký")&&hint.endsWith("Y "+end.y()),"end "+hint);
                getLogger().info("beacon-route "+f+" "+seen.size()+" "+end.x()+" "+end.y()+" "+end.z());
                if(++cursor<7)return;
                getLogger().info("beacon-verified warm="+Boolean.getBoolean("qa.warm"));
            }catch(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"beacon-failed",t);}
            task.cancel();getLogger().info("beacon-finished");
        },50,4);
    }
}

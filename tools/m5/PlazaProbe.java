package qa;

import com.ashenrealms.rpg.gui.NexusWalk;
import com.ashenrealms.rpg.gui.TowerDirectory.Gate;
import com.ashenrealms.rpg.world.TowerPortal;
import org.bukkit.*;
import org.bukkit.entity.Player;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import static qa.BossHealthProbe.check;

public final class PlazaProbe extends JavaPlugin {
    private int cursor;
    public void onEnable(){Bukkit.getScheduler().runTaskLater(this,this::sample,140);}
    void sample(){
        try{
            check(Boolean.getBoolean("qa.fit") && Bukkit.getIp().equals("127.0.0.1") && Bukkit.getPort()==25755
                && Bukkit.getOnlinePlayers().isEmpty() && java.nio.file.Path.of("").toRealPath().endsWith(java.nio.file.Path.of(".runtime_sandbox","m4_summit05","server")),"sandbox");
            boolean back=cursor>=16;
            var walk=back?NexusWalk.fromFinale(19,0):new NexusWalk(Gate.values()[cursor/2],19,0);
            var a=walk.route.origin;
            World w=Objects.requireNonNull(Bukkit.getWorld(a.world()));
            int x=back?((cursor-16)%3-1)*8:0;
            int z=back?((cursor-16)/3-1)*8:cursor%2*44;
            Location pos=new Location(w,x+.5,100,z+.5);
            List<Location> lights=new ArrayList<>();
            List<String> messages=new ArrayList<>();
            Player p=(Player)java.lang.reflect.Proxy.newProxyInstance(Player.class.getClassLoader(),new Class[]{Player.class},
                (receiver,method,args)->switch(method.getName()){
                    case "getWorld"->pos.getWorld();
                    case "getLocation"->pos.clone();
                    case "sendMessage"->{messages.add((String)args[0]);yield null;}
                    case "spawnParticle"->{check(args[0]==Particle.END_ROD,"particle");lights.add(((Location)args[1]).clone());yield null;}
                    default->throw new UnsupportedOperationException(method.getName());
                });
            int tick=0,n=0;
            while(walk.advance(p,tick)){
                check(!lights.isEmpty() && lights.size()<=12 && tick<5000,"pulse");
                for(Location pt:lights){
                    int i=pt.getBlockX(),k=pt.getBlockZ();
                    check(pt.getWorld()==w && w.loadChunk(i>>4,k>>4,false),"missing");
                    check(w.getBlockAt(i,99,k).getType().isSolid() && w.getBlockAt(i,100,k).isEmpty()
                        && w.getBlockAt(i,101,k).isEmpty(),"blocked "+i+" "+k);
                    check(TowerPortal.route(w.getName(),i,100,k)==null,"crossing");
                }
                Location step=lights.get(Math.min(3,lights.size()-1));
                pos.setX(step.getX());pos.setZ(step.getZ());
                n+=lights.size();lights.clear();tick+=10;
            }
            check(messages.size()==1 && messages.getFirst().contains(a.z()>0?"Nam":"Bắc") && pos.getBlockX()==a.x()
                && pos.getBlockZ()==a.z()-3*Integer.signum(a.z()),"finish "+pos+" "+messages);
            pos.setWorld(Bukkit.getWorld(back?TowerPortal.HUB:TowerPortal.FINALE));
            check(!walk.advance(p,tick+10)&&messages.size()==1&&lights.isEmpty(),"world changed");
            getLogger().info("plaza-ok "+cursor+" "+walk.route+" "+x+" "+z+" "+n+" "+tick);
            if(++cursor<25)Bukkit.getScheduler().runTaskLater(this,this::sample,1);
            else getLogger().info("survey-ended summit 25 plaza");
        }catch(Throwable e){getLogger().log(java.util.logging.Level.SEVERE,"survey-error plaza "+cursor,e);}
    }
}

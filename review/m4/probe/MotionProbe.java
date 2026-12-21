package qa;

import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.ValtheraHost;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import java.nio.file.*;
import static qa.BossHealthProbe.*;

/** Tests tracker acceptance, not perceived motion or natural combat sequencing. */
public final class MotionProbe extends JavaPlugin {
    private final Queue<String> lines=new ArrayDeque<>();
    private final Set<String> seen=new HashSet<>();
    private TowerBestiary book;
    private ValtheraHost.Visuals visuals;
    private int clips;
    public void onEnable(){Bukkit.getScheduler().runTaskLater(this,this::next,50);}
    private void next(){
        try{
            check(Boolean.getBoolean("qa.motion") && Boolean.getBoolean("valthera.visual.trace")
                && Bukkit.getOnlinePlayers().isEmpty() && Bukkit.getIp().equals("127.0.0.1"),"sandbox");
            if(book==null){
                book=TowerBestiary.load();
                visuals=Objects.requireNonNull(Bukkit.getServicesManager().load(ValtheraHost.Visuals.class));
                lines.addAll(Files.readAllLines(Path.of("motion.txt")));
                check(lines.size()==161,"roster");
                for(String floor:TowerPortal.FLOORS)Bukkit.getWorld(floor).addPluginChunkTicket(0,0,this);
            }
            if(lines.isEmpty()){
                check(seen.size()==161 && clips==1463,"counts");
                getLogger().info("motion-verified warm="+Boolean.getBoolean("qa.warm")+" models="+seen.size()+" requests="+clips);
                done();
                return;
            }
            String[] row=lines.remove().split(" ");
            String id=row[0];
            World w=Bukkit.getWorld(MobModels.nativeWorld(id).orElseThrow());
            check(seen.add(id)&&MobModels.matches(w.getName(),id,Path.of("plugins/BetterModel/models",id+".bbmodel")),id);
            var mob=book.require(w.getName(),id).mob();
            var h=ValtheraHost.spawnNative(Bukkit.getPluginManager().getPlugin("AshenRPG"),
                    new Location(w,8.5,165,8.5),book,id,mob.minLevel());
            try{
                var binding=((Map<?,?>)field(visuals,"tracked")).get(h.getUniqueId());
                check(h.isValid()&&ValtheraHost.owns(h,id)&&binding!=null&&field(binding,"tracker")!=null,id);
                getLogger().info("motion-host "+h.getUniqueId()+" "+id);
                for(int i=1;i<row.length;i++){visuals.cue(h,row[i]);clips++;}
            }finally{h.remove();}
            Bukkit.getScheduler().runTaskLater(this,this::next,1);
        }catch(Throwable t){t.printStackTrace();done();}
    }
    private void done(){
        for(String floor:TowerPortal.FLOORS)Bukkit.getWorld(floor).removePluginChunkTicket(0,0,this);
        getLogger().info("motion-finished");
    }
}

package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.combat.CombatTarget.NonPlayerTarget;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.Valthera.Point;
import com.ashenrealms.rpg.world.valthera.ValtheraLairs.Viewer;
import org.bukkit.*;
import org.bukkit.entity.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import static qa.BossHealthProbe.*;

/** Synthetic viewer positions. All map blocks, spawning, host registry and zone checks are real. */
public final class ZoneProbe extends JavaPlugin {
    private World w;
    private Object adapter;
    private Map<UUID,?> live;
    private final List<Viewer> viewers=new ArrayList<>();
    private void pulse(List<Viewer> points){
        call(adapter,"spawnHunts",new Class[]{World.class,List.class},w,points);
    }
    @Override public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try {run();}
            catch(Throwable err){getLogger().log(java.util.logging.Level.SEVERE,"zone-failed",err);}
            finally{
                if(w!=null)w.removePluginChunkTickets(this);
                getLogger().info("zone-finished");
            }
        },50);
    }
    @SuppressWarnings("unchecked") private void run() throws Exception {
        w=Objects.requireNonNull(Bukkit.getWorld("floor_01_valthera"));
        check("127.0.0.1".equals(Bukkit.getIp()) && Bukkit.getOnlinePlayers().isEmpty()
                && w.getWorldType()==WorldType.FLAT && w.getDifficulty()==Difficulty.NORMAL
                && Boolean.getBoolean("qa.zone"),"isolated");

        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        Object skills=field(core.getCombat(),"skills");
        adapter=field(skills,"valthera");
        var rules=Valthera.load();
        live=(Map<UUID,?>)field(adapter,"hosts");
        check(live.isEmpty(),"initial");
        for(var point:List.of(new Point(-10,10),new Point(-150,155),new Point(95,-445),new Point(350,130))){
            for(int x=((int)point.x()-49)>>4;x<=((int)point.x()+49)>>4;x++)
                for(int z=((int)point.z()-49)>>4;z<=((int)point.z()+49)>>4;z++)
                    w.addPluginChunkTicket(x,z,this);
            var zone=rules.hunt(point);
            pulse(List.of());
            pulse(List.of(new Viewer(point,66,false)));
            check(live.isEmpty(),"absent or ineligible");
            var group=Collections.nCopies(12,new Viewer(point,66,true));
            for(int n=0;n<32;n++){
                int before=live.size();
                pulse(group);
                check(live.size()<=before+1 && live.size()<=6,"shared cap");
                if(live.size()==6)break;
            }
            if(zone==Valthera.Hunt.OUTSIDE)check(live.isEmpty(),"outside");
            else check(!live.isEmpty(),"empty "+zone);
            var ids=Set.copyOf(live.keySet());
            pulse(List.of());
            check(ids.equals(live.keySet()),"continued after departure");
            for(var id:ids){
                var h=(Husk)w.getEntity(id);
                check(h!=null && h.isValid(),"entity");
                Point at=new Point(h.getX(),h.getZ());
                int lv=(Integer)field(live.get(id),"level");
                check(rules.hunt(at)==zone && point.distance(at)>=18 && point.distance(at)<=44,"leak");
                if(zone==Valthera.Hunt.HIGHLANDS)check(lv>=5 && lv<=8,"level");
                getLogger().info("zone-mob="+zone+" id="+id+" xyz="+h.getX()+","+h.getY()+","+h.getZ()+" name="+h.getName());
                call(adapter,"retire",new Class[]{Mob.class},h);
            }
            check(live.isEmpty(),"cleanup");
            getLogger().info("zone-area="+zone+" count="+ids.size());
        }
        getLogger().info("zone-verified=4");
    }
}

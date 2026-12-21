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
public final class ForestSample extends JavaPlugin {
    private World w;
    private Object adapter;
    private Map<UUID,?> live;
    private final List<Viewer> viewers=new ArrayList<>();
    private void pulse(List<Viewer> points){
        call(adapter,"spawnHunts",new Class[]{World.class,List.class},w,points);
    }

    private Sylvaris rules;
    private final List<Point> points=List.of(new Point(230,-220),new Point(230,220),new Point(-230,-220),new Point(-230,220),new Point(-230,-600),new Point(220,-590));
    private int batch;
    private boolean done;
    @Override public void onEnable(){
        Bukkit.getScheduler().runTaskTimer(this,()->{
            if(done)return;
            try{
                if(batch==0)run();
                sample();
                if(++batch==240)finish();
            }catch(Throwable err){
                getLogger().log(java.util.logging.Level.SEVERE,"fsample-failed",err);
                finish();
            }
        },50,2);
    }
    private void finish(){
        done=true;
        if(w!=null)w.removePluginChunkTickets(this);
        getLogger().info("fsample-finished batches="+batch);
    }
    @SuppressWarnings("unchecked") private void run() throws Exception {
        check(Boolean.getBoolean("qa.fsample") && Bukkit.getIp().equals("127.0.0.1") &&
                new java.io.File("floor_02_sylvaris/level.dat").isFile(),"sandbox only");
        w=Bukkit.createWorld(new WorldCreator("floor_02_sylvaris").type(WorldType.FLAT).generateStructures(false));
        check("127.0.0.1".equals(Bukkit.getIp()) && Bukkit.getOnlinePlayers().isEmpty()
                && w.getWorldType()==WorldType.FLAT && w.getDifficulty()==Difficulty.NORMAL
                && Boolean.getBoolean("qa.fsample"),"isolated");

        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        Object skills=field(core.getCombat(),"skills");
        adapter=field(skills,"valthera");
        rules=(Sylvaris)field(adapter,"forest");
        live=(Map<UUID,?>)field(adapter,"hosts");
        check(live.isEmpty(),"initial");


    }
    private void sample() throws Exception {
        check(Bukkit.getOnlinePlayers().isEmpty() && live.isEmpty(),"isolated");
        int index=batch/40;
        var point=points.get(index);
        if(batch%40==0) {
            for(int x=((int)point.x()-49)>>4;x<=((int)point.x()+49)>>4;x++)
                for(int z=((int)point.z()-49)>>4;z<=((int)point.z()+49)>>4;z++)
                    w.addPluginChunkTicket(x,z,this);

        }
        var zone=rules.zone(point);
        var group=List.of(new Viewer(point,66,true));
        for(int i=0;i<60 && live.size()<6;i++)pulse(group);
        int normal=0,elite=0;
        for(var id:Set.copyOf(live.keySet())){
            var h=(Husk)w.getEntity(id);
            var host=live.get(id);
            var spec=(Valthera.Mob)field(field(host,"agent"),"spec");
            check(h!=null && h.isValid() && rules.zone(new Point(h.getX(),h.getZ()))==zone,"site");
            var visuals=Bukkit.getServicesManager().load(ValtheraHost.Visuals.class);
            var binding=((Map<?,?>)field(visuals,"tracked")).get(id);
            check(binding!=null && field(binding,"tracker")!=null && spec.id().equals(field(binding,"model")),"model");
            check(ValtheraHost.owns(h,spec.id()) && spec.id().startsWith("sylvaris_"),"foreign");
            getLogger().info("fsample-host="+batch+" uuid="+id+" model="+spec.id()+" level="+field(host,"level"));
            if(zone.normal().contains(spec.id()))normal++;
            else{
                check(zone.elite().equals(spec.id()),"foreign species");
                elite++;
                getLogger().info("fsample-elite="+index+" batch="+batch+" id="+id+" species="+spec.id()+" level="+field(host,"level"));
            }
        }
        check(normal+elite<=6 && normal+elite>0,"cap");
        getLogger().info("fsample-zone="+index+" batch="+batch+" normal="+normal+" elite="+elite);
        for(var id:Set.copyOf(live.keySet()))call(adapter,"retire",new Class[]{Mob.class},w.getEntity(id));
        if(batch%40==39)w.removePluginChunkTickets(this);
    }
}

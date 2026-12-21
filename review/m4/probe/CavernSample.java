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
public final class CavernSample extends JavaPlugin {
    private World w;
    private Object adapter;
    private Map<UUID,?> live;
    private final List<Viewer> viewers=new ArrayList<>();
    private void pulse(List<Viewer> points){
        call(adapter,"spawnHunts",new Class[]{World.class,List.class},w,points);
    }

    private Khazrund rules;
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
                getLogger().log(java.util.logging.Level.SEVERE,"cavern-failed",err);
                finish();
            }
        },50,2);
    }
    private void finish(){
        done=true;
        if(w!=null)w.removePluginChunkTickets(this);
        if(batch!=240){getLogger().info("cavern-finished batches="+batch);return;}
        try{settle();}catch(Exception e){getLogger().log(java.util.logging.Level.SEVERE,"cavern-failed",e);getLogger().info("cavern-finished");}
    }
    private void settle() throws Exception {
        var owner=UUID.fromString(java.nio.file.Files.readString(java.nio.file.Path.of("owner.txt")).trim());
        var loot=(ValtheraLoot)field(adapter,"loot");
        Bukkit.getScheduler().runTaskAsynchronously(this,()->{
            try{
                var kill=new ValtheraLoot.Kill(UUID.randomUUID(),owner,1,"khazdrumm_clockwork_valkyrie",19,16);
                var first=loot.settle(kill).join();
                var replay=loot.settle(kill).join();
                check(first.creditedNow() && first.gold()>0 && first.xp()>0 && !replay.creditedNow()
                        && first.receipt().equals(replay.receipt()) && first.materials().equals(replay.materials()),"receipt");
                getLogger().info("cavern-reward="+first);
                getLogger().info("cavern-verified");
            }catch(Throwable err){getLogger().log(java.util.logging.Level.SEVERE,"cavern-failed",err);}
            finally{getLogger().info("cavern-finished batches="+batch+"");}
        });
    }
    @SuppressWarnings("unchecked") private void run() throws Exception {
        check(Boolean.getBoolean("qa.cavern") && Bukkit.getIp().equals("127.0.0.1") &&
                new java.io.File("floor_03_khaz_drumm/level.dat").isFile(),"sandbox only");
        w=Bukkit.createWorld(new WorldCreator("floor_03_khaz_drumm").type(WorldType.FLAT).generateStructures(false));
        check("127.0.0.1".equals(Bukkit.getIp()) && Bukkit.getOnlinePlayers().isEmpty()
                && w.getWorldType()==WorldType.FLAT && w.getDifficulty()==Difficulty.NORMAL
                && Boolean.getBoolean("qa.cavern"),"isolated");

        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        Object skills=field(core.getCombat(),"skills");
        adapter=field(skills,"valthera");
        rules=(Khazrund)field(adapter,"mines");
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
            for(int x=(int)point.x()-48;x<=(int)point.x()+48;x++)
                for(int z=(int)point.z()-48;z<=(int)point.z()+48;z++){
                    var roof=w.getBlockAt(x,80,z);
                    check(roof.getType().isAir(),"empty test ceiling");
                    roof.setType(Material.STONE,false);
                }

        }
        var zone=rules.zone(point);
        var group=List.of(new Viewer(point,66,true));
        if(batch%40==0){
            check(zone!=null,"active district");
            for(int i=0;i<15;i++)pulse(List.of(new Viewer(point,66,false)));
            check(live.isEmpty(),"unverified actor");
        }
        for(int i=0;i<60 && live.size()<6;i++)pulse(group);
        int normal=0,elite=0;
        for(var id:Set.copyOf(live.keySet())){
            var h=(Husk)w.getEntity(id);
            var host=live.get(id);
            var spec=(Valthera.Mob)field(field(host,"agent"),"spec");
            check(h!=null && h.isValid() && h.getY()==66 && w.getHighestBlockYAt(h.getLocation())==80 && rules.zone(new Point(h.getX(),h.getZ()))==zone,"site");
            var visuals=Bukkit.getServicesManager().load(ValtheraHost.Visuals.class);
            var binding=((Map<?,?>)field(visuals,"tracked")).get(id);
            check(binding!=null && field(binding,"tracker")!=null && spec.id().equals(field(binding,"model")),"model");
            check(ValtheraHost.owns(h,spec.id()) && spec.id().startsWith("khazdrumm_"),"foreign");
            getLogger().info("cavern-host="+batch+" uuid="+id+" feet="+h.getLocation().getBlockY()+" roof="+w.getHighestBlockYAt(h.getLocation())+" model="+spec.id()+" level="+field(host,"level"));
            if(zone.normal().contains(spec.id()))normal++;
            else{
                check(zone.elite().equals(spec.id()),"foreign species");
                elite++;
                getLogger().info("cavern-elite="+index+" batch="+batch+" id="+id+" species="+spec.id()+" level="+field(host,"level"));
            }
        }
        check(normal+elite<=6 && normal+elite>0,"cap");
        getLogger().info("cavern-zone="+index+" batch="+batch+" normal="+normal+" elite="+elite);
        for(var id:Set.copyOf(live.keySet()))call(adapter,"retire",new Class[]{Mob.class},w.getEntity(id));
        if(batch%40==39)w.removePluginChunkTickets(this);
    }
}

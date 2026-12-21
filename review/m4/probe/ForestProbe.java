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
public final class ForestProbe extends JavaPlugin {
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
            catch(Throwable err){getLogger().info("forest-finished");getLogger().log(java.util.logging.Level.SEVERE,"forest-failed",err);}
            finally{
                if(w!=null)w.removePluginChunkTickets(this);
            }
        },50);
    }
    @SuppressWarnings("unchecked") private void run() throws Exception {
        check(Boolean.getBoolean("qa.forest") && Bukkit.getIp().equals("127.0.0.1") &&
                new java.io.File("floor_02_sylvaris/level.dat").isFile(),"sandbox only");
        w=Bukkit.createWorld(new WorldCreator("floor_02_sylvaris").type(WorldType.FLAT).generateStructures(false));
        check("127.0.0.1".equals(Bukkit.getIp()) && Bukkit.getOnlinePlayers().isEmpty()
                && w.getWorldType()==WorldType.FLAT && w.getDifficulty()==Difficulty.NORMAL
                && Boolean.getBoolean("qa.forest"),"isolated");

        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        Object skills=field(core.getCombat(),"skills");
        adapter=field(skills,"valthera");
        var rules=(Sylvaris)field(adapter,"forest");
        live=(Map<UUID,?>)field(adapter,"hosts");
        check(live.isEmpty(),"initial");

        var atlas=com.ashenrealms.rpg.world.HuntingAtlas.load().get(2);
        int index=0;
        for(var point:List.of(new Point(230,-220),new Point(230,220),new Point(-230,-220),new Point(-230,220),new Point(-230,-600),new Point(220,-590),new Point(0,0),new Point(0,850),new Point(-420,-620),new Point(380,-650),new Point(-640,120),new Point(640,140))){
            for(int x=((int)point.x()-49)>>4;x<=((int)point.x()+49)>>4;x++)
                for(int z=((int)point.z()-49)>>4;z<=((int)point.z()+49)>>4;z++)
                    w.addPluginChunkTicket(x,z,this);
            var zone=rules.zone(point);
            check(index>=6 ? zone==null : atlas.zones().get(index).equals(zone),"map index "+index);
            pulse(List.of());
            pulse(List.of(new Viewer(point,66,false)));
            check(live.isEmpty(),"absent or ineligible");
            pulse(List.of(new Viewer(point,130,true)));
            check(live.isEmpty(),"different elevation");
            var group=Collections.nCopies(12,new Viewer(point,66,true));
            for(int n=0;n<150;n++){
                int before=live.size();
                pulse(group);
                check(live.size()<=before+1 && live.size()<=6,"shared cap");
                if(live.size()==6)break;
            }
            if(zone==null)check(live.isEmpty(),"outside");
            else check(!live.isEmpty(),"empty "+zone);
            var ids=Set.copyOf(live.keySet());
            pulse(List.of());
            check(ids.equals(live.keySet()),"continued after departure");
            for(var id:ids){
                var h=(Husk)w.getEntity(id);
                check(h!=null && h.isValid(),"entity");
                Point at=new Point(h.getX(),h.getZ());
                var host=live.get(id);
                int lv=(Integer)field(host,"level");
                var spec=(Valthera.Mob)field(field(host,"agent"),"spec");
                check(rules.zone(at)==zone && point.distance(at)>=18 && point.distance(at)<=44,"leak");
                check(zone.normal().contains(spec.id()) || zone.elite().equals(spec.id()),"roster");
                check(lv>=(index<2?9:index<4?11:13) && lv<=(index<2?11:index<4?14:16),"level");
                check(ValtheraHost.owns(h,spec.id()) && spec.id().startsWith("sylvaris_"),"foreign");
                var visuals=Bukkit.getServicesManager().load(ValtheraHost.Visuals.class);
                var binding=((Map<?,?>)field(visuals,"tracked")).get(id);
                check(binding!=null && field(binding,"tracker")!=null,"model");
                getLogger().info("forest-mob="+index+" id="+id+" xyz="+h.getX()+","+h.getY()+","+h.getZ()+" species="+spec.id()+" level="+lv);
                call(adapter,"retire",new Class[]{Mob.class},h);
            }
            check(live.isEmpty(),"cleanup");
            getLogger().info("forest-area="+index+" count="+ids.size());
            index++;
            w.removePluginChunkTickets(this);
        }
        var owner=UUID.fromString(java.nio.file.Files.readString(java.nio.file.Path.of("owner.txt")).trim());
        var loot=(ValtheraLoot)field(adapter,"loot");
        Bukkit.getScheduler().runTaskAsynchronously(this,()->{
            try{
                var kill=new ValtheraLoot.Kill(UUID.randomUUID(),owner,1,"sylvaris_antler_alpha",11,8);
                var first=loot.settle(kill).join();
                var replay=loot.settle(kill).join();
                check(first.creditedNow() && first.gold()>0 && first.xp()>0 && !replay.creditedNow()
                        && first.receipt().equals(replay.receipt()) && first.materials().equals(replay.materials()),"receipt");
                getLogger().info("forest-reward="+first);
                getLogger().info("forest-verified");
            }catch(Throwable err){getLogger().log(java.util.logging.Level.SEVERE,"forest-failed",err);}
            finally{getLogger().info("forest-finished");}
        });
    }
}

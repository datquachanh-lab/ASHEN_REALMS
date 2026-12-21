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
public final class LayoutProbe extends JavaPlugin {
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
            catch(Throwable err){getLogger().log(java.util.logging.Level.SEVERE,"layout-failed",err);}
            finally{
                if(w!=null)w.removePluginChunkTickets(this);
                getLogger().info("layout-finished");
            }
        },50);
    }
    @SuppressWarnings("unchecked") private void run() throws Exception {
        w=Objects.requireNonNull(Bukkit.getWorld("floor_01_valthera"));
        check("127.0.0.1".equals(Bukkit.getIp()) && Bukkit.getOnlinePlayers().isEmpty()
                && w.getWorldType()==WorldType.FLAT && w.getDifficulty()==Difficulty.NORMAL
                && Boolean.getBoolean("qa.layout"),"isolated");

        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        Object skills=field(core.getCombat(),"skills");
        adapter=field(skills,"valthera");
        var rules=(Valthera)field(adapter,"rules");
        check(rules.inArena(new Point(610,610)) && !rules.inArena(new Point(480,480))
                && rules.firstHunt().equals(new Point(260,-53)) && rules.territory(new Point(-411,254))!=null
                && rules.zone(new Point(-10,10))==null && !rules.givers().equals(Valthera.load().givers()),"override");
        getLogger().info("layout-override="+rules.givers());
        live=(Map<UUID,?>)field(adapter,"hosts");
        check(live.isEmpty(),"initial");

        var atlas=com.ashenrealms.rpg.world.HuntingAtlas.load().get(1);
        int index=0;
        for(var point:List.of(new Point(260,-53),new Point(410,-53),new Point(560,-53),new Point(710,-53),new Point(260,110),new Point(410,110),new Point(-10,10))){
            for(int x=((int)point.x()-49)>>4;x<=((int)point.x()+49)>>4;x++)
                for(int z=((int)point.z()-49)>>4;z<=((int)point.z()+49)>>4;z++)
                    w.addPluginChunkTicket(x,z,this);
            var zone=rules.zone(point);
            check(index==6 ? zone==null : atlas.zones().get(index).equals(zone),"map index "+index);
            pulse(List.of());
            pulse(List.of(new Viewer(point,66,false)));
            check(live.isEmpty(),"absent or ineligible");
            var group=Collections.nCopies(12,new Viewer(point,66,true));
            for(int n=0;n<50;n++){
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
                check(lv>=(index<2?1:index<4?3:5) && lv<=(index<2?3:index<4?6:8),"level");
                getLogger().info("layout-mob="+index+" id="+id+" xyz="+h.getX()+","+h.getY()+","+h.getZ()+" species="+spec.id()+" level="+lv);
                call(adapter,"retire",new Class[]{Mob.class},h);
            }
            check(live.isEmpty(),"cleanup");
            getLogger().info("layout-area="+index+" count="+ids.size());
            index++;
            w.removePluginChunkTickets(this);
        }
        for(var l:rules.lairs()){
            for(int x=(l.x()-10)>>4;x<=(l.x()+10)>>4;x++)
                for(int z=(l.z()-10)>>4;z<=(l.z()+10)>>4;z++)w.addPluginChunkTicket(x,z,this);
            viewers.add(new Viewer(new Point(l.x()+.5,l.z()-24.5),66,true));
        }
        pulse(viewers);
        check(live.isEmpty(),"roaming in boss territory");
        call(adapter,"spawnLairs",new Class[]{World.class,List.class},w,viewers);
        check(live.size()==4,"lairs");
        var before=Set.copyOf(live.keySet());
        call(adapter,"spawnLairs",new Class[]{World.class,List.class},w,viewers);
        check(before.equals(live.keySet()),"duplicate boss");
        for(var id:before){
            var h=(Husk)w.getEntity(id);
            var spec=(Valthera.Mob)field(field(live.get(id),"agent"),"spec");
            var t=rules.territory(new Point(h.getX(),h.getZ()));
            check(t.mob().equals(spec.id()) && h.isValid(),"wrong boss");
            getLogger().info("layout-boss="+spec.id()+" id="+id+" radius="+t.radius()+" shape="+t.shape());
            call(adapter,"retire",new Class[]{Mob.class},h);
        }
        call(adapter,"spawnLairs",new Class[]{World.class,List.class},w,viewers);
        check(live.isEmpty(),"cooldown");
        getLogger().info("layout-verified=6+4");
    }
}

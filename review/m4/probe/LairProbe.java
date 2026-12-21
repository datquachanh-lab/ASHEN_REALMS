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

/** Synthetic viewer positions. All map blocks, spawning, host registry and world cooldowns are real. */
public final class LairProbe extends JavaPlugin {
    private World w;
    private Object adapter;
    private Map<UUID,?> live;
    private final List<Viewer> viewers=new ArrayList<>();
    private void pulse(List<Viewer> points){
        call(adapter,"spawnLairs",new Class[]{World.class,List.class},w,points);
    }
    @Override public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try {run();}
            catch(Throwable err){getLogger().log(java.util.logging.Level.SEVERE,"lair-failed",err);}
            finally{
                if(w!=null)w.removePluginChunkTickets(this);
                getLogger().info("lair-finished");
            }
        },50);
    }
    @SuppressWarnings("unchecked") private void run() throws Exception {
        w=Objects.requireNonNull(Bukkit.getWorld("floor_01_valthera"));
        check("127.0.0.1".equals(Bukkit.getIp()) && Bukkit.getOnlinePlayers().isEmpty()
                && w.getWorldType()==WorldType.FLAT && w.getDifficulty()==Difficulty.NORMAL
                && Boolean.getBoolean("qa.lair"),"isolated");
        boolean restart=Boolean.getBoolean("qa.reload");
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        Object skills=field(core.getCombat(),"skills");
        adapter=field(skills,"valthera");
        var scene=field(skills,"scene");
        var registry=(NonPlayerCombatRegistry)field(scene,"registry");
        var rules=Valthera.load();
        var lairs=(ValtheraLairs)field(adapter,"lairs");
        live=(Map<UUID,?>)field(adapter,"hosts");
        check(live.isEmpty(),"initial");
        for(var lair:rules.lairs()){
            int x=lair.x(),z=lair.z();
            for(int i=(x-10)>>4;i<=(x+10)>>4;i++)for(int j=(z-10)>>4;j<=(z+10)>>4;j++)
                w.addPluginChunkTicket(i,j,this);
            check(w.getBlockAt(x,lair.y(),z).getType().name().contains("CAMPFIRE"),"author map");
            viewers.add(new Viewer(new Point(x+.5,z-25+.5),66,true));
            check(lairs.ready(w,rules.sector(lair.center()))!=restart,"clock "+lair.mob());
        }
        pulse(List.of());
        pulse(viewers.stream().map(v->new Viewer(v.point(),66,false)).toList());
        var crowded=new ArrayList<>(viewers);
        for(var l:rules.lairs())crowded.add(new Viewer(l.center(),l.y(),false));
        pulse(crowded);
        check(live.isEmpty(),"nearby spectator or unadmitted");
        pulse(viewers);
        if(restart){
            check(live.isEmpty(),"premature respawn");
            getLogger().info("lair-restart=4 locked tick="+w.getGameTime());
            return;
        }
        check(live.size()==4,"all four");
        var ids=Set.copyOf(live.keySet());
        pulse(viewers);
        check(ids.equals(live.keySet()),"duplicate");
        var seen=new HashSet<String>();
        for(var id:ids){
            var h=(Husk)w.getEntity(id);
            check(h!=null && h.isValid() && !h.isDead(),"physical");
            var at=h.getLocation();
            var here=new Point(at.getX(),at.getZ());
            var lair=rules.lairs().stream().filter(l->here.distance(l.center())<=6).findFirst().orElseThrow();
            var spec=rules.registry().get(lair.mob());
            var target=(NonPlayerTarget)call(scene,"target",new Class[]{UUID.class},id);
            check(seen.add(lair.mob()) && h.getName().startsWith(spec.name()) && target.kind()==TargetKind.BOSS
                    && registry.snapshot(target).orElseThrow().hp()==spec.hp(),"species and HP "+h.getName());
            check(!lairs.ready(w,rules.sector(here)) && ValtheraHost.fits(at,rules.clearance(lair.mob())),"clearance and lock");
            getLogger().info("lair-host="+lair.mob()+" id="+id+" hp="+spec.hp()+" xyz="+at.getBlockX()+","+at.getBlockY()+","+at.getBlockZ());
        }
        for(UUID id:ids)call(adapter,"retire",new Class[]{Mob.class},w.getEntity(id));
        pulse(viewers);
        check(live.isEmpty(),"cooldown");
        getLogger().info("lair-verified=4 tick="+w.getGameTime());
    }
}

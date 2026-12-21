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

/** Synthetic viewer positions. Temporary supports in an isolated flat world. No clients or real kills. */
public final class DesertMiniProbe extends JavaPlugin {
    private World w;
    private Object adapter;
    @Override public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try {run();}
            catch(Throwable err){getLogger().info("dmini-finished");getLogger().log(java.util.logging.Level.SEVERE,"dmini-failed",err);}
            
        },50);
    }
    @SuppressWarnings("unchecked") private void run() throws Exception {
        check(Boolean.getBoolean("qa.dmini") && Bukkit.getIp().equals("127.0.0.1") &&
                new java.io.File("floor_04_drakgor/level.dat").isFile(),"sandbox only");
        w=Bukkit.createWorld(new WorldCreator("floor_04_drakgor").type(WorldType.FLAT).generateStructures(false));
        check("127.0.0.1".equals(Bukkit.getIp()) && Bukkit.getOnlinePlayers().isEmpty()
                && w.getWorldType()==WorldType.FLAT && w.getDifficulty()==Difficulty.NORMAL
                && Boolean.getBoolean("qa.dmini"),"isolated");

        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        Object skills=field(core.getCombat(),"skills");
        adapter=field(skills,"valthera");
        var rules=((FrontierRoute)field(adapter,"route")).floor(4);


        var live=(Map<UUID,?>)field(adapter,"hosts");
        var visuals=Bukkit.getServicesManager().load(ValtheraHost.Visuals.class);
        var viewers=new ArrayList<Viewer>();
        var actors=new LinkedHashMap<Valthera.Lair,Husk>();
        World first=Bukkit.getWorld("floor_01_valthera");
        int sector=0;
        for(var den:rules.lairs()){
            sector--;
            for(int dx=-12;dx<=12;dx++)for(int dz=-12;dz<=12;dz++){
                int x=den.x()+dx,z=den.z()+dz;
                w.addPluginChunkTicket(x>>4,z>>4,this);
                var support=w.getBlockAt(x,den.y()-1,z);
                check(!support.isLiquid() && w.getHighestBlockYAt(x,z)==65,"plain fixture");
                for(int y=den.y();y<=65;y++)w.getBlockAt(x,y,z).setType(Material.AIR,false);
                support.setType(Material.STONE,false);
            }
            var origin=new Point(den.x()+24.5,den.z()+.5);
            int before=live.size();
            pulse(List.of(new Viewer(origin,66,false)));
            pulse(List.of(new Viewer(origin,85,true)));
            pulse(List.of(new Viewer(origin,66,true),new Viewer(den.center(),66,false)));
            check(live.size()==before,"admission");
            var old=Set.copyOf(live.keySet());
            viewers.add(new Viewer(origin,66,true));
            pulse(viewers);
            var fresh=new HashSet<>(live.keySet());
            fresh.removeAll(old);
            check(fresh.size()==1,"lair "+den.mob());
            var id=fresh.iterator().next();
            var h=(Husk)w.getEntity(id);
            check(h!=null && h.isValid() && ValtheraHost.owns(h,den.mob()),"native");
            var binding=((Map<?,?>)field(visuals,"tracked")).get(id);
            check(binding!=null && field(binding,"tracker")!=null && den.mob().equals(field(binding,"model")),"model");
            check(field(live.get(id),"level").equals(30),"level");
            check(!(boolean)call(adapter,"miniReady",new Class[]{World.class,int.class},w,sector),"cooldown");
            check((boolean)call(adapter,"miniReady",new Class[]{World.class,int.class},first,sector),"foreign lock");
            check((boolean)call(adapter,"forbidden",new Class[]{Entity.class,Location.class},h,new Location(w,230,66,220)),"leash");
            check(!(boolean)call(adapter,"forbidden",new Class[]{Entity.class,Location.class},h,h.getLocation()),"native habitat");
            actors.put(den,h);
            getLogger().info("dmini-host="+den.mob()+" uuid="+id+" level=30 sector="+sector);
        }
        pulse(viewers);
        check(live.size()==4,"duplicate");
        for(int n=0;n<=4;n++){
            int move=n;
            Bukkit.getScheduler().runTaskLater(this,()->{
                try{
                    check(Bukkit.getOnlinePlayers().isEmpty() && live.size()==4,"isolation");
                    for(var pair:actors.entrySet()){
                        var mob=pair.getKey().mob();
                        var h=pair.getValue();
                        check(h.isValid() && ValtheraHost.owns(h,mob),"persistent");
                        var action=rules.style(mob).moves().get(move);
                        getLogger().info("dmini-move="+mob+" clip="+action.clip()+" ticks="+action.duration());
                        visuals.cue(h,action.clip());
                    }
                    if(move==4){
                        for(var h:actors.values())call(adapter,"retire",new Class[]{Mob.class},h);
                        pulse(viewers);
                        check(live.isEmpty(),"cooldown after retirement");
                        w.removePluginChunkTickets(this);
                        getLogger().info("dmini-verified");
                        getLogger().info("dmini-finished");
                    }
                }catch(Throwable err){getLogger().log(java.util.logging.Level.SEVERE,"dmini-failed",err);getLogger().info("dmini-finished");}
            },1L+move*56L);
        }
    }
    private void pulse(List<Viewer> viewers){
        call(adapter,"spawnLairs",new Class[]{World.class,List.class},w,viewers);
    }
}

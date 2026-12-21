package qa;
import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.ValtheraBehaviour.*;
import org.bukkit.*;
import org.bukkit.entity.Husk;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.util.Vector;
import org.bukkit.util.BoundingBox;
import java.util.*;
import static qa.BossHealthProbe.*;

/** A scheduler and tracker check with synthetic collision targets. No fake login, player damage or loot. */
public final class CadenceProbe extends JavaPlugin {
    record Cast(Husk host,String id,Brain clock,Move move,Brain interrupted){}
    record Bolt(ValtheraFlight flight,Life life,BoundingBox box,int launch,String key){}
    private final List<Cast> casts=new ArrayList<>();
    private final List<Bolt> shots=new ArrayList<>();
    private int start,contacts,sent;
    public void onEnable(){Bukkit.getScheduler().runTaskLater(this,()->step(0),50);}
    private void prepare() throws Exception {
        start=Bukkit.getCurrentTick();
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        var adapter=field(field(core.getCombat(),"skills"),"valthera");
        var book=TowerBestiary.load();
        var visuals=Bukkit.getServicesManager().load(ValtheraHost.Visuals.class);
        for(String id:List.of("sylvaris_grove_moth","khazdrumm_crystal_bat","sylvaris_canopy_wyvern","khazdrumm_crystal_drake")){
            World w=Bukkit.getWorld(MobModels.nativeWorld(id).orElseThrow());
            w.addPluginChunkTicket(0,0,this);
            var m=book.require(w.getName(),id).mob();
            var style=(ValtheraBehaviour)call(adapter,"behaviour",new Class[]{World.class,String.class},w,id);
            var brain=new Brain(style);
            var control=new Brain(style);
            var move=brain.begin(start,6,false);
            check(move!=null&&control.begin(start,6,false)==move&&move.area().shape()==Shape.FAN&&move.area().hits()==3,id);
            Husk h=ValtheraHost.spawnNative(core,new Location(w,3+casts.size()*3,165,4),book,id,m.minLevel());
            casts.add(new Cast(h,id,brain,move,control));
            h.setGravity(false);
            h.setAI(false);
            check(ValtheraHost.owns(h,id)&&field(((Map<?,?>)field(visuals,"tracked")).get(h.getUniqueId()),"tracker")!=null,id);
            visuals.cue(h,move.clip());
            getLogger().info("cadence-host "+id+" "+h.getUniqueId()+" "+move.clip()+" start="+start);
        }
    }
    private void step(int t){
        try{
            check(Boolean.getBoolean("qa.cadence")&&Bukkit.getOnlinePlayers().isEmpty()&&Bukkit.getIp().equals("127.0.0.1"),"sandbox");
            if(t==0)prepare();
            int tick=Bukkit.getCurrentTick();
            check(tick==start+t,"missed tick");
            for(var it=shots.iterator();it.hasNext();){
                var shot=it.next();
                var hits=shot.flight.advance(Double.POSITIVE_INFINITY,Map.of(shot.life,shot.box));
                if(!hits.isEmpty()){
                    check(hits.size()==1&&hits.getFirst().life().equals(shot.life)&&t==shot.launch+4,"contact");
                    check(shot.flight.ended()&&shot.flight.advance(Double.POSITIVE_INFINITY,Map.of(shot.life,shot.box)).isEmpty(),"duplicate");
                    it.remove();contacts++;
                    getLogger().info("cadence-contact "+shot.key+" tick="+t);
                }else check(!shot.flight.ended(),"miss");
            }
            for(var c:casts){
                check(c.host.isValid()&&ValtheraHost.owns(c.host,c.id),"owner");
                if(t==13)c.interrupted.interrupt();
                check(c.interrupted.advance(tick)==-1,"late interrupt");
                int hit=c.clock.advance(tick);
                int expected=switch(t){case 14->0;case 17->1;case 20->2;default->-1;};
                check(hit==expected&&c.clock.advance(tick)==-1,"release "+c.id+" "+t);
                if(t>=23)check(c.clock.recovering(tick)==(t<35),"recovery "+c.id);
                if(hit<0)continue;
                var direction=new Vector(0,0,1).rotateAroundY(Math.toRadians((hit-1)*12));
                var origin=c.host.getEyeLocation().toVector();
                var target=origin.clone().add(direction.clone().multiply(6));
                var life=new Life(new SessionKey(UUID.randomUUID(),1),1,c.host.getWorld().getUID());
                var box=BoundingBox.of(target,.25,.25,.25);
                var blocked=new ValtheraFlight(origin,direction,c.move.area().range(),1.6,false,Set.of(life));
                check(blocked.advance(1,Map.of(life,box)).isEmpty()&&blocked.ended(),"wall");
                var flight=new ValtheraFlight(origin,direction,c.move.area().range(),1.6,false,Set.of(life));
                shots.add(new Bolt(flight,life,box,t,c.id+" "+hit));sent++;
                getLogger().info("cadence-release "+c.id+" "+hit+" tick="+t);
            }
            if(t==35){
                check(sent==12&&contacts==12&&shots.isEmpty(),"incomplete");
                getLogger().info("cadence-verified warm="+Boolean.getBoolean("qa.warm")+" sent=12 contacts=12 walls=12 interrupted=4");
                done();
            }else Bukkit.getScheduler().runTaskLater(this,()->step(t+1),1);
        }catch(Throwable error){error.printStackTrace();done();}
    }
    private void done(){
        for(var c:casts){c.host.remove();c.host.getWorld().removePluginChunkTicket(0,0,this);}
        getLogger().info("cadence-finished");
    }
}

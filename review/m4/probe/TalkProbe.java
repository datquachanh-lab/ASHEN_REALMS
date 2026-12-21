package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.valthera.Valthera;
import java.lang.reflect.Proxy;
import java.util.*;
import org.bukkit.*;
import org.bukkit.entity.*;
import org.bukkit.event.player.*;
import org.bukkit.inventory.EquipmentSlot;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.util.Vector;
import static qa.BossHealthProbe.*;

/** Real registered skill and quest handlers. Offline sentinel stops before character or wallet access. */
public final class TalkProbe extends JavaPlugin {
    private World world;
    private Object skills,givers;
    private int admissions;
    private void refresh(List<Location> points) {
        call(givers,"refresh",new Class[]{World.class,List.class},world,points);
    }
    @Override public void onEnable() {
        Bukkit.getScheduler().runTaskLater(this,()->{
            try { verify(); }
            catch(Throwable e){ getLogger().log(java.util.logging.Level.SEVERE,"talk-failed",e); }
            finally {
                if(givers!=null) refresh(List.of());
                if(world!=null) world.removePluginChunkTickets(this);
                getLogger().info("talk-finished");
            }
        },50);
    }
    private void dispatch(PlayerInteractEntityEvent e,boolean cancelled,boolean talk) throws Exception {
        e.setCancelled(cancelled);
        int before=admissions;
        boolean at=e instanceof PlayerInteractAtEntityEvent;
        int high=0,highest=0;
        for(var l:e.getHandlers().getRegisteredListeners()) {
            if(l.getListener()==skills) {
                check(highest==0,"priority");
                l.callEvent(e);
                high++;
                check(e.isCancelled()==cancelled,"skill stole click");
            } else if(l.getListener()==givers) {
                l.callEvent(e);
                highest++;
            }
        }
        check(high==1 && highest==(at?0:1),"handlers");
        check(e.isCancelled()==(!at || cancelled),"vanilla GUI");
        check(admissions-before==(talk?1:0),"admission");
    }
    @SuppressWarnings("unchecked") private void verify() throws Exception {
        world=Objects.requireNonNull(Bukkit.getWorld("floor_01_valthera"));
        check("127.0.0.1".equals(Bukkit.getIp()) && Bukkit.getOnlinePlayers().isEmpty()
                && world.getWorldType()==WorldType.FLAT && world.getDifficulty()==Difficulty.NORMAL
                && Boolean.getBoolean("qa.talk"),"isolation");
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        skills=field(core.getCombat(),"skills");
        Object adapter=field(skills,"valthera");
        givers=field(adapter,"givers");
        var active=(Map<Valthera.Giver,Villager>)field(givers,"active");
        List<Location> points=new ArrayList<>();
        for(var g:Valthera.load().givers()) {
            world.addPluginChunkTicket(g.x()>>4,g.z()>>4,this);
            points.add(new Location(world,g.x(),g.y(),g.z()));
        }
        refresh(points);
        check(active.size()==3,"NPC");
        var sentinel=(Player)Proxy.newProxyInstance(Player.class.getClassLoader(),new Class[]{Player.class},
                (proxy,method,args)->{
                    if(method.getName().equals("isOnline")){ admissions++;return false; }
                    throw new AssertionError("unexpected access "+method);
                });
        var captured=List.copyOf(active.values());
        for(var entry:active.entrySet()){
            Villager v=entry.getValue();
            check(v.isValid(),"villager");
            for(var hand:List.of(EquipmentSlot.HAND,EquipmentSlot.OFF_HAND)){
                dispatch(new PlayerInteractAtEntityEvent(sentinel,v,new Vector(),hand),false,false);
                dispatch(new PlayerInteractEntityEvent(sentinel,v,hand),false,hand==EquipmentSlot.HAND);
                dispatch(new PlayerInteractEntityEvent(sentinel,v,hand),true,false);
            }
            getLogger().info("talk-npc="+entry.getKey().id()+" id="+v.getUniqueId());
        }
        refresh(List.of());
        for(var v:captured) check(Boolean.FALSE.equals(call(adapter,"questGiver",new Class[]{Entity.class},v)),"retired");
        check(admissions==3 && active.isEmpty(),"total");
        getLogger().info("talk-events=18 admissions=3 retired=3");
    }
}

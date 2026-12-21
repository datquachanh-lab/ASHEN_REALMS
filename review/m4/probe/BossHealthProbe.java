package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.combat.CombatTarget.NonPlayerTarget;
import com.ashenrealms.rpg.world.valthera.*;
import org.bukkit.*;
import org.bukkit.entity.*;
import org.bukkit.event.*;
import org.bukkit.event.entity.EntityDeathEvent;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import java.util.function.BiConsumer;

/** Empty isolated arena only. Calls the real sink and projection, no casts, loot or player simulation. */
public final class BossHealthProbe extends JavaPlugin implements Listener {
    private final Map<UUID,Integer> deaths=new HashMap<>();
    @EventHandler(priority=EventPriority.MONITOR,ignoreCancelled=true)
    public void death(EntityDeathEvent e) { deaths.computeIfPresent(e.getEntity().getUniqueId(),(k,v)->v+1); }

    static Object field(Object receiver,String name) throws Exception {
        var f=receiver.getClass().getDeclaredField(name);
        f.setAccessible(true);
        return f.get(receiver);
    }
    static Object call(Object receiver,String name,Class<?>[] types,Object... args) {
        try {
            var method=receiver.getClass().getDeclaredMethod(name,types);
            method.setAccessible(true);
            return method.invoke(receiver,args);
        } catch (ReflectiveOperationException err) { throw new IllegalStateException(name,err); }
    }
    static void check(boolean value,String label) { if(!value) throw new IllegalStateException(label); }

    @Override public void onEnable() {
        Bukkit.getPluginManager().registerEvents(this,this);
        Bukkit.getScheduler().runTaskLater(this,()->{
            try { runLanes(); }
            catch(Throwable t) { getLogger().log(java.util.logging.Level.SEVERE,"boss-health-failed",t); }
            finally { getLogger().info("boss-health-finished"); }
        },40L);
    }

    private void runLanes() throws Exception {
        World floor=Objects.requireNonNull(Bukkit.getWorld("floor_01_valthera"));
        check(Bukkit.getOnlinePlayers().isEmpty() && floor.getDifficulty()==Difficulty.NORMAL
                && floor.getWorldType()==WorldType.FLAT,"QA sandbox only");
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        Object skills=field(core.getCombat(),"skills");
        Object scene=field(skills,"scene");
        var registry=(NonPlayerCombatRegistry)field(scene,"registry");
        var sink=new MobCombatSink(registry,CombatClock.system());
        BiConsumer<UUID,Double> observe=(id,hp)->call(scene,"publishing",new Class[]{UUID.class,double.class},id,hp);
        Set<UUID> writing=new HashSet<>();
        floor.addPluginChunkTicket(0,0,this);
        int count=0;
        try {
            for(var spec:Valthera.load().registry().values()) {
                if(spec.hp()<=1024) continue;
                Husk h=ValtheraHost.spawn(core,new Location(floor,2,80,2+count*2),spec,spec.minLevel());
                UUID id=h.getUniqueId();
                deaths.put(id,0);
                try {
                    call(skills,"bindHost",new Class[]{LivingEntity.class,int.class},h,spec.hp());
                    var target=(NonPlayerTarget)call(scene,"target",new Class[]{UUID.class},id);
                    check(target.kind()==TargetKind.BOSS && registry.snapshot(target).orElseThrow().hp()==spec.hp(),"spawn");
                    var samples=new ArrayList<Double>();
                    samples.add(h.getHealth());
                    double remain=spec.hp();
                    for(double loss:new double[]{1024, spec.hp()-1024.125, .125}) {
                        var applied=sink.apply(target,loss,0,false);
                        remain-=loss;
                        check(applied.hp()==loss,"applied");
                        double projected=(double)call(scene,"hostDisplay",new Class[]{NonPlayerTarget.class},target);
                        call(skills,"publishHealth",new Class[]{LivingEntity.class,UUID.class,double.class,Set.class,BiConsumer.class},
                                h,id,projected,writing,observe);
                        samples.add(h.getHealth());
                        check(h.getHealth()==projected && writing.isEmpty(),"publication");
                        if(remain>0) {
                            check(!h.isDead() && deaths.get(id)==0 && target.equals(call(scene,"target",new Class[]{UUID.class},id)),"early death");
                            check(registry.snapshot(target).orElseThrow().hp()==remain,"float feedback");
                        }
                    }
                    check(h.isDead() && deaths.get(id)==1 && sink.apply(target,1,0,false).hp()==0,"death count");
                    getLogger().info("boss-health "+spec.id()+" "+id+" logical="+spec.hp()+" body="+samples+" deaths="+deaths.get(id));
                    count++;
                } finally { if (h.isValid() && !h.isDead()) h.remove(); }
            }
            check(count==5,"boss count");
            getLogger().info("boss-health-verified="+count);
        } finally { floor.removePluginChunkTickets(this); }
    }
}

package qa;

import com.ashenrealms.rpg.world.valthera.*;
import kr.toxicity.model.api.BetterModel;
import org.bukkit.*;
import org.bukkit.attribute.Attribute;
import org.bukkit.entity.Husk;
import org.bukkit.entity.IronGolem;
import org.bukkit.event.*;
import org.bukkit.event.entity.EntityDamageByEntityEvent;
import org.bukkit.persistence.PersistentDataType;
import org.bukkit.plugin.Plugin;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;

public final class BehaviourProbe extends JavaPlugin implements Listener {
    private IronGolem target;
    private int attacks;
    @EventHandler(priority=EventPriority.HIGH,ignoreCancelled=true)
    public void control(EntityDamageByEntityEvent event) {
        if (target!=null && target.equals(event.getEntity()) && hosts.containsKey(event.getDamager())) {
            attacks++;
            event.setCancelled(true);
        }
    }
    private void swing() {
        var h=hosts.keySet().iterator().next();
        target=world.spawn(h.getLocation().clone().add(1.3,0,0),IronGolem.class,g->g.setAI(false));
        try {
            double hp=target.getHealth();
            h.attack(target);
            getLogger().info("attack-control "+h.getUniqueId()+" events="+attacks+" hp="+hp+" after="+target.getHealth());
            if (attacks!=1 || target.getHealth()!=hp) throw new IllegalStateException("swing control");
        } finally { target.remove(); target=null; }
    }
    private final Map<Husk,Valthera.Mob> hosts = new LinkedHashMap<>();
    private Plugin core, visuals;
    private World world;
    private void step(Runnable r) {
        Bukkit.getScheduler().runTaskLater(this,()->{
            try {
                if (!Bukkit.getOnlinePlayers().isEmpty()) throw new IllegalStateException("not isolated");
                r.run();
            } catch(Throwable t) {
                getLogger().log(java.util.logging.Level.SEVERE,"Balance measurement failed",t);
                finish();
            }
        },40);
    }
    @Override public void onEnable() {
        Bukkit.getPluginManager().registerEvents(this,this);
        step(()->{
            core=Bukkit.getPluginManager().getPlugin("AshenRPG");
            visuals=Bukkit.getPluginManager().getPlugin("ValtheraVisuals");
            world=Bukkit.getWorld("floor_01_valthera");
            if (!core.isEnabled() || !visuals.isEnabled() || world.getDifficulty()!=Difficulty.NORMAL)
                throw new IllegalStateException("Missing environment");
            Valthera rules;
            try { rules=Valthera.load(); } catch(Exception e) { throw new IllegalStateException(e); }
            var mobs=rules.registry().values().stream().filter(m->m.tier()==Valthera.Tier.NORMAL
                    || m.tier()==Valthera.Tier.ELITE).toList();
            if (mobs.size()!=18) throw new IllegalStateException("pool");
            spawn(mobs);
            check("bound",true);
            step(()->{
                check("settled",true);
                cues(rules,0);
                step(()->{
                    cues(rules,1);
                    step(()->{
                        check("afterSkills",true);
                        swing();
                        step(()->detach(mobs));
                    });
                });
            });
        });
    }
    private void cues(Valthera rules,int index) {
        var service=Objects.requireNonNull(Bukkit.getServicesManager().load(ValtheraHost.Visuals.class));
        hosts.forEach((host,spec)->{
            var profile=rules.behaviour(spec.id());
            if (index>=profile.moves().size()-1) return;
            var move=profile.moves().get(index);
            service.cue(host,move.clip());
            getLogger().info("cue "+host.getUniqueId()+" "+spec.id()+" "+move.clip()+" windup="+move.windup());
        });
    }

    private void detach(List<Valthera.Mob> mobs) {
        Bukkit.getPluginManager().disablePlugin(visuals);
        step(()->{
            check("detached",false);
            cleanup();
            spawn(mobs);
            step(()->{ check("plain",false); finish(); });
        });
    }

    private void spawn(List<Valthera.Mob> mobs) {
        int i=0;
        for(var m:mobs) {
            var at=world.getSpawnLocation().clone().add((i%5-2)*4,2,(i/5-2)*4);
            var h=ValtheraHost.spawn(core,at,m,m.minLevel());
            hosts.put(h,m);
            h.setAI(false);
            i++;
        }
    }
    private void check(String phase,boolean bound) {
        if (hosts.size()!=18) throw new IllegalStateException("missing hosts");
        hosts.forEach((h,m)->{
            var data=h.getPersistentDataContainer();
            var actual=List.of(h.getHealth(),h.getAttribute(Attribute.MAX_HEALTH).getValue(),
                    h.getAttribute(Attribute.ATTACK_DAMAGE).getValue(),h.getAttribute(Attribute.ARMOR).getValue(),
                    data.get(new NamespacedKey(core,"resistance"),PersistentDataType.DOUBLE),
                    data.get(new NamespacedKey(core,"max_poise"),PersistentDataType.DOUBLE),
                    h.getAttribute(Attribute.MOVEMENT_SPEED).getValue());
            var expected=List.of((double)m.hp(),(double)m.hp(),(double)m.damage(),(double)m.defense(),
                    (double)m.resistance(),(double)m.poise(),m.speed());
            var registry=BetterModel.registry(h.getUniqueId());
            int count=registry.map(r->r.trackers().size()).orElse(0);
            getLogger().info(phase+" "+m.id()+" "+h.getUniqueId()+" stats="+actual+" trackers="+count);
            if (!h.isValid() || !actual.equals(expected) || count!=(bound?1:0))
                throw new IllegalStateException("mismatch "+m.id()+" "+expected);
            if (bound && (!registry.get().first().name().equals(m.id()) || !registry.get().hitBoxes().isEmpty()))
                throw new IllegalStateException("model "+m.id());
        });
    }
    private void cleanup() { hosts.keySet().forEach(Husk::remove); hosts.clear(); }
    private void finish() { cleanup(); getLogger().info("behaviour-probe-finished"); }
    @Override public void onDisable() { cleanup(); }
}

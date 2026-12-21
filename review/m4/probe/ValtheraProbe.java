package qa;

import org.bukkit.Bukkit;
import org.bukkit.Material;
import org.bukkit.entity.Husk;
import org.bukkit.event.*;
import org.bukkit.event.entity.EntityDeathEvent;
import org.bukkit.inventory.ItemStack;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.Arrays;
import java.util.UUID;

/** Isolated empty flat-world control, never installed in the application JAR. */
public final class ValtheraProbe extends JavaPlugin implements Listener {
    private UUID control;

    @Override public void onEnable() {
        Bukkit.getPluginManager().registerEvents(this,this);
        Bukkit.getScheduler().runTaskLater(this, () -> {
            var w=Bukkit.getWorld("floor_01_valthera");
            if (w==null || !Bukkit.getOnlinePlayers().isEmpty()) throw new IllegalStateException("Expected empty QA floor");
            var registrations=Arrays.stream(EntityDeathEvent.getHandlerList().getRegisteredListeners())
                    .filter(r->r.getListener().getClass().getName().equals("com.ashenrealms.rpg.listeners.PaperValthera"))
                    .map(r->r.getPriority().name()).toList();
            getLogger().info("death-handlers="+registrations+" players="+w.getPlayers().size());
            var h=w.spawn(w.getSpawnLocation().clone().add(0,2,0),Husk.class,e->e.setAI(false));
            control=h.getUniqueId();
            getLogger().info("unregistered-husk="+control);
            h.setHealth(0);
            getLogger().info("dead="+h.isDead());
        },40L);
        Bukkit.getScheduler().runTaskLater(this, () -> {
            var w=Bukkit.getWorld("floor_01_valthera");
            getLogger().info("elapsed=340 players="+w.getPlayers().size()+" named-husks="+
                    w.getEntitiesByClass(Husk.class).stream().filter(h->h.customName()!=null).count());
        },340L);
    }

    @EventHandler(priority=EventPriority.LOWEST)
    public void marker(EntityDeathEvent e) {
        if (!e.getEntity().getUniqueId().equals(control)) return;
        e.getDrops().add(new ItemStack(Material.PAPER,3));
        e.setDroppedExp(7);
    }

    @EventHandler(priority=EventPriority.MONITOR)
    public void observe(EntityDeathEvent e) {
        if (!e.getEntity().getUniqueId().equals(control)) return;
        getLogger().info("control-death cancelled="+e.isCancelled()+" xp="+e.getDroppedExp()+" paper="+
                e.getDrops().stream().filter(i->i.getType()==Material.PAPER).mapToInt(ItemStack::getAmount).sum());
    }
}

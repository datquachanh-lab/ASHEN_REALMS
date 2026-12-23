package com.ashenrealms.rpg.listeners;

import java.util.function.Predicate;
import org.bukkit.GameMode;
import org.bukkit.World;
import org.bukkit.entity.Player;
import org.bukkit.event.*;
import org.bukkit.event.entity.*;
import org.bukkit.event.player.*;

/** Food only. Health remains owned by the RPG resource and projection layers. */
final class RpgHunger implements Listener {
    private final Predicate<World> managed;
    RpgHunger(Predicate<World> managed){this.managed=managed;}

    private boolean applies(Player p){
        var mode=p.getGameMode();
        return (mode==GameMode.SURVIVAL || mode==GameMode.ADVENTURE) && managed.test(p.getWorld());
    }

    void refresh(Player p){
        if(p.isDead() || !applies(p))return;
        if(p.getFoodLevel()<20)p.setFoodLevel(20);
        if(p.getExhaustion()>0)p.setExhaustion(0);
    }

    @EventHandler(priority=EventPriority.MONITOR)
    public void join(PlayerJoinEvent event){refresh(event.getPlayer());}

    @EventHandler(priority=EventPriority.MONITOR)
    public void travel(PlayerChangedWorldEvent event){refresh(event.getPlayer());}

    @EventHandler(priority=EventPriority.HIGH,ignoreCancelled=true)
    public void exhaust(EntityExhaustionEvent event){
        if(event.getEntity() instanceof Player p && applies(p))event.setCancelled(true);
    }

    @EventHandler(priority=EventPriority.HIGH,ignoreCancelled=true)
    public void food(FoodLevelChangeEvent event){
        if(event.getEntity() instanceof Player p && event.getFoodLevel()<p.getFoodLevel() && applies(p))
            event.setCancelled(true);
    }

    @EventHandler(priority=EventPriority.LOWEST,ignoreCancelled=true)
    public void starve(EntityDamageEvent event){
        if(event.getCause()==EntityDamageEvent.DamageCause.STARVATION
                && event.getEntity() instanceof Player p && applies(p))event.setCancelled(true);
    }
}

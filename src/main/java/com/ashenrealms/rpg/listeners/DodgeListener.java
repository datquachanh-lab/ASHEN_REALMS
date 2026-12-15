package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.CombatLife;
import com.ashenrealms.rpg.combat.DodgeMovement;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.stats.StatType;
import org.bukkit.entity.Player;
import org.bukkit.event.*;
import org.bukkit.event.player.*;
import org.bukkit.util.Vector;

public final class DodgeListener implements Listener {
    private final PaperCombat combat;
    record SwapInput(int held,boolean eligible,boolean guarded,Runnable dodge) {}
    private final java.util.function.Function<PlayerSwapHandItemsEvent,SwapInput> swapInput;
    DodgeListener(java.util.function.Function<PlayerSwapHandItemsEvent,SwapInput> input) { combat=null;swapInput=input; }
    DodgeListener(PaperCombat combat) {
        this.combat=combat;
        swapInput=e->{
            Player p=e.getPlayer();int held=p.getInventory().getHeldItemSlot();
            boolean guarded=combat.skills!=null && (combat.skills.marked(e.getMainHandItem()) || combat.skills.marked(e.getOffHandItem()));
            return new SwapInput(held,CombatLife.swapSlot(held) && eligible(p),guarded,()->dodge(p));
        };
    }

    @EventHandler(ignoreCancelled = true)
    public void swap(PlayerSwapHandItemsEvent e) {
        if(e.isCancelled())return;
        var input=swapInput.apply(e);
        if (combat != null && combat.debugTelemetry()) {
            Player p = e.getPlayer();
            combat.plugin.getLogger().info("[DashDebug] swap player=" + p.getName()
                    + " slot=" + input.held + " world=" + p.getWorld().getName()
                    + " managed=" + combat.managed(p.getWorld())
                    + " eligible=" + input.eligible + " guarded=" + input.guarded);
        }
        dispatchSwap(e,input.held,input.eligible,input.guarded,input.dodge);
    }
    public static void dispatchSwap(PlayerSwapHandItemsEvent event,int slot,boolean eligible,boolean guarded,Runnable dodge) {
        if(!event.isCancelled() && SkillHotbar.swap(false,slot,eligible,guarded,dodge)) event.setCancelled(true);
    }

    @EventHandler(ignoreCancelled = true)
    public void sneak(PlayerToggleSneakEvent e) {
        Player p = e.getPlayer();
        if (!e.isSneaking()) return;
        boolean elig = eligible(p);
        boolean doubleTap = elig && combat.life.pressShift(combat.key(p));
        if (combat != null && combat.debugTelemetry()) {
            combat.plugin.getLogger().info("[DashDebug] sneak player=" + p.getName()
                    + " world=" + p.getWorld().getName()
                    + " managed=" + combat.managed(p.getWorld())
                    + " eligible=" + elig + " triggered=" + doubleTap);
        }
        if (doubleTap) dodge(p);
    }

    private boolean eligible(Player p) {
        var data = combat.data(p);
        return p.isOnline() && combat.managed(p.getWorld()) && data != null && data.hasRace()
                && combat.life.current(combat.key(p)) && (combat.skills==null || combat.skills.ready(p));
    }

    private void dodge(Player p) {
        var key = combat.key(p);
        var data = combat.data(p);
        DodgeMovement.apply(combat.life, key, data.getRace() == Race.UMBRAKIN, combat.stat(key.uuid(), StatType.AGI),
                new DodgeMovement.Body() {
                    public double yaw() { return p.getLocation().getYaw(); }
                    public double vertical() { return p.getVelocity().getY(); }
                    public boolean grounded() { return p.isOnGround(); }
                    public float fallDistance() { return p.getFallDistance(); }
                    public void setVelocity(CombatLife.Motion m) { p.setVelocity(new Vector(m.x(), m.y(), m.z())); }
                    public void setFallDistance(float value) { p.setFallDistance(value); }
                });
    }
}

package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.*;
import org.bukkit.entity.Player;
import org.bukkit.event.*;
import org.bukkit.event.entity.PlayerDeathEvent;
import org.bukkit.event.player.PlayerRespawnEvent;
import java.util.HashSet;
import java.util.Set;
import java.util.UUID;

public final class DeathPenaltyListener implements Listener {
    private final PaperCombat combat;
    private final DeathClaims claims;
    private final Set<UUID> routing = new HashSet<>();

    DeathPenaltyListener(PaperCombat combat) {
        this.combat = combat;
        claims = new DeathClaims(combat.plugin.getCharacterManager(), combat.life, combat::dispatch, combat.plugin.getLogger()::warning);
    }

    boolean routing(UUID id) { return routing.contains(id); }

    void lethal(SessionKey key, boolean exempt) {
        if (!claims.claim(key, exempt)) return;
        if (combat.hud != null) combat.hud.onLifePendingDeath(key);
        Player p = combat.plugin.getServer().getPlayer(key.uuid());
        if (p == null || !p.isOnline() || p.isDead() || !combat.life.current(key)) return;
        routing.add(key.uuid());
        try { p.setHealth(0); } finally { routing.remove(key.uuid()); }
    }

    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void died(PlayerDeathEvent e) {
        Player p = e.getEntity();
        if (!combat.managed(p.getWorld()) || routing(p.getUniqueId())) return;
        var last = p.getLastDamageCause();
        var policy = combat.policy(p, last == null ? null : CombatDamageListener.source(last));
        if (claims.claim(combat.key(p), policy.exempt() || policy.denied() || (last != null && last.isCancelled()))) {
            if (combat.hud != null) combat.hud.onLifePendingDeath(combat.key(p));
            // Persist zero even when Paper delivered the first lethal signal before an RPG hit.
            combat.plugin.getResourceManager().applyLossUpToCurrent(p.getUniqueId(),
                    com.ashenrealms.rpg.resources.ResourceType.HP, Double.MAX_VALUE);
        }
    }

    @EventHandler(priority = EventPriority.HIGH)
    public void respawn(PlayerRespawnEvent e) {
        Player p = e.getPlayer();
        var key = combat.key(p);
        var data = combat.data(p);
        if (!combat.life.current(key) || !combat.managed(p.getWorld()) || data == null) return;
        e.setRespawnLocation(combat.sanctuary.resolve(data.getCurrentFloor()));
        restore(key);
    }

    void restore(SessionKey key) { combat.life.recover(key, () -> combat.extensions().durability(key)); }
}

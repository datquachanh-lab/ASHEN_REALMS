package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.resources.ResourceManager;
import com.ashenrealms.rpg.stats.StatManager;
import org.bukkit.entity.Player;
import org.bukkit.event.*;
import org.bukkit.event.entity.PlayerDeathEvent;
import org.bukkit.event.player.PlayerRespawnEvent;
import java.util.HashSet;
import java.util.Set;
import java.util.UUID;

public final class DeathPenaltyListener implements Listener {
    private final PaperCombat combat;
    private final java.util.Map<SessionKey, DeathOperation> operations = new java.util.HashMap<>();
    // Additional replay filter for a retained Paper event after respawn. The durable key is op.token.
    private final Set<PlayerDeathEvent> seen = java.util.Collections.newSetFromMap(new java.util.WeakHashMap<>());
    private final java.util.Map<SessionKey,Player> respawning = new java.util.HashMap<>();
    private final Set<UUID> routing = new HashSet<>();
    final DeathDelivery delivery;

    DeathPenaltyListener(PaperCombat combat) {
        this.combat = combat;
        delivery = new DeathDelivery(combat.life,
                task -> combat.plugin.getServer().getScheduler().runTask(combat.plugin, task));
    }

    boolean routing(UUID id) { return routing.contains(id); }

    void quit(SessionKey key) {
        respawning.remove(key);
        var old = operations.remove(key);
        if (old != null) old.retire();
        delivery.observed(key);
    }

    private boolean current(Player p, DeathOperation op) {
        return op != null && combat.plugin.getServer().getPlayer(op.key.uuid()) == p
                && combat.life.current(op.key) && operations.get(op.key) == op
                && op.matches(combat.key(p),combat.plugin.getCharacterManager().generation(op.key.uuid()),
                        p.getWorld().getUID());
    }

    private DeathOperation begin(Player p, SessionKey key, boolean routed, boolean exempt) {
        long generation = combat.plugin.getCharacterManager().generation(key.uuid());
        if (!combat.life.current(key) || generation <= 0 || operations.containsKey(key)
                || combat.plugin.getServer().getPlayer(key.uuid()) != p || !combat.managed(p.getWorld())) return null;
        var op = new DeathOperation(key,generation,p.getWorld().getUID(),routed,exempt);
        operations.put(key,op);
        combat.plugin.getWeapons().captureAtDeathClaim(p,op);
        return op;
    }

    private boolean claim(DeathOperation op) {
        op.claim = combat.life.claim(op.key);
        if (op.claim == 0) return false;
        if (combat.hud != null) combat.hud.onLifePendingDeath(op.key);
        return true;
    }

    void lethal(SessionKey key, boolean exempt) {
        Player p = combat.plugin.getServer().getPlayer(key.uuid());
        if (p == null || !combat.life.alive(key)) return;
        DeathOperation op = begin(p,key,true,exempt);
        if (op == null || !claim(op)) return;
        delivery.submit(key, () -> {
            if (!current(p,op) || !p.isOnline() || p.isDead()) return;
            routing.add(key.uuid());
            try { p.setHealth(0); } finally { routing.remove(key.uuid()); }
        }, () -> {
            if (operations.get(key)==op) combat.plugin.getWeapons().discardCapture(key);
        });
    }

    @EventHandler(priority = EventPriority.LOWEST)
    public void observe(PlayerDeathEvent e) {
        Player p = e.getEntity();
        SessionKey key = combat.key(p);
        if (!seen.add(e)) return;
        DeathOperation op = operations.get(key);
        if (op == null && combat.life.alive(key) && combat.managed(p.getWorld())) {
            var last = p.getLastDamageCause();
            var policy = combat.policy(p, last == null ? null : CombatDamageListener.source(last));
            op = begin(p,key,false,policy.exempt() || policy.denied() || (last != null && last.isCancelled()));
        }
        if (current(p,op) && op.observe(e)) delivery.observed(key);
    }

    @EventHandler(priority = EventPriority.MONITOR)
    public void died(PlayerDeathEvent e) {
        var p = e.getEntity();
        var key = combat.key(p);
        var op = operations.get(key);
        if (!current(p,op) || !op.confirm(e)) return;
        if (e.isCancelled()) {
            combat.plugin.getWeapons().discardCapture(key);
            quit(key);
            if (op.routed) {
                combat.plugin.getLogger().warning("[Death] cancelled lethal, recovery required " + op.token);
                combat.plugin.getServer().getScheduler().runTask(combat.plugin, () -> {
                    if (combat.life.current(key) && combat.life.deathId(key)==op.claim && !combat.life.alive(key))
                        p.kickPlayer("Death cancelled. Reconnect for recovery.");
                });
            }
            return;
        }
        if (!op.routed) {
            if (!claim(op)) return;
            combat.plugin.getResourceManager().applyLossUpToCurrent(key.uuid(),
                    com.ashenrealms.rpg.resources.ResourceType.HP, Double.MAX_VALUE);
        }
        combat.plugin.getWeapons().death(e,op);
    }

    @EventHandler(priority = EventPriority.HIGH)
    public void respawn(PlayerRespawnEvent e) {
        Player p = e.getPlayer();
        var key = combat.key(p);
        var op = operations.get(key);
        if (op == null) {
            // Reconnect while already dead has no in-memory callback or claim to replay.
            // completeAliveJoin owns recovery once the saved stack passes receipt and custody checks.
            if (combat.plugin.getResourceManager().isCustodyPending(key.uuid())) {
                // Resolve the body only. Admission and HP restoration stay behind custody.
                var row=combat.data(p);
                if(combat.towerRecovery(p.getWorld()) && row!=null && combat.life.current(key)
                        && combat.plugin.getServer().getPlayer(key.uuid())==p && combat.managed(p.getWorld())
                        && e.getRespawnReason()==PlayerRespawnEvent.RespawnReason.DEATH){
                    var point=combat.recoveryPoint(p,row);
                    if(point!=null)e.setRespawnLocation(point);
                }
                return;
            }
            if (!combat.life.current(key) || !combat.managed(p.getWorld()) || combat.data(p)==null
                    || combat.plugin.getServer().getPlayer(key.uuid())!=p
                    || combat.plugin.getResourceManager().getCurrent(key.uuid(),
                        com.ashenrealms.rpg.resources.ResourceType.HP)>0) return;
        } else if (!current(p,op) || !op.respawn()) return;
        delivery.observed(key);
        var data = combat.data(p);
        if (data == null) return;
        var point=combat.recoveryPoint(p,data);
        if(point==null){
            combat.plugin.getLogger().warning("No safe tower landing for "+key.uuid());
            combat.plugin.getServer().getScheduler().runTask(combat.plugin,()->{
                if(combat.life.current(key) && combat.plugin.getServer().getPlayer(key.uuid())==p)
                    p.kickPlayer("Chưa có điểm hồi sinh an toàn. Vui lòng báo quản trị viên.");
            });
            return;
        }
        e.setRespawnLocation(point);
        respawning.put(key,p);
        restore(key);
    }

    @EventHandler(priority = EventPriority.MONITOR)
    public void post(com.destroystokyo.paper.event.player.PlayerPostRespawnEvent e) {
        var p = e.getPlayer();
        var key = combat.key(p);
        var op = operations.get(key);
        if (combat.plugin.getServer().getPlayer(key.uuid())!=p) return;
        if (op == null && combat.plugin.getResourceManager().isCustodyPending(key.uuid())) return;
        if (op != null && (!op.recovered() || !combat.life.current(key)
                || combat.plugin.getCharacterManager().generation(key.uuid())!=op.generation)) return;
        if (op != null || combat.managed(p.getWorld())) {
            if (!respawning.remove(key,p)) return;
            quit(key);
        }
        combat.plugin.getWeapons().respawn(e);
        if (combat.skills!=null) combat.skills.respawn(e);
    }

    void restore(SessionKey key) {
        if (!combat.life.current(key)) return;
        var core = combat.plugin;
        var data = core.getCharacterManager().getCached(key.uuid()).orElse(null);
        if (data != null && data.generation() > 0) {
            if (core.getCharacterManager().generation(key.uuid()) != data.generation()
                    || !syncBeforeRecovery(combat.life, key, data.generation(),
                            core.getStatManager(), core.getResourceManager())) {
                core.getLogger().warning("[HP] Recovery held for stale session or resource entry " + key);
                return;
            }
        }
        combat.life.recover(key, () -> combat.extensions().durability(key));
    }

    // Revalidate the current stat snapshot even if no weapon is left to revoke.
    static boolean syncBeforeRecovery(CombatLife life, SessionKey key, long generation,
                                      StatManager stats, ResourceManager resources) {
        if (!life.current(key)) return false;
        var snapshot = stats.getStats(key.uuid()).orElse(null);
        return snapshot != null && stats.isSnapshotForSession(key.uuid(), key.sessionEpoch(), snapshot)
                && resources.syncEquipmentMax(key.uuid(), generation, snapshot, "before-respawn")
                && life.current(key) && stats.isSnapshotForSession(key.uuid(), key.sessionEpoch(), snapshot);
    }
}

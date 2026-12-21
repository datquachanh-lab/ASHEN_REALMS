package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.stats.*;
import org.bukkit.entity.*;
import org.bukkit.event.*;
import org.bukkit.event.entity.*;
import java.util.concurrent.ThreadLocalRandom;

public final class CombatDamageListener implements Listener {
    private final PaperCombat combat;
    private final CombatHits hits;
    private final java.util.function.Predicate<EntityDamageEvent> managed,owned;
    private final java.util.function.Consumer<EntityDamageEvent> legacy;

    CombatDamageListener(CombatHits hits,java.util.function.Predicate<EntityDamageEvent> managed,
            java.util.function.Predicate<EntityDamageEvent> owned,java.util.function.Consumer<EntityDamageEvent> legacy) {
        this.combat=null;this.hits=hits;this.managed=managed;this.owned=owned;this.legacy=legacy;
    }

    CombatDamageListener(PaperCombat combat) {
        this.combat = combat;
        managed=e->combat.managed(e.getEntity().getWorld());
        owned=e->combat.skills!=null && combat.skills.ownsDamage(e);
        legacy=this::legacyEvent;
        hits = new CombatHits(combat.life, combat.plugin.getResourceManager(), new CombatHits.Hooks() {
            public boolean consumeParry(SessionKey key) { return combat.extensions().parry(key); }
            public SessionKey bondRecipient(SessionKey key) { return combat.extensions().bond(key); }
            public DamageInput.Element fireElement(SessionKey key) { return combat.extensions().fireElement(key); }
            public DamageInput.Armor armor(SessionKey key) {
                return new DamageInput.Armor(combat.incomingDefense(key.uuid()), combat.stat(key.uuid(), StatType.RES), 0, 0);
            }
            public void lethal(SessionKey key, boolean exempt) { combat.death.lethal(key, exempt); }
        });
    }

    static Entity source(EntityDamageEvent e) {
        if (!(e instanceof EntityDamageByEntityEvent by)) return null;
        return sourceEntity(by.getDamager());
    }

    private static Entity sourceEntity(Entity from) {
        if (from instanceof Projectile shot && shot.getShooter() instanceof Entity shooter) return shooter;
        return from;
    }

    static boolean blocksOutgoing(CombatHits hits, Entity damager) {
        return sourceEntity(damager) instanceof Player player && hits.outgoingPending(player.getUniqueId());
    }

    @EventHandler(priority = EventPriority.HIGH, ignoreCancelled = true)
    public void launch(ProjectileLaunchEvent event) {
        Projectile shot = event.getEntity();
        if (combat.managed(shot.getWorld()) && blocksOutgoing(hits, shot)) event.setCancelled(true);
    }

    @EventHandler(priority = EventPriority.HIGH, ignoreCancelled = true)
    public void damage(EntityDamageEvent e) {
        route(e, () -> managed.test(e),
                () -> (e instanceof EntityDamageByEntityEvent by && blocksOutgoing(hits, by.getDamager()))
                        || owned.test(e),
                () -> legacy.accept(e));
    }
    public static void route(EntityDamageEvent event,java.util.function.BooleanSupplier managed,
                             java.util.function.BooleanSupplier skillOwns,Runnable legacy) {
        if(event.isCancelled() || !managed.getAsBoolean())return;
        if(skillOwns.getAsBoolean())event.setCancelled(true);else legacy.run();
    }
    private void legacyEvent(EntityDamageEvent e) {
        Entity victim=e.getEntity();
        Entity from = source(e);
        if (!(victim instanceof Player target)) {
            if (!(victim instanceof LivingEntity)) return;
            if (from instanceof Player player) {
                var data = combat.data(player);
                if (combat.safe(player) || data == null || !data.hasRace() || victim instanceof ArmorStand
                        || victim.hasMetadata("NPC") || victim.isInvulnerable()) e.setCancelled(true);
                else combat.life.attack(combat.key(player));
            }
            return;
        }
        intercept(e.isCancelled(), true, () -> e.setCancelled(true),
                () -> combat.death.delivery.inDamage(() -> handle(e, target, from)));
    }

    static void intercept(boolean cancelled, boolean managed, Runnable cancelVanilla, Runnable domainHit) {
        if (cancelled || !managed) return;
        cancelVanilla.run();
        domainHit.run();
    }

    private void handle(EntityDamageEvent e, Player target, Entity from) {
        if (combat.death.routing(target.getUniqueId())) return;
        var key = combat.key(target);
        var policy = combat.policy(target, from);
        var cause = switch (e.getCause()) {
            case ENTITY_ATTACK, ENTITY_SWEEP_ATTACK, ENTITY_EXPLOSION -> CombatHits.Cause.DIRECT;
            case PROJECTILE -> CombatHits.Cause.PROJECTILE;
            case FALL -> CombatHits.Cause.FALL;
            case VOID -> CombatHits.Cause.VOID;
            case LAVA -> CombatHits.Cause.LAVA;
            case DROWNING -> CombatHits.Cause.DROWNING;
            case SUFFOCATION -> CombatHits.Cause.SUFFOCATION;
            case POISON, WITHER, FIRE_TICK -> CombatHits.Cause.DOT;
            default -> CombatHits.Cause.OTHER;
        };
        Player player = from instanceof Player p ? p : null;
        boolean direct = cause == CombatHits.Cause.DIRECT || cause == CombatHits.Cause.PROJECTILE;
        double base = Math.max(0, e.getDamage());
        int level = direct && player == null && combat.skills != null ? combat.skills.mobAttackLevel(from) : 1;
        double poise = direct ? base : 0;
        double scale = 0;
        double multiplier = 1;
        DamageType type = direct ? DamageType.PHYSICAL : DamageType.TRUE;
        var critical = DamageInput.Critical.disabled();
        if (direct && player != null && combat.data(player) != null) {
            var data = combat.data(player);
            level = data.getLevel();
            base = player.getInventory().getItemInMainHand().getType().isAir() ? 6 :
                    level < 5 ? 10 : level < 17 ? 13 : level < 31 ? 18 : level < 46 ? 24 : 30;
            StatType stat = StatType.STR;
            poise = 8;
            if (data.getPlayerClass() != null) {
                switch (data.getPlayerClass()) {
                    case ARCANIST -> { stat = StatType.INT; multiplier = 0.65; poise = 4; type = DamageType.MAGICAL; }
                    case WARDEN -> { stat = StatType.WIS; multiplier = 0.75; poise = 5; type = DamageType.MAGICAL; }
                    case RANGER -> { stat = StatType.DEX; multiplier = 0.80; poise = 5; }
                    case VANGUARD -> multiplier = 0.72;
                }
            }
            scale = combat.stat(player.getUniqueId(), stat);
            critical = new DamageInput.Critical(true, combat.stat(player.getUniqueId(), StatType.CRIT), 0);
        }
        var attack = new CombatHits.Attack(type, new DamageInput.Power(base, scale, multiplier), critical,
                ThreadLocalRandom.current().nextDouble(), poise, level, false, false, null);
        hits.hit(key, player == null ? null : combat.key(player), cause, policy, false, attack, target.getFallDistance());
    }

    /** Entry for scripted Wipe, ongoing DoT, and kit attacks with explicit CC/Poise inputs. */
    public CombatHits pipeline() { return hits; }
}

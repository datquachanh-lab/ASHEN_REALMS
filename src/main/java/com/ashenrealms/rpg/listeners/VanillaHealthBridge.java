package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.hud.HudPlayerSnapshot;
import com.ashenrealms.rpg.hud.VanillaHealthMath;
import com.ashenrealms.rpg.hud.VanillaHealthView;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import org.bukkit.Material;
import org.bukkit.World;
import org.bukkit.attribute.Attribute;
import org.bukkit.attribute.AttributeInstance;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.entity.EntityRegainHealthEvent;
import org.bukkit.event.entity.EntityResurrectEvent;
import org.bukkit.event.player.PlayerItemConsumeEvent;

import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Set;
import java.util.UUID;
import java.util.function.Function;
import java.util.function.Predicate;

/**
 * Main-Thread bridge projecting normalized 20-heart health &amp; absorption from RPG resources
 * (Q07 A, Q08 A, Q09 A, Q11 A, Q12 A, Q13 A) and isolating Vanilla regain/resurrect/Gapple (Q10 A).
 */
public final class VanillaHealthBridge implements Listener {

    private static final double TARGET_MAX_HEALTH = 20.0;
    private static final double TARGET_HEALTH_SCALE = 20.0;
    private static final double EPSILON = 1e-6;

    public record Telemetry(
            long healthWrites,
            long absorptionWrites,
            long activations,
            long restorations,
            long cancelledRegains,
            long cancelledResurrections,
            long cancelledGoldenApples
    ) {}

    private static final class BridgeState {
        Life life;
        boolean bridgeReady;
        boolean activeInManagedWorld;
        double capturedBaseMaxHealth = TARGET_MAX_HEALTH;
        double capturedHealthScale = TARGET_HEALTH_SCALE;
        boolean capturedHealthScaled;
        double capturedAbsorption;
        double projectedLimit = TARGET_MAX_HEALTH;

        BridgeState(Life life) {
            this.life = life;
        }
    }

    private final Predicate<World> managedWorld;
    private final Function<UUID, Player> playerLookup;
    private final Function<Player, AttributeInstance> maxHealthLookup;
    private final Map<UUID, BridgeState> states = new HashMap<>();
    private final Set<UUID> reentryGuard = new HashSet<>();
    private boolean open = true;

    private long healthWrites;
    private long absorptionWrites;
    private long activations;
    private long restorations;
    private long cancelledRegains;
    private long cancelledResurrections;
    private long cancelledGoldenApples;

    public VanillaHealthBridge(Predicate<World> managedWorld, Function<UUID, Player> playerLookup) {
        this(managedWorld, playerLookup, player -> player.getAttribute(Attribute.MAX_HEALTH));
    }

    VanillaHealthBridge(
            Predicate<World> managedWorld,
            Function<UUID, Player> playerLookup,
            Function<Player, AttributeInstance> maxHealthLookup
    ) {
        this.managedWorld = Objects.requireNonNull(managedWorld, "managedWorld must not be null");
        this.playerLookup = Objects.requireNonNull(playerLookup, "playerLookup must not be null");
        this.maxHealthLookup = Objects.requireNonNull(maxHealthLookup, "maxHealthLookup must not be null");
    }

    public void setBridgeReady(Life life, boolean ready) {
        if (!open || life == null) return;
        BridgeState state = states.get(life.id());
        if (state == null || !state.life.equals(life)) {
            if (!ready) return;
            state = new BridgeState(life);
            states.put(life.id(), state);
        }
        state.bridgeReady = ready;
    }

    public boolean isBridgeReady(Life life) {
        if (!open || life == null) return false;
        BridgeState state = states.get(life.id());
        return state != null && state.life.equals(life) && state.bridgeReady;
    }

    public boolean isActive(UUID playerId) {
        BridgeState state = states.get(playerId);
        return state != null && state.activeInManagedWorld;
    }

    public void sync(Player player, HudPlayerSnapshot snapshot) {
        if (!open || player == null || !player.isOnline()) return;
        if (!managedWorld.test(player.getWorld())) {
            deactivate(player);
            return;
        }
        if (snapshot == null || !snapshot.ready() || !snapshot.combat().alive() || snapshot.combat().deathPending()) {
            return;
        }
        BridgeState state = states.get(player.getUniqueId());
        if (state == null || !state.life.equals(snapshot.life()) || !state.bridgeReady) {
            return;
        }
        VanillaHealthView view = VanillaHealthMath.compute(snapshot);
        if (!view.shouldApply()) {
            return;
        }
        if (!state.activeInManagedWorld) {
            activate(player, state);
        }
        applyView(player, state, view);
    }

    private void activate(Player player, BridgeState state) {
        AttributeInstance maxHealth = maxHealthLookup.apply(player);
        state.capturedBaseMaxHealth = maxHealth != null ? maxHealth.getBaseValue() : TARGET_MAX_HEALTH;
        state.capturedHealthScale = player.getHealthScale();
        state.capturedHealthScaled = player.isHealthScaled();
        state.capturedAbsorption = player.getAbsorptionAmount();
        state.activeInManagedWorld = true;
        activations++;

        UUID id = player.getUniqueId();
        reentryGuard.add(id);
        try {
            if (maxHealth != null) {
                double foreignDelta = maxHealth.getValue() - maxHealth.getBaseValue();
                double desiredBase = Math.max(1.0, TARGET_MAX_HEALTH - foreignDelta);
                if (Math.abs(maxHealth.getBaseValue() - desiredBase) > EPSILON) {
                    maxHealth.setBaseValue(desiredBase);
                }
            }
            if (!player.isHealthScaled()) {
                player.setHealthScaled(true);
            }
            if (Math.abs(player.getHealthScale() - TARGET_HEALTH_SCALE) > EPSILON) {
                player.setHealthScale(TARGET_HEALTH_SCALE);
            }
        } finally {
            reentryGuard.remove(id);
        }
    }

    // Paper converts setHealth to float before checking the effective attribute limit.
    private static double writableHealth(double desired, double max) {
        float candidate = (float) Math.min(desired, max);
        return candidate > max ? Math.nextDown(candidate) : candidate;
    }

    private void capOnExit(Player player, double limit) {
        double current = player.getHealth();
        if (current > limit && !player.isDead()) {
            player.setHealth(writableHealth(limit, limit));
            healthWrites++;
        }
    }

    private void applyView(Player player, BridgeState state, VanillaHealthView view) {
        UUID id = player.getUniqueId();
        reentryGuard.add(id);
        try {
            double maxAllowed = effectiveMaxHealth(player);
            // CraftPlayer scales raw health by scale / effective max. A modifier may
            // prevent a base adjustment from reaching 20 or change during this life.
            state.projectedLimit = view.targetHealth();
            double targetHealth = writableHealth(view.targetHealth() / TARGET_HEALTH_SCALE * maxAllowed, maxAllowed);
            if (Math.abs(player.getHealth() - targetHealth) > EPSILON) {
                player.setHealth(targetHealth);
                healthWrites++;
            }
            if (Math.abs(player.getAbsorptionAmount() - view.targetAbsorption()) > EPSILON) {
                player.setAbsorptionAmount(view.targetAbsorption());
                absorptionWrites++;
            }
        } finally {
            reentryGuard.remove(id);
        }
    }

    public void deactivate(Player player) {
        if (player == null) return;
        BridgeState state = states.get(player.getUniqueId());
        if (state == null || !state.activeInManagedWorld) return;
        restoreOwnership(player, state);
    }

    public void retire(UUID playerId, Player player) {
        BridgeState state = states.remove(playerId);
        if (state == null) return;
        state.bridgeReady = false;
        if (state.activeInManagedWorld && player != null && player.isOnline()) {
            restoreOwnership(player, state);
        } else {
            state.activeInManagedWorld = false;
        }
    }

    private void restoreOwnership(Player player, BridgeState state) {
        state.activeInManagedWorld = false;
        restorations++;
        UUID id = player.getUniqueId();
        reentryGuard.add(id);
        try {
            AttributeInstance maxHealth = maxHealthLookup.apply(player);
            // Discard any surplus used for scaling, never increase health on exit.
            capOnExit(player, Math.min(state.projectedLimit, effectiveMaxHealth(player)));
            if (maxHealth != null && Math.abs(maxHealth.getBaseValue() - state.capturedBaseMaxHealth) > EPSILON) {
                maxHealth.setBaseValue(state.capturedBaseMaxHealth);
                // Read back the actual result including multiplicative modifiers.
                capOnExit(player, effectiveMaxHealth(player));
            }
            if (Math.abs(player.getHealthScale() - state.capturedHealthScale) > EPSILON) {
                player.setHealthScale(state.capturedHealthScale);
            }
            if (player.isHealthScaled() != state.capturedHealthScaled) {
                player.setHealthScaled(state.capturedHealthScaled);
            }
            double cappedAbsorption = Math.min(state.capturedAbsorption, effectiveMaxHealth(player));
            if (Math.abs(player.getAbsorptionAmount() - cappedAbsorption) > EPSILON) {
                player.setAbsorptionAmount(cappedAbsorption);
            }
        } finally {
            reentryGuard.remove(id);
        }
    }

    private double effectiveMaxHealth(Player player) {
        AttributeInstance maxHealth = maxHealthLookup.apply(player);
        if (maxHealth == null) return TARGET_MAX_HEALTH;
        double value = maxHealth.getValue();
        return Double.isFinite(value) && value > 0 ? value : TARGET_MAX_HEALTH;
    }

    private boolean isManagedBridgePlayer(Player player) {
        if (!open || player == null || reentryGuard.contains(player.getUniqueId())) return false;
        if (!managedWorld.test(player.getWorld())) return false;
        BridgeState state = states.get(player.getUniqueId());
        return state != null && (state.activeInManagedWorld || state.bridgeReady);
    }

    private static boolean isGoldenApple(Material type) {
        return type == Material.GOLDEN_APPLE || type == Material.ENCHANTED_GOLDEN_APPLE;
    }

    @EventHandler(priority = EventPriority.HIGH, ignoreCancelled = true)
    public void onRegainHealth(EntityRegainHealthEvent event) {
        if (event.getEntity() instanceof Player player && isManagedBridgePlayer(player)) {
            event.setCancelled(true);
            cancelledRegains++;
        }
    }

    @EventHandler(priority = EventPriority.HIGH, ignoreCancelled = true)
    public void onResurrect(EntityResurrectEvent event) {
        if (event.getEntity() instanceof Player player && isManagedBridgePlayer(player)) {
            event.setCancelled(true);
            cancelledResurrections++;
        }
    }

    boolean shouldCancelGoldenApple(Player player, Material type) {
        if (isManagedBridgePlayer(player) && isGoldenApple(type)) {
            cancelledGoldenApples++;
            return true;
        }
        return false;
    }

    @EventHandler(priority = EventPriority.HIGH, ignoreCancelled = true)
    public void onItemConsume(PlayerItemConsumeEvent event) {
        if (shouldCancelGoldenApple(event.getPlayer(), event.getItem().getType())) {
            event.setCancelled(true);
        }
    }

    public Telemetry telemetry() {
        return new Telemetry(healthWrites, absorptionWrites, activations, restorations,
                cancelledRegains, cancelledResurrections, cancelledGoldenApples);
    }

    public void close() {
        if (!open && states.isEmpty()) return;
        open = false;
        for (UUID id : List.copyOf(states.keySet())) {
            retire(id, playerLookup.apply(id));
        }
        reentryGuard.clear();
    }
}

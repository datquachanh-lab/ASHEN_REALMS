package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.character.CharacterManager;
import com.ashenrealms.rpg.character.XpProgression;
import com.ashenrealms.rpg.combat.CombatClock;
import com.ashenrealms.rpg.combat.CombatLife;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.hud.HudPlayerSnapshot;
import com.ashenrealms.rpg.hud.HudSnapshotCollector;
import com.ashenrealms.rpg.hud.HudThrottlePolicy;
import com.ashenrealms.rpg.resources.ResourceChangeListener;
import com.ashenrealms.rpg.resources.ResourceManager;
import com.ashenrealms.rpg.resources.ResourceType;
import com.ashenrealms.rpg.skills.CombatSkillBridge;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.stats.CharacterStats;
import com.ashenrealms.rpg.stats.StatChangeListener;
import com.ashenrealms.rpg.stats.StatManager;
import org.bukkit.Bukkit;
import org.bukkit.World;
import org.bukkit.entity.Player;
import org.bukkit.event.HandlerList;
import org.bukkit.inventory.ItemStack;

import java.util.Collection;
import java.util.Objects;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.Function;
import java.util.function.Predicate;
import java.util.function.Supplier;

/**
 * Main-Thread coordinator for WP-06 HUD &amp; 20-Heart Bridge (Q05 A, Q06 A, Q11 A, Q12 A, Q13 A, Q14 A).
 * Runs explicitly after {@code mailbox.drain -> life.tick -> bridge.advance}.
 */
public final class PaperHudBridge implements AutoCloseable {

    public interface ActiveSkillProbe {
        record HeldSkill(String skillId, int slot) {
            public static final HeldSkill NONE = new HeldSkill("", 0);
        }

        HeldSkill inspect(Player player);
    }

    private final CombatClock clock;
    private final CombatLife combatLife;
    private final HudSnapshotCollector collector;
    private final ActionBarPublisher actionBar;
    private final VanillaHealthBridge healthBridge;
    private final ResourceManager resourceManager;
    private final StatManager statManager;
    private final Function<UUID, Player> playerLookup;
    private final Supplier<Collection<Life>> activeLives;
    private final Predicate<Life> readyCheck;
    private final ActiveSkillProbe heldSkillProbe;
    private final Function<UUID, Optional<CharacterData>> characterLookup;
    private final Set<UUID> dirty = ConcurrentHashMap.newKeySet();

    private AutoCloseable resourceHandle;
    private StatChangeListener statObserver;
    private boolean eventsRegistered;
    private volatile boolean open = true;

    PaperHudBridge(
            CombatClock clock,
            CombatLife combatLife,
            HudSnapshotCollector collector,
            ActionBarPublisher actionBar,
            VanillaHealthBridge healthBridge,
            ResourceManager resourceManager,
            StatManager statManager,
            Function<UUID, Player> playerLookup,
            Supplier<Collection<Life>> activeLives,
            Predicate<Life> readyCheck,
            ActiveSkillProbe heldSkillProbe
    ) {
        this(clock, combatLife, collector, actionBar, healthBridge, resourceManager, statManager,
                playerLookup, activeLives, readyCheck, heldSkillProbe, id -> Optional.empty());
    }

    PaperHudBridge(
            CombatClock clock,
            CombatLife combatLife,
            HudSnapshotCollector collector,
            ActionBarPublisher actionBar,
            VanillaHealthBridge healthBridge,
            ResourceManager resourceManager,
            StatManager statManager,
            Function<UUID, Player> playerLookup,
            Supplier<Collection<Life>> activeLives,
            Predicate<Life> readyCheck,
            ActiveSkillProbe heldSkillProbe,
            Function<UUID, Optional<CharacterData>> characterLookup
    ) {
        this.clock = Objects.requireNonNull(clock);
        this.combatLife = Objects.requireNonNull(combatLife);
        this.collector = Objects.requireNonNull(collector);
        this.actionBar = Objects.requireNonNull(actionBar);
        this.healthBridge = Objects.requireNonNull(healthBridge);
        this.resourceManager = resourceManager;
        this.statManager = statManager;
        this.playerLookup = Objects.requireNonNull(playerLookup);
        this.activeLives = Objects.requireNonNull(activeLives);
        this.readyCheck = Objects.requireNonNull(readyCheck);
        this.heldSkillProbe = Objects.requireNonNull(heldSkillProbe);
        this.characterLookup = characterLookup != null ? characterLookup : id -> Optional.empty();
    }

    public static PaperHudBridge open(PaperCombat combat, PaperSkills skills) {
        Objects.requireNonNull(combat, "combat must not be null");
        Objects.requireNonNull(skills, "skills must not be null");
        CombatClock clock = combat.life.clock;
        ResourceManager resources = combat.plugin.getResourceManager();
        StatManager stats = combat.plugin.getStatManager();
        CharacterManager characters = combat.plugin.getCharacterManager();
        CombatSkillBridge skillBridge = skills.bridge();
        HudSnapshotCollector collector = new HudSnapshotCollector(resources, combat.life, skillBridge);
        ActionBarPublisher publisher = new ActionBarPublisher(clock);
        VanillaHealthBridge health = new VanillaHealthBridge(combat::managed, Bukkit::getPlayer);
        PaperHudBridge hud = new PaperHudBridge(
                clock,
                combat.life,
                collector,
                publisher,
                health,
                resources,
                stats,
                Bukkit::getPlayer,
                skills::activeLives,
                skills::isAdmitted,
                player -> {
                    int slot = player.getInventory().getHeldItemSlot();
                    ItemStack item = player.getInventory().getItemInMainHand();
                    String skillId = skills.heldSkill(player,item);
                    return new ActiveSkillProbe.HeldSkill(skillId, slot + 1);
                },
                characters == null ? id -> Optional.empty() : characters::getCached
        );
        try {
            hud.attachObservers();
            combat.plugin.getServer().getPluginManager().registerEvents(health, combat.plugin);
            hud.eventsRegistered = true;
            combat.hud = hud;
            return hud;
        } catch (RuntimeException ex) {
            hud.close();
            throw ex;
        }
    }

    void attachObservers() {
        if (resourceManager != null && resourceHandle == null) {
            resourceHandle = resourceManager.registerListenerAutoCloseable(new ResourceChangeListener() {
                @Override
                public void onResourceConsumed(UUID uuid, ResourceType type, double amount, double newCurrent) {
                    if (open) dirty.add(uuid);
                }

                @Override
                public void onResourceRestored(UUID uuid, ResourceType type, double amount, double newCurrent) {
                    if (open) dirty.add(uuid);
                }

                @Override
                public void onResourceMaxUpdated(UUID uuid, ResourceType type, double newMax, double newCurrent) {
                    if (open) dirty.add(uuid);
                }
            });
        }
        if (statManager != null && statObserver == null) {
            statObserver = (UUID uuid, CharacterStats previous, CharacterStats next) -> {
                if (open) dirty.add(uuid);
            };
            statManager.registerListener(statObserver);
        }
    }

    public void onLifeReady(Life life) {
        if (!open || life == null) return;
        actionBar.admit(life);
        healthBridge.setBridgeReady(life, true);
        dirty.add(life.id());
    }

    public void onLifePendingDeath(SessionKey key) {
        if (key == null) return;
        dirty.remove(key.uuid());
        Player player = playerLookup.apply(key.uuid());
        healthBridge.retire(key.uuid(), player);
        actionBar.retire(key.uuid());
    }

    public void onLifeRetired(Life life) {
        if (life == null) return;
        dirty.remove(life.id());
        Player player = playerLookup.apply(life.id());
        healthBridge.retire(life.id(), player);
        actionBar.retire(life);
    }

    public void onWorldTransition(Player player, Life previousLife) {
        if (previousLife != null) {
            onLifeRetired(previousLife);
        } else if (player != null) {
            healthBridge.deactivate(player);
            actionBar.retire(player.getUniqueId());
        }
    }

    public void offerAlert(Life life, HudThrottlePolicy.Alert alert) {
        if (!open || life == null || alert == null) return;
        actionBar.offerAlert(life, alert);
        dirty.add(life.id());
    }

    /**
     * Re-samples once after {@code syncMaxResources(CLAMP_CURRENT)} and flushes Vanilla hearts
     * immediately at the end of the gameplay transaction when alive (Q12 A).
     */
    public void flushHealthAfterMaxChange(Player player, Life life) {
        if (!open || player == null || life == null || !player.isOnline() || !readyCheck.test(life)) return;
        if (!combatLife.alive(life.session())) return;
        long now = clock.monotonicNanos();
        ActiveSkillProbe.HeldSkill held = heldSkillProbe.inspect(player);
        Optional<HudPlayerSnapshot> snapshot = collector.collect(life, true, held.skillId(), held.slot(), now);
        snapshot.ifPresent(s -> healthBridge.sync(player, s));
        dirty.add(life.id());
    }

    /**
     * Post-advance Main-Thread pump. Samples once per active life and delegates to
     * {@link VanillaHealthBridge} and {@link ActionBarPublisher}.
     */
    public void pump(long tick) {
        if (!open) return;
        long now = clock.monotonicNanos();
        for (Life life : activeLives.get()) {
            if (!open) break;
            if (!readyCheck.test(life)) continue;
            Player player = playerLookup.apply(life.id());
            if (player == null || !player.isOnline() || player.isDead()
                    || !player.getWorld().getUID().equals(life.world())) {
                continue;
            }
            ActiveSkillProbe.HeldSkill held = heldSkillProbe.inspect(player);
            Optional<HudPlayerSnapshot> snapshot = collector.collect(life, true, held.skillId(), held.slot(), now);
            if (snapshot.isEmpty()) continue;
            HudPlayerSnapshot s = snapshot.get();
            healthBridge.sync(player, s);
            syncXpBar(player);
            actionBar.publish(player, life, s, tick);
            dirty.remove(life.id());
        }
    }

    private void syncXpBar(Player player) {
        Optional<CharacterData> opt = characterLookup.apply(player.getUniqueId());
        if (opt.isEmpty()) return;
        CharacterData data = opt.get();
        int level = Math.max(0, data.getLevel());
        float progress;
        if (level >= XpProgression.LEVEL_CAP) {
            progress = 1.0f;
        } else {
            long required = XpProgression.requiredXp(Math.max(1, level));
            progress = required <= 0 ? 0.0f : (float) Math.max(0.0, Math.min(1.0, (double) data.getXp() / (double) required));
        }
        if (player.getLevel() != level) {
            player.setLevel(level);
        }
        if (Math.abs(player.getExp() - progress) > 1e-4f) {
            player.setExp(progress);
        }
    }

    public boolean isDirty(UUID playerId) {
        return dirty.contains(playerId);
    }

    public ActionBarPublisher actionBar() {
        return actionBar;
    }

    public VanillaHealthBridge healthBridge() {
        return healthBridge;
    }

    @Override
    public void close() {
        open = false;
        dirty.clear();
        if (resourceHandle != null) {
            try {
                resourceHandle.close();
            } catch (Exception ignored) {
            }
            resourceHandle = null;
        }
        if (statObserver != null && statManager != null) {
            statManager.unregisterListener(statObserver);
            statObserver = null;
        }
        if (eventsRegistered) {
            HandlerList.unregisterAll(healthBridge);
            eventsRegistered = false;
        }
        actionBar.close();
        healthBridge.close();
    }
}

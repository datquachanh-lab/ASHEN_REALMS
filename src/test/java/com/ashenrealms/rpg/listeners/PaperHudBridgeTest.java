package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.CombatClock;
import com.ashenrealms.rpg.combat.CombatMailbox;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.combat.ShieldGrant;
import com.ashenrealms.rpg.hud.ActionBarDecision;
import com.ashenrealms.rpg.hud.HudPlayerSnapshot;
import com.ashenrealms.rpg.hud.HudSnapshotCollector;
import com.ashenrealms.rpg.hud.HudThrottlePolicy;
import com.ashenrealms.rpg.resources.ResourceModifier;
import com.ashenrealms.rpg.resources.ResourceType;
import com.ashenrealms.rpg.skills.PaperBridgeHarness;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.stats.CharacterStats;
import com.ashenrealms.rpg.stats.ModifierOperation;
import com.ashenrealms.rpg.stats.StatManager;
import com.ashenrealms.rpg.stats.StatModifierSource;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;
import org.bukkit.NamespacedKey;
import org.bukkit.World;
import org.bukkit.attribute.AttributeInstance;
import org.bukkit.attribute.AttributeModifier;
import org.bukkit.entity.Player;
import org.junit.jupiter.api.Test;

import java.lang.reflect.Proxy;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicLong;

import static org.junit.jupiter.api.Assertions.*;

class PaperHudBridgeTest extends PaperBridgeHarness {

    private static final class PlayerSpy {
        final UUID id;
        UUID worldId;
        String worldName;
        boolean online = true;
        boolean dead = false;
        double health = 20.0;
        double absorption = 0.0;
        double healthScale = 20.0;
        boolean healthScaled = false;
        double baseMaxHealth = 40.0;
        final Map<NamespacedKey, AttributeModifier> modifiers = new HashMap<>();
        final List<String> actionBars = new ArrayList<>();
        final List<Thread> bukkitThreads = new ArrayList<>();
        int setHealthCalls = 0;
        int setAbsorptionCalls = 0;

        PlayerSpy(UUID id, UUID worldId, String worldName) {
            this.id = id;
            this.worldId = worldId;
            this.worldName = worldName;
        }

        World worldProxy() {
            return (World) Proxy.newProxyInstance(getClass().getClassLoader(), new Class[]{World.class}, (p, m, args) -> {
                bukkitThreads.add(Thread.currentThread());
                return switch (m.getName()) {
                    case "getUID" -> worldId;
                    case "getName" -> worldName;
                    default -> throw new AssertionError("Unexpected World method: " + m);
                };
            });
        }

        AttributeInstance maxHealthProxy() {
            return (AttributeInstance) Proxy.newProxyInstance(getClass().getClassLoader(), new Class[]{AttributeInstance.class}, (p, m, args) -> {
                bukkitThreads.add(Thread.currentThread());
                return switch (m.getName()) {
                    case "getBaseValue" -> baseMaxHealth;
                    case "setBaseValue" -> {
                        baseMaxHealth = (double) args[0];
                        yield null;
                    }
                    case "getValue" -> {
                        double delta = modifiers.values().stream().mapToDouble(AttributeModifier::getAmount).sum();
                        yield baseMaxHealth + delta;
                    }
                    case "getModifiers" -> List.copyOf(modifiers.values());
                    case "getModifier" -> modifiers.get(args[0]);
                    default -> throw new AssertionError("Unexpected AttributeInstance method: " + m);
                };
            });
        }

        Player playerProxy() {
            World world = worldProxy();
            return (Player) Proxy.newProxyInstance(getClass().getClassLoader(), new Class[]{Player.class}, (p, m, args) -> {
                bukkitThreads.add(Thread.currentThread());
                return switch (m.getName()) {
                    case "getUniqueId" -> id;
                    case "isOnline" -> online;
                    case "isDead" -> dead;
                    case "getWorld" -> world;
                    case "getHealth" -> health;
                    case "setHealth" -> {
                        health = (double) args[0];
                        setHealthCalls++;
                        yield null;
                    }
                    case "getAbsorptionAmount" -> absorption;
                    case "setAbsorptionAmount" -> {
                        absorption = (double) args[0];
                        setAbsorptionCalls++;
                        yield null;
                    }
                    case "getHealthScale" -> healthScale;
                    case "setHealthScale" -> {
                        healthScale = (double) args[0];
                        yield null;
                    }
                    case "isHealthScaled" -> healthScaled;
                    case "setHealthScaled" -> {
                        healthScaled = (boolean) args[0];
                        yield null;
                    }
                    case "sendActionBar" -> {
                        if (args[0] instanceof Component c) {
                            actionBars.add(PlainTextComponentSerializer.plainText().serialize(c));
                        }
                        yield null;
                    }
                    default -> throw new AssertionError("Unexpected Player method: " + m);
                };
            });
        }
    }

    @Test
    void postAdvancePumpReadsOnceAndWorkerCallbacksNeverTouchBukkit() throws Exception {
        var nowNanos = new AtomicLong(0L);
        CombatClock fakeClock = new CombatClock(nowNanos::get);
        PlayerSpy spy = new PlayerSpy(caster.id(), caster.world(), "floor_01_valthera");
        spy.health = 10.0;
        Player player = spy.playerProxy();
        StatManager stats = new StatManager(null, null, null);
        CombatMailbox mailbox = new CombatMailbox();
        HudSnapshotCollector collector = new HudSnapshotCollector(pools, combatLife, skills);
        ActionBarPublisher publisher = new ActionBarPublisher(fakeClock);
        VanillaHealthBridge health = new VanillaHealthBridge(w -> PaperCombat.managedWorld(w.getName(), List.of()), id -> id.equals(caster.id()) ? player : null, p -> spy.maxHealthProxy());
        AtomicBoolean ready = new AtomicBoolean(true);

        PaperHudBridge hud = new PaperHudBridge(
                fakeClock, combatLife, collector, publisher, health, pools, stats,
                id -> id.equals(caster.id()) ? player : null,
                () -> List.of(caster),
                l -> ready.get() && l.equals(caster),
                p -> PaperHudBridge.ActiveSkillProbe.HeldSkill.NONE
        );
        hud.attachObservers();
        hud.onLifeReady(caster);

        Thread mainThread = Thread.currentThread();
        spy.bukkitThreads.clear();

        try (var worker = Executors.newSingleThreadExecutor(r -> new Thread(r, "ashen-db-worker"))) {
            worker.submit(() -> {
                pools.consume(caster.id(), ResourceType.MP, 5);
                stats.recalculateUnassigned(caster.id(), caster.session().sessionEpoch());
            }).get();
        }
        assertTrue(spy.bukkitThreads.isEmpty(), "Worker callbacks must not touch Bukkit");
        assertTrue(hud.isDirty(caster.id()));

        mailbox.drain();
        combatLife.tick();
        skills.advance();
        hud.pump(1L);

        assertFalse(hud.isDirty(caster.id()));
        assertTrue(spy.bukkitThreads.stream().allMatch(t -> t == mainThread));
        assertEquals(1, publisher.telemetry().actionBarSends());
        assertEquals(1, health.telemetry().healthWrites());

        hud.close();
        hud.close();
        pools.consume(caster.id(), ResourceType.MP, 1);
        assertFalse(hud.isDirty(caster.id()));
    }

    @Test
    void profileWithoutTrainingHintRenewsReadingOnlyForCurrentSessionAndWorld() {
        var now = new AtomicLong();
        var bar = new ActionBarPublisher(new CombatClock(now::get));
        var spy = new PlayerSpy(caster.id(), caster.world(), "floor_01_valthera");
        var player = spy.playerProxy();
        var initial = new HudSnapshotCollector(pools, combatLife, skills)
                .collect(caster, true, "", 0, 0).orElseThrow();
        bar.admit(caster);
        bar.readingProfile(new SessionKey(caster.id(), caster.session().sessionEpoch()+1), caster.world());
        bar.readingProfile(caster.session(), java.util.UUID.randomUUID());
        bar.publish(player, caster, initial, 0);
        assertTrue(spy.actionBars.getLast().startsWith("HP "));
        bar.readingProfile(caster.session(), caster.world());
        now.set(200_000_000L);
        bar.publish(player, caster, initial, 4);
        assertEquals("", spy.actionBars.getLast());
        now.set(8_000_000_000L);
        bar.readingProfile(caster.session(), caster.world());
        now.set(10_000_000_000L);
        bar.publish(player, caster, initial, 200);
        assertEquals("", spy.actionBars.getLast());
        now.set(18_000_000_000L);
        bar.publish(player, caster, initial, 360);
        assertTrue(spy.actionBars.getLast().startsWith("HP "));
    }

    @Test
    void readingClearsOnceThenRestoresLatestPoolsAtDeadline() {
        var now = new AtomicLong();
        var bar = new ActionBarPublisher(new CombatClock(now::get));
        var spy = new PlayerSpy(caster.id(), caster.world(), "floor_01_valthera");
        var player = spy.playerProxy();
        var collector = new HudSnapshotCollector(pools, combatLife, skills);
        var initial = collector.collect(caster, true, "", 0, 0).orElseThrow();
        bar.admit(caster);
        bar.publish(player, caster, initial, 0);
        bar.readingChat(caster);
        assertFalse(bar.publish(player, caster, initial, 0).shouldSend());
        now.set(200_000_000L);
        assertTrue(bar.publish(player, caster, initial, 4).shouldSend());
        assertEquals("", spy.actionBars.getLast());
        now.set(9_999_999_999L);
        assertFalse(bar.publish(player, caster, initial, 199).shouldSend());
        pools.consume(caster.id(), ResourceType.MP, 5);
        var latest = collector.collect(caster, true, "", 0, 0).orElseThrow();
        now.incrementAndGet();
        bar.publish(player, caster, latest, 200);
        assertEquals(com.ashenrealms.rpg.hud.ActionBarFormatter.format(latest).text(), spy.actionBars.getLast());
        assertEquals(3, spy.actionBars.size());
    }

    @Test
    void readingYieldsToAlertsShieldsAndCombat() {
        var now = new AtomicLong();
        var bar = new ActionBarPublisher(new CombatClock(now::get));
        var spy = new PlayerSpy(caster.id(), caster.world(), "floor_01_valthera");
        var player = spy.playerProxy();
        var collector = new HudSnapshotCollector(pools, combatLife, skills);
        bar.admit(caster);
        bar.readingChat(caster);
        bar.offerAlert(caster, new HudThrottlePolicy.Alert(3, "BOSS", 300_000_000L));
        bar.publish(player, caster, collector.collect(caster, true, "", 0, 0).orElseThrow(), 0);
        assertEquals("BOSS", spy.actionBars.getLast());
        now.set(400_000_000L);
        combatLife.grantShield(caster.session(), new ShieldGrant("ward", 5, 10_000_000_000L));
        bar.publish(player, caster, collector.collect(caster, true, "", 0, 0).orElseThrow(), 8);
        assertTrue(spy.actionBars.getLast().contains("(+5)"));
        now.set(600_000_000L);
        combatLife.tag(caster.session());
        bar.publish(player, caster, collector.collect(caster, true, "", 0, 0).orElseThrow(), 12);
        assertTrue(spy.actionBars.getLast().contains("COMBAT"));
    }

    @Test
    void readingWindowDoesNotSurviveRetirementOrCrossSessions() {
        var bar = new ActionBarPublisher(new CombatClock(() -> 0L));
        var spy = new PlayerSpy(caster.id(), caster.world(), "floor_01_valthera");
        var snapshot = new HudSnapshotCollector(pools, combatLife, skills)
                .collect(caster, true, "", 0, 0).orElseThrow();
        bar.admit(caster);
        bar.readingChat(caster);
        bar.retire(caster);
        bar.admit(caster);
        bar.readingChat(new Life(new SessionKey(caster.id(), caster.session().sessionEpoch()+1), 1, caster.world()));
        bar.publish(spy.playerProxy(), caster, snapshot, 1);
        assertTrue(spy.actionBars.getLast().startsWith("HP "));
    }

    @Test
    void panelClearsIdlePoolsOnceAndRestoresLatestHealthWithoutStealingAlerts() {
        var now = new AtomicLong();
        var panel = new java.util.concurrent.atomic.AtomicBoolean();
        var bar = new ActionBarPublisher(new CombatClock(now::get), p -> panel.get());
        var spy = new PlayerSpy(caster.id(), caster.world(), "floor_01_valthera");
        Player player = spy.playerProxy();
        var collector = new HudSnapshotCollector(pools, combatLife, skills);
        bar.admit(caster);
        var first = collector.collect(caster, true, "", 0, 0).orElseThrow();
        bar.publish(player, caster, first, 0);
        assertTrue(spy.actionBars.getLast().startsWith("HP "));
        panel.set(true);
        now.set(200_000_000L);
        bar.publish(player, caster, first, 4);
        assertEquals("", spy.actionBars.getLast());
        now.set(2_000_000_000L);
        pools.consume(caster.id(), ResourceType.HP, 10);
        var latest = collector.collect(caster, true, "", 0, now.get()).orElseThrow();
        assertFalse(bar.publish(player, caster, latest, 40).shouldSend());
        assertEquals(2, spy.actionBars.size());
        bar.offerAlert(caster, new HudThrottlePolicy.Alert(3, "BOSS", 2_500_000_000L));
        now.set(2_200_000_000L);
        bar.publish(player, caster, latest, 44);
        assertEquals("BOSS", spy.actionBars.getLast());
        now.set(2_600_000_000L);
        bar.publish(player, caster, latest, 52);
        assertEquals("", spy.actionBars.getLast());
        panel.set(false);
        now.set(2_800_000_000L);
        bar.publish(player, caster, latest, 56);
        assertEquals(com.ashenrealms.rpg.hud.ActionBarFormatter.format(latest).text(), spy.actionBars.getLast());
        assertNotEquals(spy.actionBars.getFirst(), spy.actionBars.getLast());
    }

    @Test
    void actionBarPublisherAvoidsComponentAllocationsWhenUnchangedOrThrottled() {
        var nowNanos = new AtomicLong(0L);
        CombatClock fakeClock = new CombatClock(nowNanos::get);
        PlayerSpy spy = new PlayerSpy(caster.id(), caster.world(), "floor_01_valthera");
        spy.health = 10.0;
        Player player = spy.playerProxy();
        HudSnapshotCollector collector = new HudSnapshotCollector(pools, combatLife, skills);
        ActionBarPublisher publisher = new ActionBarPublisher(fakeClock);
        publisher.admit(caster);

        HudPlayerSnapshot s1 = collector.collect(caster, true, "", 0, 0).orElseThrow();
        assertEquals(ActionBarDecision.Reason.CHANGED, publisher.publish(player, caster, s1, 0).reason());
        assertEquals(1, publisher.telemetry().componentAllocations());
        assertEquals(1, publisher.telemetry().actionBarSends());

        // Same tick burst -> throttled, 0 Component allocation
        pools.consume(caster.id(), ResourceType.HP, 10);
        HudPlayerSnapshot s2 = collector.collect(caster, true, "", 0, 0).orElseThrow();
        assertEquals(ActionBarDecision.Reason.SKIPPED_THROTTLED, publisher.publish(player, caster, s2, 0).reason());
        assertEquals(1, publisher.telemetry().componentAllocations());

        // Next poll interval (200 ms) -> sends updated HUD
        nowNanos.set(200_000_000L);
        assertEquals(ActionBarDecision.Reason.CHANGED, publisher.publish(player, caster, s2, 4).reason());
        assertEquals(2, publisher.telemetry().componentAllocations());

        // Idle before 1.5s TTL -> 0 Component allocation
        nowNanos.addAndGet(1_499_000_000L);
        assertEquals(ActionBarDecision.Reason.SKIPPED_UNCHANGED, publisher.publish(player, caster, s2, 33).reason());
        assertEquals(2, publisher.telemetry().componentAllocations());

        // At 1.5s TTL -> 1 TTL resend
        nowNanos.addAndGet(1_000_000L);
        assertEquals(ActionBarDecision.Reason.TTL_REFRESH, publisher.publish(player, caster, s2, 34).reason());
        assertEquals(3, publisher.telemetry().componentAllocations());

        // Priority Alert replaces HUD until expiry, then restores latest HUD
        publisher.offerAlert(caster, new HudThrottlePolicy.Alert(5, "BOSS PHASE", nowNanos.get() + 500_000_000L));
        nowNanos.addAndGet(200_000_000L);
        assertEquals(ActionBarDecision.Reason.ALERT, publisher.publish(player, caster, s2, 38).reason());
        assertEquals("BOSS PHASE", spy.actionBars.getLast());

        nowNanos.addAndGet(300_000_000L);
        assertEquals(ActionBarDecision.Reason.CHANGED, publisher.publish(player, caster, s2, 44).reason());
        assertTrue(spy.actionBars.getLast().startsWith("HP "));
    }

    @Test
    void vanillaHealthBridgeProjectsTinyHpShieldCapAndMaxHpChanges() {
        var nowNanos = new AtomicLong(0L);
        CombatClock fakeClock = new CombatClock(nowNanos::get);
        PlayerSpy spy = new PlayerSpy(caster.id(), caster.world(), "floor_01_valthera");
        spy.health = 10.0;
        Player player = spy.playerProxy();
        StatManager stats = new StatManager(null, null, null);
        CharacterStats initial = stats.recalculateUnassigned(caster.id());
        pools.initializeOrSync(caster.id(), initial);

        HudSnapshotCollector collector = new HudSnapshotCollector(pools, combatLife, skills);
        ActionBarPublisher publisher = new ActionBarPublisher(fakeClock);
        VanillaHealthBridge health = new VanillaHealthBridge(w -> PaperCombat.managedWorld(w.getName(), List.of()), id -> id.equals(caster.id()) ? player : null, p -> spy.maxHealthProxy());
        PaperHudBridge hud = new PaperHudBridge(
                fakeClock, combatLife, collector, publisher, health, pools, stats,
                id -> id.equals(caster.id()) ? player : null,
                () -> List.of(caster),
                l -> l.equals(caster),
                p -> PaperHudBridge.ActiveSkillProbe.HeldSkill.NONE
        );
        hud.onLifeReady(caster);

        double maxHp = pools.getMax(caster.id(), ResourceType.HP);
        pools.applyLossUpToCurrent(caster.id(), ResourceType.HP, maxHp - 0.001);
        combatLife.grantShield(caster.session(), new ShieldGrant("ward", 0.45 * maxHp, 10_000_000_000L));
        hud.pump(1L);

        assertEquals(0.5, spy.health, 1e-6);
        assertEquals(9.0, spy.absorption, 1e-6);

        // MaxHP increases -> syncMaxResources + immediate flushHealthAfterMaxChange
        var mod = new ResourceModifier("buff-hp", StatModifierSource.BUFF, ResourceType.HP, ModifierOperation.FLAT, 100.0);
        var updated = CharacterStats.calculate(caster.id(), initial.getBaseStats(), List.of(), List.of(mod), null);
        pools.syncMaxResources(caster.id(), updated);
        hud.flushHealthAfterMaxChange(player, caster);
        assertEquals(20.0 * (0.45 * maxHp) / (maxHp + 100.0), spy.absorption, 1e-6);

        // Missing snapshot -> 0 additional setHealth calls
        int writesBefore = spy.setHealthCalls;
        pools.remove(caster.id());
        hud.pump(2L);
        assertEquals(writesBefore, spy.setHealthCalls);
    }

    @Test
    void worldTransitionRestoresOwnedAttributesWithoutRemovingForeignModifiers() {
        var nowNanos = new AtomicLong(0L);
        CombatClock fakeClock = new CombatClock(nowNanos::get);
        PlayerSpy spy = new PlayerSpy(caster.id(), caster.world(), "floor_01_valthera");
        NamespacedKey foreignKey = new NamespacedKey("otherplugin", "vitality");
        spy.modifiers.put(foreignKey, new AttributeModifier(foreignKey, 4.0, AttributeModifier.Operation.ADD_NUMBER));
        spy.baseMaxHealth = 30.0;
        spy.healthScale = 24.0;
        spy.healthScaled = false;
        spy.absorption = 2.0;

        Player player = spy.playerProxy();
        HudSnapshotCollector collector = new HudSnapshotCollector(pools, combatLife, skills);
        VanillaHealthBridge health = new VanillaHealthBridge(w -> PaperCombat.managedWorld(w.getName(), List.of()), id -> id.equals(caster.id()) ? player : null, p -> spy.maxHealthProxy());
        health.setBridgeReady(caster, true);

        HudPlayerSnapshot snap = collector.collect(caster, true, "", 0, 0).orElseThrow();
        health.sync(player, snap);
        assertTrue(health.isActive(caster.id()));
        assertEquals(20.0, spy.baseMaxHealth + 4.0, 1e-6);
        assertEquals(20.0, spy.healthScale, 1e-6);
        assertTrue(spy.healthScaled);
        assertTrue(spy.modifiers.containsKey(foreignKey));

        int writesAfterFirst = spy.setHealthCalls;
        health.sync(player, snap);
        assertEquals(writesAfterFirst, spy.setHealthCalls, "Unchanged health must not call setHealth again");

        // Leave managed RPG world -> restore captured attributes, keep foreign modifier
        spy.worldName = "world";
        spy.worldId = UUID.randomUUID();
        health.sync(player, snap);
        assertFalse(health.isActive(caster.id()));
        assertEquals(30.0, spy.baseMaxHealth, 1e-6);
        assertEquals(24.0, spy.healthScale, 1e-6);
        assertFalse(spy.healthScaled);
        assertEquals(2.0, spy.absorption, 1e-6);
        assertTrue(spy.modifiers.containsKey(foreignKey));
    }

    @Test
    void partialRollbackAndShutdownCloseHudBeforeSkillsAndCombat() {
        var nowNanos = new AtomicLong(0L);
        CombatClock fakeClock = new CombatClock(nowNanos::get);
        PlayerSpy spy = new PlayerSpy(caster.id(), caster.world(), "floor_01_valthera");
        spy.baseMaxHealth = 26.0;
        Player player = spy.playerProxy();
        StatManager stats = new StatManager(null, null, null);
        HudSnapshotCollector collector = new HudSnapshotCollector(pools, combatLife, skills);
        ActionBarPublisher publisher = new ActionBarPublisher(fakeClock);
        VanillaHealthBridge health = new VanillaHealthBridge(w -> PaperCombat.managedWorld(w.getName(), List.of()), id -> id.equals(caster.id()) ? player : null, p -> spy.maxHealthProxy());

        PaperHudBridge hud = new PaperHudBridge(
                fakeClock, combatLife, collector, publisher, health, pools, stats,
                id -> id.equals(caster.id()) ? player : null,
                () -> List.of(caster),
                l -> l.equals(caster),
                p -> PaperHudBridge.ActiveSkillProbe.HeldSkill.NONE
        );
        hud.attachObservers();
        hud.onLifeReady(caster);
        hud.pump(1L);
        assertTrue(health.isActive(caster.id()));

        hud.close();
        hud.close(); // idempotent double close
        assertFalse(health.isActive(caster.id()));
        assertEquals(26.0, spy.baseMaxHealth, 1e-6);

        int sendsAfterClose = spy.actionBars.size();
        int healthAfterClose = spy.setHealthCalls;
        hud.pump(2L);
        assertEquals(sendsAfterClose, spy.actionBars.size());
        assertEquals(healthAfterClose, spy.setHealthCalls);
    }
}

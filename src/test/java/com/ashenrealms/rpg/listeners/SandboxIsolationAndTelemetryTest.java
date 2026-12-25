package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.CombatClock;
import com.ashenrealms.rpg.combat.CombatMailbox;
import com.ashenrealms.rpg.combat.ShieldGrant;
import com.ashenrealms.rpg.hud.HudSnapshotCollector;
import com.ashenrealms.rpg.resources.ResourceType;
import com.ashenrealms.rpg.skills.PaperBridgeHarness;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.stats.StatManager;
import net.kyori.adventure.text.Component;
import org.bukkit.World;
import org.bukkit.attribute.AttributeInstance;
import org.bukkit.entity.Player;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.io.IOException;
import java.lang.reflect.Proxy;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicLong;

import static org.junit.jupiter.api.Assertions.*;

class SandboxIsolationAndTelemetryTest extends PaperBridgeHarness {

    private static boolean isAliasedToProtected(Path candidate, Path protectedRoot) throws IOException {
        Path normCandidate = candidate.toAbsolutePath().normalize();
        Path normProtected = protectedRoot.toAbsolutePath().normalize();
        if (normCandidate.startsWith(normProtected) || normProtected.startsWith(normCandidate)) {
            return true;
        }
        if (Files.exists(candidate) && Files.exists(protectedRoot)) {
            return Files.isSameFile(candidate, protectedRoot);
        }
        return false;
    }

    @Test
    void preflightRejectsProtectedPathAliasAndProbesWorldAndArenaPolicies(@TempDir Path tempRoot) throws IOException {
        Path protectedTemplate = tempRoot.resolve("test_runtime_server");
        Path protectedDb = protectedTemplate.resolve("plugins/AshenRPG/ashen_realms.db");
        Files.createDirectories(protectedDb.getParent());
        Files.writeString(protectedDb, "protected-fixture");

        Path isolatedSandbox = tempRoot.resolve(".runtime_sandbox/wp06_isolated");
        Files.createDirectories(isolatedSandbox.resolve("plugins/AshenRPG"));

        assertTrue(isAliasedToProtected(protectedDb, protectedTemplate));
        assertTrue(isAliasedToProtected(protectedTemplate.resolve("plugins/../plugins/AshenRPG/ashen_realms.db"), protectedTemplate));
        assertFalse(isAliasedToProtected(isolatedSandbox.resolve("plugins/AshenRPG/ashen_realms.db"), protectedTemplate));

        // World positive/negative probes (WP06-R06)
        assertTrue(PaperCombat.managedWorld("world_eternal_nexus", List.of()));
        assertTrue(PaperCombat.managedWorld("floor_01_valthera", List.of()));
        assertFalse(PaperCombat.managedWorld("world", List.of()));

        // Arena / duel policy probes
        assertFalse(PaperCombat.Contributions.permitsArenaBlink(true, List.of(PaperCombat.DestinationDecision.UNKNOWN)));
        assertFalse(PaperCombat.Contributions.permitsArenaBlink(true, List.of(
                PaperCombat.DestinationDecision.ALLOW, PaperCombat.DestinationDecision.DENY)));
        assertTrue(PaperCombat.Contributions.permitsArenaBlink(true, List.of(PaperCombat.DestinationDecision.ALLOW)));
    }

    @Test
    void simulatedTwoPlayerTelemetryMeetsQ21IdleBurstAndLatencyBudgets() {
        var nowNanos = new AtomicLong(0L);
        CombatClock fakeClock = new CombatClock(nowNanos::get);
        StatManager stats = new StatManager(null, null, null);
        CombatMailbox mailbox = new CombatMailbox();
        HudSnapshotCollector collector = new HudSnapshotCollector(pools, combatLife, skills);
        ActionBarPublisher publisher = new ActionBarPublisher(fakeClock);

        double[] hp1 = {10.0};
        double[] hp2 = {10.0};
        double[] abs1 = {0.0};
        double[] abs2 = {0.0};
        Player p1 = fakePlayer(caster.id(), caster.world(), "floor_01_valthera", hp1, abs1);
        Player p2 = fakePlayer(defender.id(), defender.world(), "floor_01_valthera", hp2, abs2);
        AttributeInstance attr1 = fakeMaxHealth();
        AttributeInstance attr2 = fakeMaxHealth();

        VanillaHealthBridge health = new VanillaHealthBridge(
                w -> PaperCombat.managedWorld(w.getName(), List.of()),
                id -> id.equals(caster.id()) ? p1 : id.equals(defender.id()) ? p2 : null,
                p -> p == p1 ? attr1 : attr2
        );
        PaperHudBridge hud = new PaperHudBridge(
                fakeClock, combatLife, collector, publisher, health, pools, stats,
                id -> id.equals(caster.id()) ? p1 : id.equals(defender.id()) ? p2 : null,
                () -> List.of(caster, defender),
                l -> l.equals(caster) || l.equals(defender),
                p -> PaperHudBridge.ActiveSkillProbe.HeldSkill.NONE
        );
        hud.attachObservers();
        hud.onLifeReady(caster);
        hud.onLifeReady(defender);

        // Warmup tick 0
        mailbox.drain();
        combatLife.tick();
        skills.advance();
        hud.pump(0L);

        // Phase 1: Idle 10 seconds (200 ticks, 50ms/tick) -> <= 1.0 send/player/s, 0 excess Component allocations
        long idleStartSends = publisher.telemetry().actionBarSends();
        long idleStartAllocs = publisher.telemetry().componentAllocations();
        for (int t = 1; t <= 200; t++) {
            nowNanos.addAndGet(50_000_000L);
            hud.pump(t);
        }
        long idleSends = publisher.telemetry().actionBarSends() - idleStartSends;
        long idleAllocs = publisher.telemetry().componentAllocations() - idleStartAllocs;
        double idleSendRate = idleSends / (2.0 * 10.0);
        assertEquals(idleSends, idleAllocs, "Every Component allocation must correspond to an actual send");
        assertTrue(idleSendRate <= 1.0, "Idle send rate exceeded 1.0/player/s: " + idleSendRate);

        // Phase 2: Burst 5 seconds (100 ticks) with resource mutations every tick -> <= 5.0 send/player/s, p95 <= 50 ms
        long burstStartSends = publisher.telemetry().actionBarSends();
        List<Long> latenciesMs = new ArrayList<>();
        for (int t = 201; t <= 300; t++) {
            nowNanos.addAndGet(50_000_000L);
            pools.consume(caster.id(), ResourceType.MP, 0.25);
            pools.consume(defender.id(), ResourceType.STA, 0.25);
            if (t % 20 == 0) {
                combatLife.grantShield(caster.session(), new ShieldGrant("ward", 10.0, nowNanos.get() + 5_000_000_000L));
            }
            long beforeSend = publisher.telemetry().actionBarSends();
            long t0 = System.nanoTime();
            hud.pump(t);
            long t1 = System.nanoTime();
            if (publisher.telemetry().actionBarSends() > beforeSend) {
                latenciesMs.add((t1 - t0) / 1_000_000L);
            }
        }
        long burstSends = publisher.telemetry().actionBarSends() - burstStartSends;
        double burstSendRate = burstSends / (2.0 * 5.0);
        assertTrue(burstSendRate <= 5.0, "Burst send rate exceeded 5.0/player/s: " + burstSendRate);
        assertFalse(latenciesMs.isEmpty());
        latenciesMs.sort(Long::compareTo);
        long p95LatencyMs = latenciesMs.get((int) Math.floor(0.95 * (latenciesMs.size() - 1)));
        assertTrue(p95LatencyMs <= 50L, "p95 latency exceeded 50ms: " + p95LatencyMs);

        System.out.printf("SIMULATED_TELEMETRY idleSendPerPlayerPerSec=%.2f idleSends=%d idleAllocs=%d burstSendPerPlayerPerSec=%.2f burstSends=%d p95LatencyMs=%d%n",
                idleSendRate, idleSends, idleAllocs, burstSendRate, burstSends, p95LatencyMs);

        hud.close();
    }

    @Test
    void tenFinal10UnitGroupsArePresentOnTestClasspath() throws ClassNotFoundException {
        List<String> requiredClasses = List.of(
                "com.ashenrealms.rpg.stats.Wp04DamageCalculatorTest",
                "com.ashenrealms.rpg.combat.Wp04CombatClockTest",
                "com.ashenrealms.rpg.skills.ClassKitsTest",
                "com.ashenrealms.rpg.combat.Wp04ShieldTest",
                "com.ashenrealms.rpg.skills.SoloKitsTest",
                "com.ashenrealms.rpg.combat.Wp04CombatBridgeTest",
                "com.ashenrealms.rpg.skills.SkillCoreTest",
                "com.ashenrealms.rpg.combat.Wp04PoiseTest",
                "com.ashenrealms.rpg.character.Wp04CombatLifecycleTest",
                "com.ashenrealms.rpg.AshenCommandTest",
                "com.ashenrealms.rpg.listeners.SkillHotbarAdapterTest"
        );
        for (String name : requiredClasses) {
            assertNotNull(Class.forName(name, false, getClass().getClassLoader()), "Missing baseline class: " + name);
        }
    }

    private static AttributeInstance fakeMaxHealth() {
        double[] base = {20.0};
        return (AttributeInstance) Proxy.newProxyInstance(SandboxIsolationAndTelemetryTest.class.getClassLoader(),
                new Class[]{AttributeInstance.class}, (p, m, args) -> switch (m.getName()) {
                    case "getBaseValue", "getValue" -> base[0];
                    case "setBaseValue" -> {
                        base[0] = (double) args[0];
                        yield null;
                    }
                    default -> throw new AssertionError(m);
                });
    }

    private static Player fakePlayer(UUID id, UUID worldId, String worldName, double[] hp, double[] abs) {
        double[] scale = {20.0};
        boolean[] scaled = {false};
        World world = (World) Proxy.newProxyInstance(SandboxIsolationAndTelemetryTest.class.getClassLoader(),
                new Class[]{World.class}, (p, m, args) -> switch (m.getName()) {
                    case "getUID" -> worldId;
                    case "getName" -> worldName;
                    default -> throw new AssertionError(m);
                });
        return (Player) Proxy.newProxyInstance(SandboxIsolationAndTelemetryTest.class.getClassLoader(),
                new Class[]{Player.class}, (p, m, args) -> switch (m.getName()) {
                    case "getUniqueId" -> id;
                    case "isOnline" -> true;
                    case "isDead" -> false;
                    case "getWorld" -> world;
                    case "getHealth" -> hp[0];
                    case "setHealth" -> {
                        hp[0] = (double) args[0];
                        yield null;
                    }
                    case "getAbsorptionAmount" -> abs[0];
                    case "setAbsorptionAmount" -> {
                        abs[0] = (double) args[0];
                        yield null;
                    }
                    case "getHealthScale" -> scale[0];
                    case "setHealthScale" -> {
                        scale[0] = (double) args[0];
                        yield null;
                    }
                    case "isHealthScaled" -> scaled[0];
                    case "setHealthScaled" -> {
                        scaled[0] = (boolean) args[0];
                        yield null;
                    }
                    case "sendActionBar" -> {
                        assertInstanceOf(Component.class, args[0]);
                        yield null;
                    }
                    default -> throw new AssertionError(m);
                });
    }
}

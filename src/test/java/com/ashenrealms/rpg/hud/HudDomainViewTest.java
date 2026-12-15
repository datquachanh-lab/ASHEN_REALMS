package com.ashenrealms.rpg.hud;

import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.resources.*;
import com.ashenrealms.rpg.skills.*;
import com.ashenrealms.rpg.stats.*;
import java.lang.reflect.Field;
import java.util.*;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.Test;
import static com.ashenrealms.rpg.resources.ResourceType.*;
import static org.junit.jupiter.api.Assertions.*;

class HudDomainViewTest extends PaperBridgeHarness {
    private final AtomicInteger reads = new AtomicInteger();
    private final HudSnapshotCollector collector = new HudSnapshotCollector(id -> {
        reads.incrementAndGet();
        return pools.getSnapshot(id);
    }, combatLife, skills);

    private HudPlayerSnapshot sample(long now) {
        return collector.collect(defender, true, "elven_focus", 6, now).orElseThrow();
    }

    private static Object privateField(Object object, String name) throws ReflectiveOperationException {
        Field field = object.getClass().getDeclaredField(name);
        field.setAccessible(true);
        return field.get(object);
    }

    @Test void samplingAcrossDeadlinesDoesNotAdvanceExpireNotifyOrRefill() throws ReflectiveOperationException {
        var actor = new SkillPorts.Actor(defender, "vanguard", "high_elf", 1, 100, 100, 0, Map.of());
        skills.casts().start(actor, 6, "elven_focus").orElseThrow();
        legacy(defender, 1, 10000);
        assertEquals(0, value(defender, POISE));
        long end = 8_000_000_000L;
        var effects = skills.casts().executor().effects();
        effects.buff(new ActiveEffectRegistry.Key(defender, defender.id(), ActiveEffectRegistry.Kind.TEMP_BUFF, "wall"), .35, 8, false);
        effects.buff(new ActiveEffectRegistry.Key(caster, defender.id(), ActiveEffectRegistry.Kind.MARK, "control-ROOT"), 1, 8, true);
        combatLife.applyControl(defender.session(), new CcInput(CcInput.Kind.ROOT, end, false, 0, 0));
        combatLife.grantShield(defender.session(), new ShieldGrant("ward", 10, end));
        var notices = new AtomicInteger();
        combatLife.shields().observe(n -> notices.incrementAndGet());
        for (long now : new long[]{end - 1, end, end + 1}) {
            int before = reads.get();
            var view = sample(now);
            assertEquals(view, sample(now));
            assertEquals(before + 2, reads.get());
            boolean active = now < end;
            assertEquals(active ? 10 : 0, view.combat().shieldTotal());
            assertEquals(active, view.cooldown().focusReady());
            assertEquals(0, view.cooldown().focusCooldownRemainingNanos());
            assertEquals(active ? 1 : 0, view.buffs().wallRemainingNanos());
            assertEquals(active ? 1 : 0, view.combat().rootRemainingNanos());
            assertEquals(active, effects.peekEffects(defender, now).containsKey("control-ROOT"));
            assertEquals(0, value(defender, POISE));
        }
        // Sampling an earlier instant still sees each stored deadline: none was removed by a peek.
        assertTrue(effects.peekEffects(defender, end - 1).containsKey("control-ROOT"));
        assertTrue(sample(end - 1).cooldown().focusReady());
        assertEquals(1, sample(end - 1).buffs().wallRemainingNanos());
        assertEquals(10, sample(end - 1).combat().shieldTotal());
        assertEquals(0, notices.get());
        Object cooldowns = privateField(skills.casts(), "cooldowns");
        Map<?,?> windows = (Map<?,?>) privateField(cooldowns, "windows");
        int original = windows.size();
        assertFalse(windows.containsKey(caster.id()));
        skills.casts().peekCooldownView(caster.session(), "shadow_step", 3, end);
        assertEquals(original, windows.size());
        ticks(8);
        combatLife.tick();
        assertEquals(1, notices.get());
        assertEquals(pools.getMax(defender.id(), POISE), value(defender, POISE));
        assertEquals(22_000_000_000L, sample(end).cooldown().focusCooldownRemainingNanos());
        assertEquals(0, sample(end - 1).buffs().wallRemainingNanos());
    }

    @Test void directControlsKeepIndependentDeadlinesAfterDiminishingReturns() {
        var key = defender.session();
        assertEquals(20, combatLife.applyControl(key, new CcInput(CcInput.Kind.ROOT, 20, false, 0, 0)).effectiveDuration());
        assertEquals(5, combatLife.applyControl(key, new CcInput(CcInput.Kind.HARD_CC, 10, false, 0, 0)).effectiveDuration());
        assertEquals(1, combatLife.applyControl(key, new CcInput(CcInput.Kind.ROOT, 4, false, 0, 0)).effectiveDuration());
        assertEquals(0, combatLife.applyControl(key, new CcInput(CcInput.Kind.HARD_CC, 80, false, 0, 0)).effectiveDuration());
        assertEquals(1, sample(4).combat().stunRemainingNanos());
        assertEquals(0, sample(5).combat().stunRemainingNanos());
        assertEquals(15, sample(5).combat().rootRemainingNanos());
        assertTrue(sample(5).combat().ccImmuneRemainingNanos() > 0);
        assertEquals(0, sample(20).combat().rootRemainingNanos());
        assertEquals(20, sample(0).combat().rootRemainingNanos());
        combatLife.quit(key);
        assertEquals(0, combatLife.peekStatus(key, 0).rootRemainingNanos());
    }

    @Test void realWindupCommitsOnlyOnAdvanceAndUsesHeldCooldown() {
        var skill = catalog.get("heavy_strike");
        var actor = new SkillPorts.Actor(defender, skill.ownerId(), "high_elf", 1, 100, 100, 0, Map.of());
        var token = skills.casts().start(actor, skill.slot(), skill.id()).orElseThrow();
        long duration = ActiveEffectRegistry.nanos(skill.castTimeSec());
        var casts = skills.casts();
        var halfway = casts.peekCooldownView(defender.session(), skill.id(), skill.slot(), duration / 2);
        assertEquals(skill.id(), halfway.castingSkillId());
        assertEquals(duration / 2, halfway.castElapsedNanos());
        assertEquals(duration, halfway.castDurationNanos());
        assertEquals(0, halfway.activeSkillRemainingNanos());
        assertEquals(duration, casts.peekCooldownView(defender.session(), skill.id(), skill.slot(), duration).castElapsedNanos());
        assertEquals(CastArbiter.State.WINDUP, token.state());
        ticks(skill.castTimeSec());
        var committed = casts.peekCooldownView(defender.session(), skill.id(), skill.slot(), duration);
        assertEquals("", committed.castingSkillId());
        assertTrue(committed.activeSkillRemainingNanos() > 0);
        assertTrue(committed.gcdRemainingNanos() > 0);
        var stale = new SessionKey(defender.id(), defender.session().sessionEpoch() + 1);
        assertEquals(0, casts.peekCooldownView(stale, skill.id(), skill.slot(), duration).activeSkillRemainingNanos());
    }

    @Test void wrongEpochPeekNeverAdmitsOrDiscardsPreviousState() {
        var owner = defender.session();
        var future = new SessionKey(owner.uuid(), owner.sessionEpoch() + 1);
        var cc = new CcDrTracker();
        cc.apply(owner, new CcInput(CcInput.Kind.SLOW, 10, false, .3, 0), 0);
        assertEquals(0, cc.peekStatus(future, 2).slowRatio());
        assertEquals(8, cc.peekStatus(owner, 2).slowRemainingNanos());
        assertEquals(.3, cc.peekStatus(owner, 2).slowRatio());
        var staleLife = new SkillPorts.Life(owner, defender.generation()+1, defender.world());
        assertTrue(collector.collect(staleLife, true, "", 0, 2).isEmpty());
        assertEquals(0, reads.get());
    }

    @Test void legacyObserverDetachesTwiceAndMissingEntrySkipsHealth() throws Exception {
        var observers = (List<?>) privateField(pools, "listeners");
        int original = observers.size();
        var calls = new AtomicInteger();
        var listener = new ResourceChangeListener() {
            public void onResourceConsumed(UUID id, ResourceType type, double amount, double current) { calls.incrementAndGet(); }
        };
        pools.registerListener(listener);
        pools.consume(defender.id(), STA, 1);
        assertEquals(1, calls.get());
        assertTrue(pools.unregisterListener(listener));
        assertFalse(pools.unregisterListener(listener));
        assertEquals(original, observers.size());
        try (AutoCloseable handle = pools.registerListenerAutoCloseable(listener)) {
            pools.consume(defender.id(), STA, 1);
            assertEquals(2, calls.get());
            handle.close();
            handle.close();
            assertEquals(original, observers.size());
        }
        pools.consume(defender.id(), STA, 1);
        assertEquals(2, calls.get());
        pools.remove(defender.id());
        var empty = collector.collect(defender, true, "", 0, 0);
        assertTrue(empty.isEmpty());
        assertEquals(1, reads.get());
        assertFalse(VanillaHealthMath.compute(empty.orElse(null)).shouldApply());
    }

    @Test void oneSnapshotSuppliesBothProjectionsAcrossRealMaxChanges() {
        var initial = new StatManager(null,null,null).recalculateUnassigned(defender.id());
        double max = initial.getMaxResource(HP);
        combatLife.grantShield(defender.session(), new ShieldGrant("ward", 5, 100));
        for (double delta : new double[]{100, -10}) {
            var modifier = new ResourceModifier("hud-max", StatModifierSource.BUFF, HP, ModifierOperation.FLAT, delta);
            var adjusted = CharacterStats.calculate(defender.id(), initial.getBaseStats(), List.of(), List.of(modifier), null);
            pools.syncMaxResources(defender.id(), adjusted);
            var sample = sample(0);
            double expectedCurrent = Math.min(max, max + delta);
            assertEquals(expectedCurrent, sample.resources().snapshot().getCurrent(HP));
            assertEquals(max + delta, sample.resources().snapshot().getMax(HP));
            var view = VanillaHealthMath.compute(sample);
            assertEquals(20 * expectedCurrent / (max + delta), view.targetHealth(), 1e-10);
            assertEquals(20 * 5 / (max + delta), view.targetAbsorption(), 1e-10);
            assertTrue(ActionBarFormatter.format(sample).text().startsWith("HP " + Math.round(expectedCurrent) + "/" + Math.round(max + delta)));
            assertEquals(5, combatLife.shields().peekTotalShield(defender.session(), 0));
        }
        assertEquals(2, reads.get());
    }
}

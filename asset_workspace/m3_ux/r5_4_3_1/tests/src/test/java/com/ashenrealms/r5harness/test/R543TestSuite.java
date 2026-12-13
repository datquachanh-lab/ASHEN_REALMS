package com.ashenrealms.r5harness.test;

import com.ashenrealms.r5harness.*;
import org.junit.jupiter.api.Assertions;
import org.junit.jupiter.api.Test;

import java.util.*;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicLong;

/**
 * 9 Automated Java 21 Test Suites for R5.4.3 Technical Hardening.
 */
public final class R543TestSuite {

    // Mock driver for testing AnimationController
    private static class MockDriver implements AnimationController.TrackerDriver {
        boolean closed = false;
        String currentLoop = null;
        String currentOneShot = null;
        Runnable completion = null;
        final List<String> stoppedClips = new ArrayList<>();

        @Override
        public boolean isClosed() { return closed; }

        @Override
        public boolean hasClip(String clip) { return true; }

        @Override
        public boolean playLoop(String clip) { this.currentLoop = clip; return true; }

        @Override
        public boolean playOneShotOrHold(String clip, boolean holdOnLast, Runnable onComplete) {
            this.currentOneShot = clip;
            this.completion = onComplete;
            return true;
        }

        @Override
        public void stopClip(String clip) { stoppedClips.add(clip); }
    }

    // 1. AnimationPriorityTest (R543-AUDIT-01)
    @Test
    public void testAnimationPriorityArbitration() {
        AtomicLong timeNano = new AtomicLong(1_000_000_000L);
        AnimationController ctrl = new AnimationController(timeNano::get);
        Object tracker = new Object();
        UUID owner = UUID.randomUUID();
        MockDriver driver = new MockDriver();

        // Start with idle loop
        ctrl.applyTrackerLocomotion(tracker, owner, "idle", false, true, driver);
        Assertions.assertEquals("idle", driver.currentLoop);

        // Request equip_interact (priority 4)
        boolean req1 = ctrl.requestOverride(tracker, owner, "equip_interact", 500L, false, driver) == AnimationController.Admission.PLAYBACK_ACCEPTED_PENDING_VERIFICATION;
        Assertions.assertTrue(req1, "equip_interact should be accepted over idle");
        Assertions.assertEquals("equip_interact", driver.currentOneShot);

        // Attempt walk (priority 9) while equip_interact (4) is active -> should NOT preempt
        ctrl.applyTrackerLocomotion(tracker, owner, "walk", false, false, driver);
        AnimationController.ManagedTrackerState st = ctrl.getState(tracker);
        Assertions.assertEquals("equip_interact", st.overrideClip, "walk must not preempt equip_interact");

        // Attempt rpg_skill (priority 2) while equip_interact (4) is active -> higher priority MUST preempt!
        boolean req2 = ctrl.requestOverride(tracker, owner, "rpg_skill", 800L, false, driver) == AnimationController.Admission.PLAYBACK_ACCEPTED_PENDING_VERIFICATION;
        Assertions.assertTrue(req2, "rpg_skill (prio 2) must preempt equip_interact (prio 4)");
        Assertions.assertEquals("rpg_skill", st.overrideClip);

        // Attempt dash (priority 3) while rpg_skill (2) is active -> lower priority MUST BE REJECTED!
        boolean req3 = ctrl.requestOverride(tracker, owner, "dash", 400L, false, driver) == AnimationController.Admission.PLAYBACK_ACCEPTED_PENDING_VERIFICATION;
        Assertions.assertFalse(req3, "dash (prio 3) must be rejected against active rpg_skill (prio 2)");
        Assertions.assertEquals("rpg_skill", st.overrideClip);

        // Request defeat (priority 1) -> highest priority must preempt
        boolean req4 = ctrl.requestOverride(tracker, owner, "defeat", 0L, true, driver) == AnimationController.Admission.PLAYBACK_ACCEPTED_PENDING_VERIFICATION;
        Assertions.assertTrue(req4, "defeat (prio 1) must preempt rpg_skill");
        Assertions.assertEquals("defeat", st.overrideClip);
    }

    // 2. AnimationGenerationTest (R543-AUDIT-07)
    @Test
    public void testAnimationGenerationTokenBumpAndCallbackRejection() {
        AtomicLong timeNano = new AtomicLong(1_000_000_000L);
        AnimationController ctrl = new AnimationController(timeNano::get);
        Object tracker = new Object();
        UUID owner = UUID.randomUUID();
        MockDriver driver = new MockDriver();

        // Start with dash (prio 3)
        ctrl.requestOverride(tracker, owner, "dash", 500L, false, driver);
        AnimationController.ManagedTrackerState st = ctrl.getState(tracker);
        long gen1 = st.playbackGeneration;
        long trGen = st.trackerGeneration;

        // Override with rpg_skill (prio 2), bumping generation
        boolean req2 = ctrl.requestOverride(tracker, owner, "rpg_skill", 500L, false, driver) == AnimationController.Admission.PLAYBACK_ACCEPTED_PENDING_VERIFICATION;
        Assertions.assertTrue(req2, "rpg_skill must be accepted over dash");
        long gen2 = st.playbackGeneration;
        Assertions.assertTrue(gen2 > gen1, "Generation token must bump on new override");

        // Stale callback from dash with gen1 should be rejected
        boolean executedStale = ctrl.handleMainThreadCallback(tracker, trGen, gen1, "dash");
        Assertions.assertFalse(executedStale, "Stale callback with gen1 must be rejected");
        Assertions.assertEquals(1, ctrl.telemetry().staleCallbacksRejected);
        Assertions.assertEquals("rpg_skill", st.overrideClip, "Active clip must remain rpg_skill");

        // Valid callback from rpg_skill with gen2 should be accepted
        boolean executedValid = ctrl.handleMainThreadCallback(tracker, trGen, gen2, "rpg_skill");
        Assertions.assertTrue(executedValid, "Valid callback with gen2 must be executed");
        Assertions.assertEquals(1, ctrl.telemetry().mainThreadCallbacksExecuted);
        Assertions.assertNull(st.overrideClip, "Override clip must clear after valid callback");
    }

    // 3. TrackerLifecycleTest (R543-AUDIT-02)
    @Test
    public void testTrackerLifecycleAndStressCycles() {
        AnimationController ctrl = new AnimationController();
        UUID owner = UUID.randomUUID();

        // Rapid 100 create-register-close cycles
        for (int i = 0; i < 100; i++) {
            Object tr = new Object();
            boolean[] isNew = new boolean[1];
            AnimationController.ManagedTrackerState st = ctrl.registerOrGet(tr, owner, isNew);
            Assertions.assertTrue(isNew[0]);
            Assertions.assertEquals(owner, st.ownerId);

            ctrl.onTrackerClosed(tr);
            Assertions.assertNull(ctrl.getState(tr), "Tracker state must be removed after onTrackerClosed");
        }
        Assertions.assertEquals(0, ctrl.trackedCount(), "Tracked map must be completely clean after 100 cycles");
    }

    // 4. ScopedCleanupTest (R543-AUDIT-03)
    @Test
    public void testStrictScopedCleanupIsolation() {
        OwnedResourceRegistry registry = new OwnedResourceRegistry();
        UUID owned1 = UUID.randomUUID();
        UUID owned2 = UUID.randomUUID();
        UUID unownedNpc = UUID.randomUUID();

        registry.registerNpc("guard_1", owned1, "human_male_r542", 100L);
        registry.registerNpc("guard_2", owned2, "human_male_r542", 200L);

        Assertions.assertTrue(registry.isOwned(owned1));
        Assertions.assertTrue(registry.isOwned(owned2));
        Assertions.assertFalse(registry.isOwned(unownedNpc), "unownedNpc must not be owned");

        List<UUID> cleaned = new ArrayList<>();
        int removed = registry.clearOwnedOnly(rec -> cleaned.add(rec.uuid()));

        Assertions.assertEquals(2, removed);
        Assertions.assertEquals(List.of(owned1, owned2), cleaned);
        Assertions.assertEquals(0, registry.ownedCount());
        Assertions.assertFalse(cleaned.contains(unownedNpc), "clearOwnedOnly must NEVER touch unowned entities");
    }

    // 5. EquipmentSlotExclusivityTest (R543-AUDIT-04)
    @Test
    public void testEquipmentSlotExclusivityAndAllowlist() {
        EquipmentLoadout loadout = new EquipmentLoadout();

        // Test allowlist
        Assertions.assertTrue(EquipmentLoadout.isAllowedPiece("helmet_t1"));
        Assertions.assertTrue(EquipmentLoadout.isAllowedPiece("helmet_t7"));
        Assertions.assertTrue(EquipmentLoadout.isAllowedPiece("chest_t1"));
        Assertions.assertTrue(EquipmentLoadout.isAllowedPiece("leggings_t1"));
        Assertions.assertTrue(EquipmentLoadout.isAllowedPiece("boots_t1"));
        Assertions.assertFalse(EquipmentLoadout.isAllowedPiece("invalid_armor"));

        // Equip helmet_t1
        Assertions.assertTrue(loadout.equip("helmet_t1"));
        Assertions.assertEquals("helmet_t1", loadout.getEquipped(EquipmentLoadout.Slot.HEAD));
        Assertions.assertTrue(loadout.hasPiece("helmet_t1"));

        // Equip helmet_t7 -> must atomically replace helmet_t1 (mutual exclusivity)
        Assertions.assertTrue(loadout.equip("helmet_t7"));
        Assertions.assertEquals("helmet_t7", loadout.getEquipped(EquipmentLoadout.Slot.HEAD));
        Assertions.assertFalse(loadout.hasPiece("helmet_t1"), "helmet_t1 must be replaced");
        Assertions.assertTrue(loadout.hasPiece("helmet_t7"));

        // Equip all
        Assertions.assertTrue(loadout.equip("all"));
        Assertions.assertEquals(4, loadout.activePieces().size());
        Assertions.assertEquals("helmet_t1", loadout.getEquipped(EquipmentLoadout.Slot.HEAD));
        Assertions.assertEquals("chest_t1", loadout.getEquipped(EquipmentLoadout.Slot.CHEST));
        Assertions.assertEquals("leggings_t1", loadout.getEquipped(EquipmentLoadout.Slot.LEGS));
        Assertions.assertEquals("boots_t1", loadout.getEquipped(EquipmentLoadout.Slot.FEET));

        // Unequip helmet slot
        Assertions.assertTrue(loadout.unequip("helmet"));
        Assertions.assertNull(loadout.getEquipped(EquipmentLoadout.Slot.HEAD));
        Assertions.assertEquals(3, loadout.activePieces().size());
    }

    // 6. VisibilityCompositionTest (R543-AUDIT-05)
    @Test
    public void testLayeredVisibilityComposition() {
        EquipmentLoadout loadout = new EquipmentLoadout();
        loadout.equip("helmet_t1");
        loadout.equip("chest_t1");

        // Normal third person with helmet
        VisibilityComposer.VisibilityPlan plan1 = VisibilityComposer.compose(loadout, false);
        Assertions.assertEquals(Boolean.TRUE, plan1.exactBones().get("head"));
        Assertions.assertEquals(Boolean.TRUE, plan1.subtreeBones().get("armor_t1_helmet"));
        Assertions.assertEquals(Boolean.FALSE, plan1.subtreeBones().get("armor_t7_helmet"));
        Assertions.assertEquals(Boolean.FALSE, plan1.subtreeBones().get("hair_crown"), "Hair must be hidden when helmet is equipped");
        Assertions.assertEquals(Boolean.TRUE, plan1.subtreeBones().get("armor_t1_chest"));

        // Debug entity-scoped hideHead enabled
        VisibilityComposer.VisibilityPlan plan2 = VisibilityComposer.compose(loadout, true);
        Assertions.assertEquals(Boolean.FALSE, plan2.exactBones().get("head"), "Head must be hidden");
        Assertions.assertEquals(Boolean.FALSE, plan2.subtreeBones().get("armor_t1_helmet"), "Helmet must be hidden");
        Assertions.assertEquals(Boolean.FALSE, plan2.subtreeBones().get("hair_crown"), "Hair must remain hidden");
        Assertions.assertEquals(Boolean.TRUE, plan2.subtreeBones().get("armor_t1_chest"), "Chest must be preserved!");

        // Bare head without helmet
        loadout.unequip("helmet");
        VisibilityComposer.VisibilityPlan plan3 = VisibilityComposer.compose(loadout, false);
        Assertions.assertEquals(Boolean.TRUE, plan3.exactBones().get("head"));
        Assertions.assertEquals(Boolean.TRUE, plan3.subtreeBones().get("hair_crown"), "Hair must show when helmet is unequipped");
    }

    // 7. LocomotionTransitionTest (R543-AUDIT-06)
    @Test
    public void testLocomotionTransitionsAndHysteresis() {
        AnimationController ctrl = new AnimationController();
        UUID player = UUID.randomUUID();
        boolean[] justLanded = new boolean[1];

        // 1. Initial idle
        String l1 = ctrl.stepLocomotionSample(player, "world", 0, 0, 0, true, false, false, false, 0.0, justLanded);
        Assertions.assertEquals("idle", l1);
        Assertions.assertFalse(justLanded[0]);

        // 2. Moving forward (walk)
        String l2 = ctrl.stepLocomotionSample(player, "world", 0.1, 0, 0, true, false, false, false, 0.0, justLanded);
        Assertions.assertEquals("walk", l2);

        // 3. Sprinting (run)
        String l3 = ctrl.stepLocomotionSample(player, "world", 0.3, 0, 0, true, false, false, true, 0.0, justLanded);
        Assertions.assertEquals("run", l3);

        // 4. Sneaking
        String l4 = ctrl.stepLocomotionSample(player, "world", 0.35, 0, 0, true, false, true, false, 0.0, justLanded);
        Assertions.assertEquals("sneak", l4);

        // 5. Jump (in air, vy > 0.04)
        String l5 = ctrl.stepLocomotionSample(player, "world", 0.35, 0.5, 0, false, false, false, false, 0.4, justLanded);
        Assertions.assertEquals("jump", l5);

        // 6. Fall (in air, vy <= 0.04)
        String l6 = ctrl.stepLocomotionSample(player, "world", 0.35, 0.3, 0, false, false, false, false, -0.2, justLanded);
        Assertions.assertEquals("fall", l6);

        // 7. Land (transition from not onGround to onGround)
        String l7 = ctrl.stepLocomotionSample(player, "world", 0.35, 0.0, 0, true, false, false, false, 0.0, justLanded);
        Assertions.assertTrue(justLanded[0], "justLanded must be true on ground contact");
    }

    // 8. LifecycleCancellationTest (R543-AUDIT-07)
    @Test
    public void testLifecycleCancellationOnPluginDisable() {
        AnimationController ctrl = new AnimationController();
        Object tracker = new Object();
        UUID owner = UUID.randomUUID();
        MockDriver driver = new MockDriver();

        ctrl.requestOverride(tracker, owner, "rpg_skill", 500L, false, driver);
        AnimationController.ManagedTrackerState st = ctrl.getState(tracker);
        long trGen = st.trackerGeneration;
        long playGen = st.playbackGeneration;

        // Disable plugin (simulating /reload or server shutdown)
        ctrl.setPluginEnabled(false);

        // Late callback arriving after disable
        boolean handled = ctrl.handleMainThreadCallback(tracker, trGen, playGen, "rpg_skill");
        Assertions.assertFalse(handled, "Callback must be rejected after plugin disable");
        Assertions.assertEquals(0, ctrl.telemetry().mainThreadCallbacksExecuted);
    }

    // 9. StateReportingIsolationTest (R543-AUDIT-02)
    @Test
    public void testStateReportingIsolationBetweenMultipleEntities() {
        AnimationController ctrl = new AnimationController();
        UUID player1 = UUID.randomUUID();
        UUID player2 = UUID.randomUUID();
        Object tr1 = new Object();
        Object tr2 = new Object();
        MockDriver d1 = new MockDriver();
        MockDriver d2 = new MockDriver();

        ctrl.applyTrackerLocomotion(tr1, player1, "walk", false, true, d1);
        ctrl.applyTrackerLocomotion(tr2, player2, "run", false, true, d2);

        Assertions.assertEquals("walk", ctrl.getState(tr1).activeLocoClip);
        Assertions.assertEquals("run", ctrl.getState(tr2).activeLocoClip);

        ctrl.requestOverride(tr1, player1, "defeat", 0L, true, d1);
        Assertions.assertEquals("defeat", ctrl.getState(tr1).overrideClip);
        Assertions.assertNull(ctrl.getState(tr2).overrideClip, "Override on tr1 must not affect tr2");
    }
}

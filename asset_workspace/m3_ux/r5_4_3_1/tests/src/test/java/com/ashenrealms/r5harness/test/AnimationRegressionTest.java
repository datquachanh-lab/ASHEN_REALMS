package com.ashenrealms.r5harness.test;

import com.ashenrealms.r5harness.AnimationController;
import org.junit.jupiter.api.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicLong;
import java.util.stream.Stream;
import static org.junit.jupiter.api.Assertions.*;
import static com.ashenrealms.r5harness.AnimationController.Admission.*;

class AnimationRegressionTest {
    final AtomicLong clock = new AtomicLong(100);
    final AnimationController controller = new AnimationController(clock::get);
    final UUID owner = UUID.randomUUID();
    final Object tracker = new Object();
    final Driver driver = new Driver();

    static final class Driver implements AnimationController.TrackerDriver {
        String absent, failedStop;
        boolean closed, reject, throwOnPlay, closeOnPlay, completeInPlay, completeInStop;
        int starts;
        final Map<String,Runnable> playing = new HashMap<>();
        String locomotion;
        public boolean isClosed() { return closed; }
        public boolean hasClip(String clip) { return !clip.equals(absent); }
        public boolean playLoop(String clip) { locomotion = clip; return true; }
        public boolean playOneShotOrHold(String clip, boolean hold, Runnable done) {
            starts++;
            if (reject) return false;
            playing.put(clip, done);
            if (throwOnPlay) throw new IllegalStateException("injected after insertion");
            if (closeOnPlay) closed = true;
            if (completeInPlay) done.run();
            return true;
        }
        public void stopClip(String clip) {
            if (clip.equals(failedStop)) throw new IllegalStateException("injected stop failure");
            Runnable old = playing.remove(clip);
            if (clip.equals(locomotion)) locomotion = null;
            if (completeInStop && old != null) old.run();
        }
    }

    AnimationController.Admission request(String clip, long ms) {
        return controller.requestOverride(tracker, owner, clip, ms, "defeat".equals(clip), driver);
    }
    AnimationController.ManagedTrackerState st() { return controller.getState(tracker); }
    void sample(String loco) { controller.applyTrackerLocomotion(tracker, owner, loco, false, false, driver); }

    @TestFactory Stream<DynamicTest> priorityPairs() {
        // Independent owner ranking. Shared tiers are first-wins.
        List<List<String>> tiers = List.of(List.of("defeat"), List.of("rpg_skill"), List.of("dash"),
                List.of("equip_interact"), List.of("turn","landing"), List.of("fall","jump"),
                List.of("sneak"), List.of("run"), List.of("walk"), List.of("idle"));
        List<DynamicTest> cases = new ArrayList<>();
        for (int i=0;i<tiers.size();i++) for (int j=0;j<tiers.size();j++)
            for (String before : tiers.get(i)) for (String after : tiers.get(j)) {
                boolean preempts = j < i;
                cases.add(DynamicTest.dynamicTest("RES02-T11/12/13 " + before + " -> " + after, () -> {
                    AnimationRegressionTest f = new AnimationRegressionTest();
                    assertEquals(PLAYBACK_ACCEPTED_PENDING_VERIFICATION, f.request(before, 500));
                    assertEquals(preempts ? PLAYBACK_ACCEPTED_PENDING_VERIFICATION : REQUEST_REJECTED,
                            f.request(after, 500));
                    assertEquals(preempts ? after : before, f.st().overrideClip);
                    assertEquals(Set.of(f.st().overrideClip), f.driver.playing.keySet());
                }));
            }
        return cases.stream();
    }

    @TestFactory Stream<DynamicTest> duplicateBursts() {
        return Stream.of("dash", "rpg_skill").map(clip -> DynamicTest.dynamicTest("RES02-T01/02/03/04 " + clip, () -> {
            AnimationRegressionTest f = new AnimationRegressionTest();
            assertEquals(PLAYBACK_ACCEPTED_PENDING_VERIFICATION, f.request(clip,500));
            long deadline = f.st().overrideExpiresAtNano, gen = f.st().playbackGeneration;
            for (int i=0;i<128;i++) {
                f.clock.addAndGet(1_000_000);
                assertEquals(REQUEST_REJECTED, f.request(clip,900));
            }
            assertEquals(deadline, f.st().overrideExpiresAtNano);
            assertEquals(gen, f.st().playbackGeneration);
            assertEquals(1, f.driver.starts);
        }));
    }

    @Test void invalidInputsDoNotMutateActiveOrFreshState() {
        assertEquals(REQUEST_REJECTED,request(null,500));
        assertNull(st());
        request("dash",600);
        driver.absent="rpg_skill";
        for (String s : Arrays.asList(null, "", "  ", "bogus", "rpg_skill")) {
            assertEquals(REQUEST_REJECTED,request(s,500));
            assertEquals("dash",st().overrideClip);
        }
        for (long ms : new long[]{-1,0,60_001,Long.MAX_VALUE,Long.MIN_VALUE}) {
            assertEquals(REQUEST_REJECTED,request("rpg_skill",ms));
        }
        assertEquals(1,driver.starts);
        assertEquals(1,st().playbackGeneration);
        assertTrue(AnimationController.validRequest("defeat",0,true));
        assertFalse(AnimationController.validRequest("dash",500,true));
    }

    @Test void commandDurationRejectsMalformedInput() {
        assertEquals(900,AnimationController.parseDuration("dash",null));
        assertEquals(0,AnimationController.parseDuration("defeat",null));
        for (String bad : List.of("", "abc", "2.3", "7e3", "9223372036854775808"))
            assertThrows(NumberFormatException.class, () -> AnimationController.parseDuration("dash",bad));
        assertFalse(AnimationController.validRequest("dash",AnimationController.parseDuration("dash","-1"),false));
    }

    @Test void closedBeforeOrDuringPlayback() {
        driver.closed=true;
        assertEquals(REQUEST_REJECTED,request("dash",500));
        assertNull(st());
        driver.closed=false;
        driver.closeOnPlay=true;
        assertEquals(PLAYBACK_REJECTED,request("dash",500));
        assertNull(st());
    }

    @Test void rejectedOrThrowingReplacementKeepsPreviousPlayback() {
        request("dash",500);
        long gen=st().playbackGeneration;
        driver.reject=true;
        assertEquals(PLAYBACK_REJECTED,request("rpg_skill",500));
        driver.reject=false;
        driver.throwOnPlay=true;
        assertEquals(PLAYBACK_REJECTED,request("rpg_skill",500));
        assertEquals(gen,st().playbackGeneration);
        assertEquals("dash",st().overrideClip);
        assertEquals(Set.of("dash"),driver.playing.keySet());
        driver.playing.get("dash").run();
        controller.drainCompletions();
        assertNull(st().overrideClip);
    }

    @Test void partialStartWithSameNameAsLocomotionRequiresFreshLoop() {
        sample("walk");
        driver.throwOnPlay=true;
        driver.failedStop="walk";
        assertEquals(PLAYBACK_REJECTED,request("walk",500));
        assertEquals("",st().activeLocoClip);
        assertEquals(Set.of("walk"),st().pendingStops());
        assertEquals(REQUEST_REJECTED,request("dash",500));
        driver.failedStop=null;
        sample("walk");
        assertEquals(Set.of(),st().pendingStops());
        assertEquals("walk",driver.locomotion);
        assertEquals("walk",st().activeLocoClip);
        assertTrue(driver.playing.isEmpty());
    }

    @Test void stopFailureDuringReplacementEntersRetryableSafeState() {
        request("dash",500);
        driver.failedStop="dash";
        assertEquals(PLAYBACK_REJECTED,request("rpg_skill",500));
        assertNull(st().overrideClip);
        assertEquals(Set.of("dash"),st().pendingStops());
        assertEquals(Set.of("dash"),driver.playing.keySet());
        sample("walk");
        assertNull(driver.locomotion);
        driver.failedStop=null;
        sample("walk");
        assertTrue(driver.playing.isEmpty());
        assertTrue(st().pendingStops().isEmpty());
        assertEquals("walk",driver.locomotion);
    }

    @Test void finiteAndIndefiniteDefeat() {
        request("defeat",100);
        long deadline=st().overrideExpiresAtNano;
        clock.set(deadline-1);
        sample("walk");
        assertEquals("defeat",st().overrideClip);
        clock.incrementAndGet();
        sample("walk");
        assertNull(st().overrideClip);
        assertFalse(driver.playing.containsKey("defeat"));
        assertEquals("walk",driver.locomotion);
        request("defeat",0);
        driver.playing.get("defeat").run();
        controller.drainCompletions();
        clock.addAndGet(500_000_000_000L);
        sample("walk");
        assertEquals("defeat",st().overrideClip);
        assertTrue(controller.stopOverride(tracker,driver));
        sample("walk");
        assertEquals("walk",driver.locomotion);
    }

    @Test void concurrentWorkerTransferAndDuplicateSignal() throws Exception {
        request("rpg_skill",800);
        Runnable done=driver.playing.get("rpg_skill");
        int workers=8;
        ExecutorService pool=Executors.newFixedThreadPool(workers);
        CyclicBarrier barrier=new CyclicBarrier(workers);
        List<Future<?>> jobs=new ArrayList<>();
        try {
            for (int i=0;i<workers;i++) jobs.add(pool.submit(() -> {
                barrier.await(3, TimeUnit.SECONDS);
                for (int j=0;j<16;j++) done.run();
                assertThrows(IllegalStateException.class, controller::drainCompletions);
                return null;
            }));
            for (var job:jobs) job.get(5,TimeUnit.SECONDS);
        } finally { pool.shutdownNow(); }
        assertEquals("rpg_skill",st().overrideClip);
        assertEquals(0,controller.telemetry().mainThreadCallbacksExecuted);
        controller.drainCompletions();
        var counts=controller.telemetry();
        assertEquals(128,counts.totalCallbacksInvoked);
        assertEquals(127,counts.staleCallbacksRejected);
        assertEquals(8,counts.observedCallbackThreads.size());
        assertEquals(1,counts.mainThreadCallbacksExecuted);
        assertNull(st().overrideClip);
    }

    @Test void synchronousPlayStopAndReplacement() {
        driver.completeInStop=true;
        driver.completeInPlay=true;
        request("dash",500);
        driver.completeInPlay=false;
        request("rpg_skill",500);
        controller.drainCompletions();
        assertEquals("rpg_skill",st().overrideClip);
        controller.stopOverride(tracker,driver);
        controller.drainCompletions();
        assertNull(st().overrideClip);
        assertEquals(0,controller.telemetry().mainThreadCallbacksExecuted);
    }

    @Test void staleSameNameCannotCompleteReplay() {
        request("dash",500);
        Runnable old=driver.playing.get("dash");
        controller.stopOverride(tracker,driver);
        request("dash",500);
        old.run();
        controller.drainCompletions();
        assertEquals("dash",st().overrideClip);
        assertEquals(1,controller.telemetry().staleCallbacksRejected);
    }

    @Test void closureReplacementAndMultipleIndependentTrackers() {
        request("dash",500);
        Runnable old=driver.playing.get("dash");
        controller.onTrackerClosed(tracker);
        old.run();
        long oldGen=1;
        request("dash",500);
        assertTrue(st().trackerGeneration>oldGen);
        Object second=new Object();
        Driver d2=new Driver();
        controller.requestOverride(second,owner,"equip_interact",500,false,d2);
        d2.playing.get("equip_interact").run();
        old.run();
        controller.drainCompletions();
        assertNull(controller.getState(second).overrideClip);
        assertEquals("dash",st().overrideClip);
        driver.closed=true;
        driver.playing.get("dash").run();
        controller.drainCompletions();
        assertNull(st());
        assertEquals(1,controller.telemetry().closedTrackerCallbacksRejected);
    }

    @Test void disableDropsQueuedAndLateSignals() {
        request("dash",500);
        Runnable done=driver.playing.get("dash");
        done.run();
        controller.setPluginEnabled(false);
        done.run();
        controller.drainCompletions();
        assertEquals(0,controller.trackedCount());
        assertEquals(1,controller.telemetry().totalCallbacksInvoked);
        assertEquals(0,controller.telemetry().mainThreadCallbacksExecuted);
    }

    @TestFactory Stream<DynamicTest> naturalAndTimeoutCoincide() {
        return Stream.of(true,false).map(first -> DynamicTest.dynamicTest("RES02-T15 RES03-T13 completion first=" + first, () -> {
            AnimationRegressionTest f=new AnimationRegressionTest();
            f.request("dash",1);
            Runnable complete=f.driver.playing.get("dash");
            f.clock.set(f.st().overrideExpiresAtNano);
            complete.run();
            if (first) f.controller.drainCompletions();
            f.sample("walk");
            f.controller.drainCompletions();
            assertNull(f.st().overrideClip);
            assertEquals(first ? 1 : 0,f.controller.telemetry().mainThreadCallbacksExecuted);
            assertEquals("walk",f.driver.locomotion);
        }));
    }

    @Test void stationaryYawAndWorldSuppression() {
        controller.stepLocomotionSample(owner,"w",0,0,0,true,false,false,false,0,null);
        assertFalse(controller.sampleYawTurn(owner,179));
        controller.stepLocomotionSample(owner,"w",0,0,0,true,false,false,false,0,null);
        assertFalse(controller.sampleYawTurn(owner,-179));
        assertTrue(controller.sampleYawTurn(owner,-156));
        controller.stepLocomotionSample(owner,"w",0.2,0,0,true,false,false,false,0,null);
        assertFalse(controller.sampleYawTurn(owner,0));
        controller.stepLocomotionSample(owner,"other",0,0,0,true,false,false,false,0,null);
        assertFalse(controller.sampleYawTurn(owner,160));
    }
}

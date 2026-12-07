package com.ashenrealms.r5harness;

import java.util.*;
import java.util.concurrent.atomic.AtomicLong;
import java.util.function.LongSupplier;

/**
 * R5.4.3 Deterministic Animation Controller (R543-AUDIT-01, 02, 06, 07).
 * - Centralized priority arbitration (1 = highest, 10 = idle)
 * - Monotonic nanoTime clock (immune to wall-clock NTP/system jumps)
 * - IdentityHashMap<Object, ManagedTrackerState> keyed by exact Tracker object identity
 * - Monotonic trackerGeneration + playbackGeneration tokens for stale/async callback rejection
 * - 2-tick idle hysteresis & teleport/world-change suppression
 */
public final class AnimationController {

    public static final Map<String, Integer> CLIP_PRIORITY = Map.ofEntries(
            Map.entry("defeat", 1),
            Map.entry("rpg_skill", 2),
            Map.entry("dash", 3),
            Map.entry("equip_interact", 4),
            Map.entry("landing", 5),
            Map.entry("turn", 5),
            Map.entry("jump", 6),
            Map.entry("fall", 6),
            Map.entry("sneak", 7),
            Map.entry("run", 8),
            Map.entry("walk", 9),
            Map.entry("idle", 10)
    );

    public interface TrackerDriver {
        boolean isClosed();
        void playLoop(String clip);
        void playOneShotOrHold(String clip, boolean holdOnLast, Runnable onComplete);
        void stopClip(String clip);
    }

    public static final class MotionState {
        public String worldName;
        public double x, y, z;
        public boolean prevOnGround = true;
        public long suppressUntilNano = 0L;
        public int idleHysteresis = 0;
        public String currentLoco = "idle";
    }

    public static final class ManagedTrackerState {
        public final UUID ownerId;
        public final long trackerGeneration;
        public long playbackGeneration = 0L;
        public String activeLocoClip = "";
        public String overrideClip = null;
        public int overridePriority = 99;
        public long overrideExpiresAtNano = 0L;
        public boolean closed = false;

        ManagedTrackerState(UUID ownerId, long trackerGeneration) {
            this.ownerId = ownerId;
            this.trackerGeneration = trackerGeneration;
        }
    }

    public static final class CallbackTelemetry {
        public long totalCallbacksInvoked = 0L;
        public long staleCallbacksRejected = 0L;
        public long postDisableCallbacksRejected = 0L;
        public long closedTrackerCallbacksRejected = 0L;
        public long mainThreadCallbacksExecuted = 0L;
        public final Set<String> observedCallbackThreads = new LinkedHashSet<>();
    }

    private final LongSupplier nanoClock;
    private final AtomicLong generationSeq = new AtomicLong(0L);
    private final IdentityHashMap<Object, ManagedTrackerState> trackerStates = new IdentityHashMap<>();
    private final Map<UUID, MotionState> motionByEntity = new HashMap<>();
    private final CallbackTelemetry telemetry = new CallbackTelemetry();
    private volatile boolean pluginEnabled = true;

    public AnimationController() {
        this(System::nanoTime);
    }

    public AnimationController(LongSupplier nanoClock) {
        this.nanoClock = Objects.requireNonNull(nanoClock);
    }

    public static int priorityOf(String clip) {
        if (clip == null) return 99;
        return CLIP_PRIORITY.getOrDefault(clip.toLowerCase(Locale.ROOT), 5);
    }

    public void setPluginEnabled(boolean enabled) {
        this.pluginEnabled = enabled;
        if (!enabled) {
            for (ManagedTrackerState st : trackerStates.values()) {
                st.closed = true;
            }
            trackerStates.clear();
            motionByEntity.clear();
        }
    }

    public boolean isPluginEnabled() {
        return pluginEnabled;
    }

    public CallbackTelemetry telemetry() {
        return telemetry;
    }

    public int trackedCount() {
        return trackerStates.size();
    }

    public ManagedTrackerState getState(Object trackerKey) {
        return trackerStates.get(trackerKey);
    }

    public MotionState getOrCreateMotion(UUID entityId, String worldName, double x, double y, double z, boolean onGround, long suppressMs) {
        MotionState ms = motionByEntity.computeIfAbsent(entityId, k -> new MotionState());
        ms.worldName = worldName;
        ms.x = x;
        ms.y = y;
        ms.z = z;
        ms.prevOnGround = onGround;
        if (suppressMs > 0) {
            ms.suppressUntilNano = nanoClock.getAsLong() + suppressMs * 1_000_000L;
        }
        return ms;
    }

    public void suppressMotion(UUID entityId, long msDuration) {
        MotionState ms = motionByEntity.computeIfAbsent(entityId, k -> new MotionState());
        ms.suppressUntilNano = nanoClock.getAsLong() + msDuration * 1_000_000L;
        ms.idleHysteresis = 0;
    }

    public void onEntityQuit(UUID entityId) {
        motionByEntity.remove(entityId);
        trackerStates.entrySet().removeIf(e -> {
            if (entityId.equals(e.getValue().ownerId)) {
                e.getValue().closed = true;
                return true;
            }
            return false;
        });
    }

    public void onTrackerClosed(Object trackerKey) {
        ManagedTrackerState st = trackerStates.remove(trackerKey);
        if (st != null) {
            st.closed = true;
        }
    }

    public ManagedTrackerState registerOrGet(Object trackerKey, UUID ownerId, boolean[] outIsNew) {
        ManagedTrackerState existing = trackerStates.get(trackerKey);
        if (existing != null && !existing.closed) {
            if (outIsNew != null) outIsNew[0] = false;
            return existing;
        }
        ManagedTrackerState fresh = new ManagedTrackerState(ownerId, generationSeq.incrementAndGet());
        trackerStates.put(trackerKey, fresh);
        if (outIsNew != null) outIsNew[0] = true;
        return fresh;
    }

    public int pruneClosedTrackers(java.util.function.Predicate<Object> isClosedFn) {
        int removed = 0;
        Iterator<Map.Entry<Object, ManagedTrackerState>> it = trackerStates.entrySet().iterator();
        while (it.hasNext()) {
            Map.Entry<Object, ManagedTrackerState> e = it.next();
            if (e.getValue().closed || isClosedFn.test(e.getKey())) {
                e.getValue().closed = true;
                it.remove();
                removed++;
            }
        }
        return removed;
    }

    public String stepLocomotionSample(
            UUID entityId,
            String worldName,
            double x,
            double y,
            double z,
            boolean onGround,
            boolean flying,
            boolean sneaking,
            boolean sprinting,
            double velocityY,
            boolean[] outJustLanded
    ) {
        long now = nanoClock.getAsLong();
        MotionState ms = motionByEntity.computeIfAbsent(entityId, k -> new MotionState());
        double horizDist = 0.0;
        if (ms.worldName != null && ms.worldName.equals(worldName)) {
            horizDist = Math.hypot(x - ms.x, z - ms.z);
        }
        boolean worldJumpOrTp = (ms.worldName == null || !ms.worldName.equals(worldName) || now < ms.suppressUntilNano);
        ms.worldName = worldName;
        ms.x = x;
        ms.y = y;
        ms.z = z;

        boolean justLanded = !worldJumpOrTp && !ms.prevOnGround && onGround && !flying;
        ms.prevOnGround = onGround;
        if (outJustLanded != null) outJustLanded[0] = justLanded;

        String desiredLoco;
        if (worldJumpOrTp) {
            desiredLoco = "idle";
        } else if (!onGround && !flying) {
            desiredLoco = velocityY > 0.04 ? "jump" : "fall";
            ms.idleHysteresis = 0;
        } else if (sneaking) {
            desiredLoco = "sneak";
            ms.idleHysteresis = 0;
        } else if (horizDist > 0.035) {
            desiredLoco = sprinting ? "run" : "walk";
            ms.idleHysteresis = 2;
        } else if (ms.idleHysteresis > 0 && ("walk".equals(ms.currentLoco) || "run".equals(ms.currentLoco))) {
            ms.idleHysteresis--;
            desiredLoco = ms.currentLoco;
        } else {
            desiredLoco = "idle";
        }
        ms.currentLoco = desiredLoco;
        return desiredLoco;
    }

    public void applyTrackerLocomotion(Object trackerKey, UUID ownerId, String desiredLoco, boolean justLanded, boolean isNewTracker, TrackerDriver driver) {
        if (!pluginEnabled || driver.isClosed()) {
            onTrackerClosed(trackerKey);
            return;
        }
        long now = nanoClock.getAsLong();
        ManagedTrackerState st = registerOrGet(trackerKey, ownerId, null);
        if (st.closed) return;

        if (justLanded && (st.overrideClip == null || st.overridePriority > priorityOf("landing"))) {
            requestOverride(trackerKey, ownerId, "landing", 450L, false, driver);
        }

        if (st.overrideClip != null && st.overrideExpiresAtNano > 0 && now >= st.overrideExpiresAtNano) {
            String expired = st.overrideClip;
            st.overrideClip = null;
            st.overridePriority = 99;
            st.overrideExpiresAtNano = 0L;
            if (!"defeat".equals(expired)) {
                driver.stopClip(expired);
            }
            st.activeLocoClip = "";
        }

        int desiredPrio = priorityOf(desiredLoco);
        if (st.overrideClip != null && st.overridePriority <= desiredPrio) {
            return;
        }

        if (!desiredLoco.equals(st.activeLocoClip) || isNewTracker) {
            String prev = st.activeLocoClip;
            if (!prev.isEmpty() && !"idle".equals(prev)) {
                driver.stopClip(prev);
            }
            st.activeLocoClip = desiredLoco;
            driver.playLoop(desiredLoco);
        }
    }

    /**
     * Requests a prioritized override clip.
     * Rejects lower-priority requests when a higher-priority override is active (R543-AUDIT-01).
     */
    public boolean requestOverride(Object trackerKey, UUID ownerId, String rawClip, long durationMs, boolean holdOnLast, TrackerDriver driver) {
        if (!pluginEnabled || driver.isClosed()) {
            onTrackerClosed(trackerKey);
            return false;
        }
        String clip = rawClip.toLowerCase(Locale.ROOT);
        int prio = priorityOf(clip);
        ManagedTrackerState st = registerOrGet(trackerKey, ownerId, null);

        // Priority arbitration: strictly reject lower-priority overrides (higher numeric prio)
        if (st.overrideClip != null && st.overridePriority < prio) {
            return false;
        }

        if (st.overrideClip != null && !st.overrideClip.equals(clip)) {
            driver.stopClip(st.overrideClip);
        }
        if (!st.activeLocoClip.isEmpty() && !"idle".equals(st.activeLocoClip)) {
            driver.stopClip(st.activeLocoClip);
            st.activeLocoClip = "";
        }

        long gen = ++st.playbackGeneration;
        long trGen = st.trackerGeneration;
        st.overrideClip = clip;
        st.overridePriority = prio;
        st.overrideExpiresAtNano = durationMs > 0 ? nanoClock.getAsLong() + durationMs * 1_000_000L : 0L;

        driver.playOneShotOrHold(clip, holdOnLast, () -> {
            // Caller wraps in main-thread dispatcher before invoking handleMainThreadCallback
            handleMainThreadCallback(trackerKey, trGen, gen, clip, Thread.currentThread().getName());
        });
        return true;
    }

    /**
     * Stops active override clip on tracker.
     */
    public boolean stopOverride(Object trackerKey, TrackerDriver driver) {
        ManagedTrackerState st = trackerStates.get(trackerKey);
        if (st == null || st.closed || st.overrideClip == null) {
            return false;
        }
        String prev = st.overrideClip;
        st.playbackGeneration++;
        st.overrideClip = null;
        st.overridePriority = 99;
        st.overrideExpiresAtNano = 0L;
        st.activeLocoClip = "";
        if (!driver.isClosed()) {
            driver.stopClip(prev);
        }
        return true;
    }

    public void recordRawCallbackThread(String threadName) {
        telemetry.totalCallbacksInvoked++;
        if (threadName != null) {
            telemetry.observedCallbackThreads.add(threadName);
        }
    }

    /**
     * Executes on Bukkit main thread (or unit test main thread).
     * Rejects stale playbackGeneration, mismatched trackerGeneration, closed trackers, or disabled plugin.
     */
    public boolean handleMainThreadCallback(Object trackerKey, long expectedTrackerGen, long expectedPlaybackGen, String clip, String rawCallbackThreadName) {
        if (!pluginEnabled) {
            telemetry.postDisableCallbacksRejected++;
            return false;
        }
        ManagedTrackerState st = trackerStates.get(trackerKey);
        if (st == null || st.closed) {
            telemetry.closedTrackerCallbacksRejected++;
            return false;
        }
        if (st.trackerGeneration != expectedTrackerGen || st.playbackGeneration != expectedPlaybackGen) {
            telemetry.staleCallbacksRejected++;
            return false;
        }
        if (!clip.equals(st.overrideClip) || "defeat".equals(clip)) {
            telemetry.staleCallbacksRejected++;
            return false;
        }
        st.overrideClip = null;
        st.overridePriority = 99;
        st.overrideExpiresAtNano = 0L;
        st.activeLocoClip = "";
        telemetry.mainThreadCallbacksExecuted++;
        return true;
    }
}

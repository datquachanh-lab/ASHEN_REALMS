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
        boolean hasClip(String clip);
        boolean playLoop(String clip);
        boolean playOneShotOrHold(String clip, boolean holdOnLast, Runnable onComplete);
        void stopClip(String clip);
    }

    public static final class MotionState {
        public String worldName;
        public double x, y, z;
        private float previousYaw = Float.NaN;
        private boolean turnEligible;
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
        private Completion ticket;
        private boolean finiteOverride;
        // Names come only from the twelve admitted clips. A failed stop is retried before new playback.
        private final Set<String> pendingStops = new LinkedHashSet<>();
        public Set<String> pendingStops() { return Set.copyOf(pendingStops); }

        ManagedTrackerState(UUID ownerId, long trackerGeneration) {
            this.ownerId = ownerId;
            this.trackerGeneration = trackerGeneration;
        }
    }

    public static final class CallbackTelemetry {
        public long totalCallbacksInvoked = 0L;
        public long staleCallbacksRejected = 0L;
        public long closedTrackerCallbacksRejected = 0L;
        public long mainThreadCallbacksExecuted = 0L;
        public final Set<String> observedCallbackThreads = new LinkedHashSet<>();
    }

    /** A callback may signal its ticket once. Pending storage is bounded by active trackers. */
    private static final class Completion {
        final Object tracker;
        final UUID owner;
        final long trackerGeneration, playbackGeneration;
        final String clip;
        final TrackerDriver driver;
        boolean retired, signalled;
        Completion(Object tracker, ManagedTrackerState st, long generation, String clip, TrackerDriver driver) {
            this.tracker = tracker;
            owner = st.ownerId;
            trackerGeneration = st.trackerGeneration;
            playbackGeneration = generation;
            this.clip = clip;
            this.driver = driver;
        }
    }

    public enum Admission { REQUEST_REJECTED, PLAYBACK_REJECTED, PLAYBACK_ACCEPTED_PENDING_VERIFICATION }
    public static final long MAX_DURATION_MS = 60_000;
    private final Thread ownerThread = Thread.currentThread();
    private final Set<Completion> pending = new LinkedHashSet<>();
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
        return CLIP_PRIORITY.getOrDefault(clip.toLowerCase(Locale.ROOT), 99);
    }

    public synchronized void setPluginEnabled(boolean enabled) {
        requireOwnerThread();
        this.pluginEnabled = enabled;
        if (!enabled) {
            for (ManagedTrackerState st : trackerStates.values()) {
                retire(st);
                st.closed = true;
            }
            pending.clear();
            trackerStates.clear();
            motionByEntity.clear();
        }
    }

    public boolean isPluginEnabled() {
        return pluginEnabled;
    }

    public synchronized CallbackTelemetry telemetry() {
        CallbackTelemetry snapshot = new CallbackTelemetry();
        snapshot.totalCallbacksInvoked = telemetry.totalCallbacksInvoked;
        snapshot.staleCallbacksRejected = telemetry.staleCallbacksRejected;
        snapshot.closedTrackerCallbacksRejected = telemetry.closedTrackerCallbacksRejected;
        snapshot.mainThreadCallbacksExecuted = telemetry.mainThreadCallbacksExecuted;
        snapshot.observedCallbackThreads.addAll(telemetry.observedCallbackThreads);
        return snapshot;
    }

    public int trackedCount() {
        requireOwnerThread();
        return trackerStates.size();
    }

    public ManagedTrackerState getState(Object trackerKey) {
        requireOwnerThread();
        return trackerStates.get(trackerKey);
    }

    public MotionState getOrCreateMotion(UUID entityId, String worldName, double x, double y, double z, boolean onGround, long suppressMs) {
        requireOwnerThread();
        MotionState ms = motionByEntity.computeIfAbsent(entityId, k -> new MotionState());
        ms.worldName = worldName;
        ms.x = x;
        ms.y = y;
        ms.z = z;
        ms.prevOnGround = onGround;
        ms.previousYaw = Float.NaN;
        if (suppressMs > 0) {
            ms.suppressUntilNano = nanoClock.getAsLong() + suppressMs * 1_000_000L;
        }
        return ms;
    }

    public void suppressMotion(UUID entityId, long msDuration) {
        requireOwnerThread();
        MotionState ms = motionByEntity.computeIfAbsent(entityId, k -> new MotionState());
        ms.suppressUntilNano = nanoClock.getAsLong() + msDuration * 1_000_000L;
        ms.idleHysteresis = 0;
        ms.previousYaw = Float.NaN;
    }

    public void onEntityQuit(UUID entityId) {
        requireOwnerThread();
        motionByEntity.remove(entityId);
        trackerStates.entrySet().removeIf(e -> {
            if (entityId.equals(e.getValue().ownerId)) {
                retire(e.getValue());
                e.getValue().closed = true;
                return true;
            }
            return false;
        });
    }

    public void onTrackerClosed(Object trackerKey) {
        requireOwnerThread();
        ManagedTrackerState st = trackerStates.remove(trackerKey);
        if (st != null) {
            retire(st);
            st.closed = true;
        }
    }

    public ManagedTrackerState registerOrGet(Object trackerKey, UUID ownerId, boolean[] outIsNew) {
        requireOwnerThread();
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
        requireOwnerThread();
        int removed = 0;
        Iterator<Map.Entry<Object, ManagedTrackerState>> it = trackerStates.entrySet().iterator();
        while (it.hasNext()) {
            Map.Entry<Object, ManagedTrackerState> e = it.next();
            if (e.getValue().closed || isClosedFn.test(e.getKey())) {
                retire(e.getValue());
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
        requireOwnerThread();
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
        ms.turnEligible = !worldJumpOrTp && onGround && !flying && !sneaking
                && horizDist < 0.01 && "idle".equals(desiredLoco);
        if (worldJumpOrTp) ms.previousYaw = Float.NaN;
        ms.currentLoco = desiredLoco;
        return desiredLoco;
    }

    public boolean sampleYawTurn(UUID owner, float yaw) {
        requireOwnerThread();
        MotionState ms = motionByEntity.get(owner);
        if (ms == null) return false;
        float delta = Math.abs((yaw - ms.previousYaw) % 360f);
        ms.previousYaw = yaw;
        return ms.turnEligible && Math.min(delta, 360f - delta) >= 12f;
    }

    public void applyTrackerLocomotion(Object trackerKey, UUID ownerId, String desiredLoco, boolean justLanded, boolean isNewTracker, TrackerDriver driver) {
        requireOwnerThread();
        if (!pluginEnabled || driver.isClosed()) {
            onTrackerClosed(trackerKey);
            return;
        }
        long now = nanoClock.getAsLong();
        ManagedTrackerState st = registerOrGet(trackerKey, ownerId, null);
        if (st.closed || !st.ownerId.equals(ownerId) || !retryStops(st, driver)) return;

        if (justLanded && (st.overrideClip == null || st.overridePriority > priorityOf("landing"))) {
            requestOverride(trackerKey, ownerId, "landing", 450L, false, driver);
        }

        if (st.overrideClip != null && st.finiteOverride && now - st.overrideExpiresAtNano >= 0) {
            if (!stopOverride(trackerKey, driver)) return;
        }

        int desiredPrio = priorityOf(desiredLoco);
        if (st.overrideClip != null && st.overridePriority <= desiredPrio) {
            return;
        }

        if (st.overrideClip != null && !stopOverride(trackerKey, driver)) return;
        if (!desiredLoco.equals(st.activeLocoClip) || isNewTracker) {
            String prev = st.activeLocoClip;
            if (!prev.isEmpty() && !"idle".equals(prev)) {
                st.activeLocoClip = "";
                if (!stopOrDefer(st, driver, prev)) return;
            }
            try {
                st.activeLocoClip = driver.playLoop(desiredLoco) ? desiredLoco : "";
            } catch (RuntimeException partialStart) {
                st.activeLocoClip = "";
                stopOrDefer(st, driver, desiredLoco);
            }
        }
    }

    public static long parseDuration(String clip, String input) {
        if (input == null) return "defeat".equals(clip) ? 0L : 900L;
        return Long.parseLong(input);
    }

    public static boolean validRequest(String clip, long durationMs, boolean hold) {
        return clip != null && CLIP_PRIORITY.containsKey(clip)
                && hold == "defeat".equals(clip)
                && durationMs >= (hold ? 0 : 1) && durationMs <= MAX_DURATION_MS;
    }

    public Admission requestOverride(Object trackerKey, UUID ownerId, String rawClip, long durationMs,
                                     boolean holdOnLast, TrackerDriver driver) {
        requireOwnerThread();
        String clip = rawClip == null ? null : rawClip.toLowerCase(Locale.ROOT);
        if (!pluginEnabled || !validRequest(clip, durationMs, holdOnLast) || driver.isClosed()) {
            return Admission.REQUEST_REJECTED;
        }
        ManagedTrackerState st = trackerStates.get(trackerKey);
        int priority = priorityOf(clip);
        if (st != null && (!st.ownerId.equals(ownerId) || st.closed || !st.pendingStops.isEmpty()
                || (st.overrideClip != null && st.overridePriority <= priority))) {
            return Admission.REQUEST_REJECTED;
        }
        try {
            if (!driver.hasClip(clip)) return Admission.REQUEST_REJECTED;
        } catch (RuntimeException unavailable) {
            return Admission.PLAYBACK_REJECTED;
        }
        if (st == null) st = registerOrGet(trackerKey, ownerId, null);
        Completion ticket = new Completion(trackerKey, st, st.playbackGeneration + 1, clip, driver);
        // BetterModel registers the new clip by name. Keep the previous clip until admission succeeds.
        boolean started;
        boolean uncertain = false;
        try {
            started = driver.playOneShotOrHold(clip, holdOnLast, () -> signal(ticket));
        } catch (RuntimeException ex) {
            started = false;
            uncertain = true;
        }
        if (!started || driver.isClosed() || st.closed || trackerStates.get(trackerKey) != st) {
            retireTicket(ticket);
            if (driver.isClosed()) onTrackerClosed(trackerKey);
            else if (uncertain || started) {
                if (clip.equals(st.activeLocoClip)) st.activeLocoClip = "";
                stopOrDefer(st, driver, clip);
            }
            return Admission.PLAYBACK_REJECTED;
        }
        String previous = st.overrideClip;
        String locomotion = st.activeLocoClip;
        retire(st);
        st.ticket = ticket;
        st.playbackGeneration = ticket.playbackGeneration;
        st.overrideClip = clip;
        st.overridePriority = priority;
        st.finiteOverride = durationMs != 0;
        st.overrideExpiresAtNano = durationMs == 0 ? 0 : nanoClock.getAsLong() + durationMs * 1_000_000L;
        st.activeLocoClip = "";
        boolean clean = previous == null || stopOrDefer(st, driver, previous);
        if (!locomotion.isEmpty() && !locomotion.equals(clip)) clean &= stopOrDefer(st, driver, locomotion);
        if (!clean) {
            clearOverride(st);
            stopOrDefer(st, driver, clip);
            return Admission.PLAYBACK_REJECTED;
        }
        return Admission.PLAYBACK_ACCEPTED_PENDING_VERIFICATION;
    }

    public boolean stopOverride(Object trackerKey, TrackerDriver driver) {
        requireOwnerThread();
        ManagedTrackerState st = trackerStates.get(trackerKey);
        if (st == null || st.closed || st.overrideClip == null) return false;
        String previous = st.overrideClip;
        clearOverride(st);
        return driver.isClosed() || stopOrDefer(st, driver, previous);
    }

    private boolean stopOrDefer(ManagedTrackerState st, TrackerDriver driver, String clip) {
        try {
            driver.stopClip(clip);
            st.pendingStops.remove(clip);
            return true;
        } catch (RuntimeException failedStop) {
            st.pendingStops.add(clip);
            return false;
        }
    }

    private boolean retryStops(ManagedTrackerState st, TrackerDriver driver) {
        if (st.pendingStops.isEmpty()) return true;
        for (String clip : List.copyOf(st.pendingStops)) stopOrDefer(st, driver, clip);
        return st.pendingStops.isEmpty();
    }

    private void clearOverride(ManagedTrackerState st) {
        retire(st);
        st.playbackGeneration++;
        st.overrideClip = null;
        st.overridePriority = 99;
        st.finiteOverride = false;
        st.overrideExpiresAtNano = 0;
        st.activeLocoClip = "";
    }

    private void retire(ManagedTrackerState st) {
        if (st.ticket != null) retireTicket(st.ticket);
        st.ticket = null;
    }

    private synchronized void retireTicket(Completion ticket) {
        ticket.retired = true;
        pending.remove(ticket);
    }

    // Worker entry point. Never touches tracker state or Bukkit scheduler.
    private synchronized void signal(Completion ticket) {
        if (!pluginEnabled) return;
        telemetry.totalCallbacksInvoked++;
        if (telemetry.observedCallbackThreads.size() < 32)
            telemetry.observedCallbackThreads.add(Thread.currentThread().getName());
        if (ticket.retired || ticket.signalled) {
            telemetry.staleCallbacksRejected++;
            return;
        }
        ticket.signalled = true;
        pending.add(ticket);
    }

    public synchronized int pendingCompletionCount() {
        return pending.size();
    }

    public void drainCompletions() {
        requireOwnerThread();
        List<Completion> batch;
        synchronized (this) {
            batch = List.copyOf(pending);
            pending.clear();
        }
        for (Completion t : batch) {
            if (t.driver.isClosed()) {
                onTrackerClosed(t.tracker);
                synchronized (this) { telemetry.closedTrackerCallbacksRejected++; }
                continue;
            }
            ManagedTrackerState st = trackerStates.get(t.tracker);
            if (st != null && st.ticket == t && st.ownerId.equals(t.owner))
                handleMainThreadCallback(t.tracker, t.trackerGeneration, t.playbackGeneration, t.clip);
        }
    }

    private void requireOwnerThread() {
        if (Thread.currentThread() != ownerThread)
            throw new IllegalStateException("AnimationController requires its owning thread");
    }

    public synchronized boolean handleMainThreadCallback(Object trackerKey, long trackerGeneration,
            long playbackGeneration, String clip) {
        requireOwnerThread();
        if (!pluginEnabled) return false;
        ManagedTrackerState st = trackerStates.get(trackerKey);
        if (st == null || st.closed) {
            telemetry.closedTrackerCallbacksRejected++;
            return false;
        }
        if (st.trackerGeneration != trackerGeneration || st.playbackGeneration != playbackGeneration
                || !Objects.equals(clip, st.overrideClip) || "defeat".equals(clip)) {
            telemetry.staleCallbacksRejected++;
            return false;
        }
        clearOverride(st);
        telemetry.mainThreadCallbacksExecuted++;
        return true;
    }
}

package com.ashenrealms.rpg.combat;

import com.ashenrealms.rpg.character.SessionRegistry;
import com.ashenrealms.rpg.resources.ResourceManager;
import com.ashenrealms.rpg.resources.ResourceType;

import java.util.ArrayList;
import java.util.OptionalLong;
import java.util.function.BiConsumer;
import java.util.function.Consumer;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicLong;

/** Confined to the gameplay thread. Timers are relative to one monotonic clock. */
public final class CombatLife {
    public enum Phase { ALIVE, DEATH_PENDING, PENALTY_COMMITTED, PENALTY_FAILED, RESPAWNED }
    public record Motion(double x, double y, double z) {}
    private static final AtomicLong deaths = new AtomicLong();
    private static final long SECOND = 1_000_000_000L;
    private static final class State {
        final SessionKey key;
        CombatClock.Deadline dodge, iframe, cast, shift, ground, grace, tag, immobilized;
        Phase phase = Phase.ALIVE;
        long deathId;
        OptionalLong lastDodge = OptionalLong.empty();
        boolean recovered, spendingStamina;
        final Map<String, CombatClock.Deadline> periods = new HashMap<>();
        State(SessionKey key) { this.key = key; }
    }
    private final Map<UUID, State> states = new HashMap<>();
    private final Map<UUID, Map<String, CombatClock.Deadline>> longCooldowns = new HashMap<>();
    private final SessionRegistry sessions;
    private final ResourceManager resources;
    public final CombatClock clock;
    final ShieldManager shields = new ShieldManager();
    final PoiseManager poise = new PoiseManager();
    final CcDrTracker cc = new CcDrTracker();
    private final List<Consumer<SessionKey>> dodgeObservers=new ArrayList<>();
    private final List<BiConsumer<SessionKey,Boolean>> retireObservers=new ArrayList<>();
    public Runnable observeRetirement(BiConsumer<SessionKey,Boolean> observer) {
        retireObservers.add(observer); return () -> retireObservers.remove(observer);
    }
    private void retire(SessionKey key,boolean death) {
        for (var observer:List.copyOf(retireObservers)) observer.accept(key,death);
    }
    public Runnable observeDodge(Consumer<SessionKey> observer) {
        dodgeObservers.add(observer); return () -> dodgeObservers.remove(observer);
    }
    public OptionalLong lastDodgeNanos(SessionKey key) {
        return current(key)?states.get(key.uuid()).lastDodge:OptionalLong.empty();
    }
    public long deathId(SessionKey key) { return current(key)?states.get(key.uuid()).deathId:0; }

    /**
     * Ensures the process-wide death sequence starts strictly above any persisted {@code deathId}
     * after a server restart so new deaths never collide with historical ledger entries.
     */
    public static void ensureDeathSequenceAtLeast(long minFloor) {
        if (minFloor > 0L) {
            deaths.updateAndGet(cur -> Math.max(cur, minFloor));
        }
    }
    public ShieldManager shields() { return shields; }
    private boolean closed;

    public CombatLife(SessionRegistry sessions, ResourceManager resources, CombatClock clock) {
        this.sessions = sessions;
        this.resources = resources;
        this.clock = clock;
    }

    public boolean enter(SessionKey key) {
        if (closed || !sessions.isCurrent(key.uuid(), key.sessionEpoch())) return false;
        State old = states.get(key.uuid());
        if (old != null && old.key.equals(key)) return true;
        if (old != null) quit(old.key);
        states.put(key.uuid(), new State(key));
        return true;
    }

    public boolean current(SessionKey key) {
        if (closed || key == null) return false;
        State state = states.get(key.uuid());
        return state != null && state.key.equals(key) && sessions.isCurrent(key.uuid(), key.sessionEpoch());
    }

    public void quit(SessionKey key) {
        State state = states.get(key.uuid());
        if (state == null || !state.key.equals(key)) return;
        states.remove(key.uuid());
        retire(key,false);
        clearEffects(key);
    }

    private void clearEffects(SessionKey key) {
        shields.clearSession(key);
        poise.clearSession(key);
        cc.clearSession(key);
    }

    public double grantShield(SessionKey key, ShieldGrant grant) {
        return alive(key) ? shields.grant(key, grant, resources.getMax(key.uuid(), ResourceType.HP), clock.monotonicNanos()) : 0;
    }

    public double shieldTotal(SessionKey key) {
        return current(key) ? shields.totalShield(key, clock.monotonicNanos()) : 0;
    }

    public double slowRatio(SessionKey key) {
        return current(key) ? cc.activeSlowRatio(key, clock.monotonicNanos()) : 0;
    }

    public boolean staggered(SessionKey key) { return current(key) && poise.isStaggered(key, clock.monotonicNanos()); }

    public void close() {
        closed = true;
        for (State state : List.copyOf(states.values())) quit(state.key);
        longCooldowns.clear();
    }

    private boolean active(CombatClock.Deadline deadline) {
        return deadline != null && deadline.isActiveAt(clock.monotonicNanos());
    }

    public boolean immuneFrame(SessionKey key) { return current(key) && active(states.get(key.uuid()).iframe); }
    public boolean grace(SessionKey key) { return current(key) && active(states.get(key.uuid()).grace); }
    public CombatClock.Deadline combatDeadline(SessionKey key) {
        return tagged(key) ? states.get(key.uuid()).tag : null;
    }

    /** Called only after character and resource admission. Never restart the six seconds. */
    public void resumeCombatTag(SessionKey key, CombatClock.Deadline original) {
        if (alive(key) && !tagged(key) && active(original)) states.get(key.uuid()).tag = original;
    }

    public boolean tagged(SessionKey key) { return current(key) && active(states.get(key.uuid()).tag); }
    public void attack(SessionKey key) { if (current(key)) states.get(key.uuid()).grace = null; }
    public void tag(SessionKey key) { if (current(key)) states.get(key.uuid()).tag = clock.deadlineAfter(6 * SECOND); }
    public void grounded(SessionKey key) {
        if (current(key)) states.get(key.uuid()).ground = clock.deadlineAfter(100_000_001L);
    }

    public boolean pressShift(SessionKey key) {
        if (!current(key)) return false;
        State state = states.get(key.uuid());
        boolean second = active(state.shift);
        state.shift = second ? null : clock.deadlineAfter(300_000_001L);
        return second;
    }

    public static boolean swapSlot(int slot) { return slot >= 0 && slot < 7; }

    public boolean dodge(SessionKey key, boolean umbrakin, double agility) {
        if (!current(key)) return false;
        State s = states.get(key.uuid());
        if (!alive(key) || s.spendingStamina || active(s.dodge) || active(s.cast) || active(s.immobilized)
                || poise.isStaggered(key, clock.monotonicNanos())) return false;
        s.spendingStamina = true;
        try {
            if (!resources.consume(key.uuid(), ResourceType.STA, umbrakin ? 22.5 : 25).isSuccess()) return false;
        } finally {
            s.spendingStamina = false;
        }
        if (!alive(key)) return false;
        double agi = Math.max(0, agility);
        double seconds = Math.max(1.10, 1.20 * (1 - 0.18 * agi / (agi + 180)));
        s.dodge = clock.deadlineAfter(Math.round(seconds * SECOND));
        s.iframe = clock.deadlineAfter(400_000_000L);
        s.cast = s.iframe;
        s.lastDodge=OptionalLong.of(s.iframe.startedAt());
        for (var observer:List.copyOf(dodgeObservers)) observer.accept(key);
        s.shift = null;
        return true;
    }

    public boolean castLocked(SessionKey key) { return current(key) && active(states.get(key.uuid()).cast); }
    public CombatClock.Deadline acceptSkillControl(SessionKey key, CcInput input) {
        if (input.kind() != CcInput.Kind.HARD_CC && input.kind() != CcInput.Kind.ROOT)
            throw new IllegalArgumentException("Expected hard CC or root");
        if (!alive(key)) return null;
        long now = clock.monotonicNanos();
        long duration = cc.applySkillControl(key, input, now).effectiveDuration();
        return duration > 0 ? new CombatClock.Deadline(now, duration) : null;
    }

    public void syncSkillControl(SessionKey key, CombatClock.Deadline hard, CombatClock.Deadline root) {
        if (alive(key)) states.get(key.uuid()).immobilized = cc.replaceSkillControl(key, hard, root, clock.monotonicNanos());
    }

    public CcResult applyControl(SessionKey key, CcInput input) {
        if (!alive(key)) return new CcResult(0, false, 0);
        long now = clock.monotonicNanos();
        CcResult result = cc.apply(key, input, now);
        if (input.kind() == CcInput.Kind.HARD_CC || input.kind() == CcInput.Kind.ROOT) {
            State state = states.get(key.uuid());
            var old = state.immobilized;
            long left = old != null && old.isActiveAt(now) ? old.durationNanos() - (now - old.startedAt()) : 0;
            if (result.effectiveDuration() > left) state.immobilized = new CombatClock.Deadline(now, result.effectiveDuration());
        }
        return result;
    }
    public void lockCast(SessionKey key, long nanos) {
        if (current(key)) states.get(key.uuid()).cast = clock.deadlineAfter(nanos);
    }

    public Motion motion(SessionKey key, double yawDegrees, double vertical, boolean grounded) {
        double yaw = Math.toRadians(yawDegrees);
        boolean hop = grounded || (current(key) && active(states.get(key.uuid()).ground));
        return new Motion(-Math.sin(yaw) * 1.10, vertical + (hop ? 0.15 : 0), Math.cos(yaw) * 1.10);
    }

    public boolean periodDue(SessionKey key, String name, long period) {
        if (!current(key)) return false;
        var periods = states.get(key.uuid()).periods;
        if (active(periods.get(name))) return false;
        periods.put(name, clock.deadlineAfter(period));
        return true;
    }

    public void keepCooldown(SessionKey key, String skill, long duration) {
        if (current(key) && duration > 15 * SECOND) longCooldowns.computeIfAbsent(key.uuid(), id -> new HashMap<>())
                .put(skill, clock.deadlineAfter(duration));
    }

    public boolean coolingDown(SessionKey key, String skill) {
        var entries = longCooldowns.get(key.uuid());
        return current(key) && entries != null && active(entries.get(skill));
    }

    public void advance(SessionKey key) {
        if (current(key) && alive(key) && poise.pollStaggerEndedRefill(key, clock.monotonicNanos())) {
            refill(key, ResourceType.POISE);
        }
    }

    public void tick() {
        shields.sweepExpired(clock.monotonicNanos());
        for (State s : List.copyOf(states.values())) advance(s.key);
        longCooldowns.values().removeIf(entries -> {
            entries.values().removeIf(d -> !active(d));
            return entries.isEmpty();
        });
    }

    public boolean alive(SessionKey key) {
        if (!current(key)) return false;
        Phase phase = states.get(key.uuid()).phase;
        return phase == Phase.ALIVE || phase == Phase.RESPAWNED;
    }

    public long claim(SessionKey key) {
        if (!alive(key)) return 0;
        State state = states.get(key.uuid());
        state.phase = Phase.DEATH_PENDING;
        retire(key,true);
        state.recovered = false;
        state.deathId = deaths.updateAndGet(Math::incrementExact);
        return state.deathId;
    }

    public void settle(SessionKey key, long id, boolean success) {
        if (!current(key)) return;
        State state = states.get(key.uuid());
        if (state.deathId != id || state.phase != Phase.DEATH_PENDING) return;
        state.phase = state.recovered ? Phase.RESPAWNED : success ? Phase.PENALTY_COMMITTED : Phase.PENALTY_FAILED;
    }

    public boolean recover(SessionKey key, Runnable durability) {
        if (!current(key) || !resources.hasActiveEntry(key.uuid())) return false;
        State s = states.get(key.uuid());
        if (s.recovered && resources.getCurrent(key.uuid(), ResourceType.HP) > 0) return false;
        for (ResourceType type : ResourceType.values()) refill(key, type);
        clearEffects(key);
        s.dodge = s.iframe = s.cast = s.shift = s.tag = s.ground = s.immobilized = null;
        s.periods.clear();
        s.lastDodge=OptionalLong.empty();
        s.grace = clock.deadlineAfter(3 * SECOND);
        durability.run();
        s.recovered = true;
        if (s.phase != Phase.DEATH_PENDING) s.phase = Phase.RESPAWNED;
        return true;
    }

    private void refill(SessionKey key, ResourceType type) {
        resources.restore(key.uuid(), type, resources.getMax(key.uuid(), type));
    }

    public record Status(boolean alive, boolean deathPending, long staggerRemainingNanos,
                         long staggerImmuneRemainingNanos, long stunRemainingNanos, long rootRemainingNanos,
                         double slowRatio, long slowRemainingNanos, long ccImmuneRemainingNanos,
                         long combatTagRemainingNanos, long graceRemainingNanos, long iframeRemainingNanos,
                         long dodgeCooldownRemainingNanos, double shieldTotal) {}

    public Status peekStatus(SessionKey key, long now) {
        if (!current(key)) return new Status(false, false, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0);
        State state = states.get(key.uuid());
        var breaks = poise.peekStatus(key, now);
        var control = cc.peekStatus(key, now);
        return new Status(alive(key), state.phase == Phase.DEATH_PENDING, breaks.staggerRemainingNanos(),
                breaks.immunityRemainingNanos(), control.stunRemainingNanos(), control.rootRemainingNanos(), control.slowRatio(),
                control.slowRemainingNanos(), control.immunityRemainingNanos(), RemainingTime.nanos(state.tag, now),
                RemainingTime.nanos(state.grace, now), RemainingTime.nanos(state.iframe, now),
                RemainingTime.nanos(state.dodge, now), shields.peekTotalShield(key, now));
    }
}

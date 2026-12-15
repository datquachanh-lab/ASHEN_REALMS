package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.combat.CombatClock;
import com.ashenrealms.rpg.combat.CombatClock.Deadline;
import java.util.HashMap;
import java.util.Map;
import java.util.Objects;
import java.util.UUID;

/** Owner-thread RAM state. All reads and mutations use the same monotonic clock domain. */
public final class CooldownManager {
    private static final long SECOND = 1_000_000_000L;
    private static final long LONG_THRESHOLD = 15 * SECOND;
    private static final String FOCUS = SkillBehaviorId.ELVEN_FOCUS.id();
    private final CombatClock clock;
    private final long focusCdNanos;
    private final long readyNanos;
    private final long actionFloorNanos;
    private final double focusReduction;
    private final double cdrCap;
    private final double ultimateShave;
    private final double skillFloor;
    private final Map<UUID, State> players = new HashMap<>();

    private final class State {
        final Map<String, Deadline> skills = new HashMap<>();
        final Map<String, Deadline> internal = new HashMap<>();
        Deadline ready;
        Deadline standardGcd;
        Deadline microGcd;

        void advance(long now) {
            if (ready != null && !ready.isActiveAt(now)) {
                skills.put(FOCUS, new Deadline(ready.startedAt() + ready.durationNanos(), focusCdNanos));
                ready = null;
            }
            skills.values().removeIf(d -> !d.isActiveAt(now));
            internal.values().removeIf(d -> !d.isActiveAt(now));
            if (!active(standardGcd, now)) standardGcd = null;
            if (!active(microGcd, now)) microGcd = null;
        }

        boolean empty() {
            return ready == null && standardGcd == null && microGcd == null && skills.isEmpty() && internal.isEmpty();
        }

        boolean gated(boolean micro, long now) {
            return active(microGcd, now) || (!micro && active(standardGcd, now));
        }

        void startGcd(boolean micro, long now) {
            if (micro) microGcd = new Deadline(now, SECOND / 4);
            standardGcd = new Deadline(now, actionFloorNanos);
        }
    }

    public CooldownManager(CombatClock clock, SkillCatalog catalog) {
        this(clock, catalog.get(FOCUS));
    }

    CooldownManager(CombatClock clock, SkillDefinition focus) {
        this.clock = Objects.requireNonNull(clock);
        if (focus.behavior() != SkillBehaviorId.ELVEN_FOCUS) throw new IllegalArgumentException("Expected Elven Focus");
        focusCdNanos = Math.round(focus.cooldownSec() * SECOND);
        readyNanos = Math.round(focus.durationSec() * SECOND);
        actionFloorNanos = Math.round(focus.parameters().get("action-floor-sec") * SECOND);
        focusReduction = focus.parameters().get("cdr");
        cdrCap = focus.parameters().get("total-cdr-cap");
        ultimateShave = focus.parameters().get("ultimate-shave-sec");
        skillFloor = focus.parameters().get("skill-floor-sec");
    }

    private static boolean active(Deadline deadline, long now) { return deadline != null && deadline.isActiveAt(now); }

    private State state(UUID player, long now) {
        State state = players.computeIfAbsent(player, ignored -> new State());
        state.advance(now);
        return state;
    }

    public boolean activateElvenFocus(UUID player, long now) {
        State state = state(player, now);
        if (state.ready != null || state.skills.containsKey(FOCUS) || state.gated(true, now)) return false;
        state.ready = new Deadline(now, readyNanos);
        state.startGcd(true, now);
        return true;
    }

    /** Called at settlement; unsuccessful casts never start or consume deadlines. Slot 1 has its own cadence. */
    public boolean commit(UUID player, SkillDefinition skill, boolean successful, double existingCdr) {
        if (!successful) return false;
        if (!Double.isFinite(existingCdr) || existingCdr < 0 || existingCdr > 1) {
            throw new IllegalArgumentException("CDR must be a fraction");
        }
        if (skill.slot() == 1) return true;
        long now = clock.monotonicNanos();
        if (skill.behavior() == SkillBehaviorId.ELVEN_FOCUS) return activateElvenFocus(player, now);
        State state = state(player, now);
        if (state.skills.containsKey(skill.id()) || state.gated(skill.microGcd(), now)) return false;

        double base = skill.cooldownSec();
        double effective = base * (1 - Math.min(cdrCap, existingCdr));
        if (state.ready != null && skill.ownerType() == SkillDefinition.OwnerType.CLASS) {
            double shave = effective * focusReduction;
            if (skill.ultimate()) shave = Math.min(ultimateShave, shave);
            effective = Math.max((1 - cdrCap) * base, effective - shave);
            state.ready = null;
            state.skills.put(FOCUS, new Deadline(now, focusCdNanos));
        }
        long duration = Math.round(Math.max(skillFloor, effective) * SECOND);
        state.skills.put(skill.id(), new Deadline(now, duration));
        state.startGcd(skill.microGcd(), now);
        return true;
    }

    public long remaining(UUID player, String skill) {
        long now = clock.monotonicNanos();
        State state = players.get(player);
        if (state == null) return 0;
        state.advance(now);
        Deadline deadline = state.skills.get(skill);
        return deadline == null ? 0 : deadline.durationNanos() - (now - deadline.startedAt());
    }

    public boolean focusReady(UUID player) {
        State state = players.get(player);
        if (state == null) return false;
        state.advance(clock.monotonicNanos());
        return state.ready != null;
    }

    public boolean tryInternal(UUID player, String key, long nanos) {
        long now = clock.monotonicNanos();
        State state = state(player, now);
        if (active(state.internal.get(key), now)) return false;
        state.internal.put(key, new Deadline(now, nanos));
        return true;
    }

    public void onDeath(UUID player) {
        long now = clock.monotonicNanos();
        State state = players.get(player);
        if (state == null) return;
        state.advance(now);
        state.skills.values().removeIf(d -> d.durationNanos() <= LONG_THRESHOLD);
        state.internal.values().removeIf(d -> d.durationNanos() <= LONG_THRESHOLD);
        state.ready = null;
        state.standardGcd = null;
        state.microGcd = null;
        if (state.empty()) players.remove(player);
    }

    public void onQuit(UUID player) {
        State state = players.get(player);
        if (state == null) return;
        state.advance(clock.monotonicNanos());
        if (state.empty()) players.remove(player);
    }

    public void pruneExpired(long now) {
        players.values().removeIf(state -> {
            state.advance(now);
            return state.empty();
        });
    }

    public int trackedPlayers() { return players.size(); }

    public record Peek(long skillRemainingNanos, long gcdRemainingNanos,
                       long focusReadyRemainingNanos, long focusCooldownRemainingNanos) {}

    public Peek peek(UUID id, String skill, int slot, boolean micro, long now) {
        State state = players.get(id);
        if (state == null) return new Peek(0, 0, 0, 0);
        long gcd = nanosLeft(state.microGcd, now);
        if (!micro) gcd = Math.max(gcd, nanosLeft(state.standardGcd, now));
        return new Peek(nanosLeft(state.skills.get(skill), now), slot == 1 ? 0 : gcd,
                nanosLeft(state.ready, now), nanosLeft(state.skills.get(FOCUS), now));
    }

    private static long nanosLeft(Deadline deadline, long now) {
        return com.ashenrealms.rpg.combat.RemainingTime.nanos(deadline, now);
    }
}

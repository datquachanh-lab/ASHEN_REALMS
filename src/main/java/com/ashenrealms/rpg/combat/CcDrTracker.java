package com.ashenrealms.rpg.combat;

import java.util.ArrayList;
import java.util.List;

public final class CcDrTracker {
    private static final long WINDOW_NANOS = 12_000_000_000L;
    private static final long IMMUNITY_NANOS = 3_000_000_000L;
    private final SessionStates<State> sessions = new SessionStates<>();
    private record Slow(double ratio, CombatClock.Deadline expiry) {}

    static final class State {
        CombatClock.Deadline window;
        CombatClock.Deadline immunity;
        // Player-only observation of durations accepted by DR. Movement uses CombatLife's own lock.
        CombatClock.Deadline stun, skillStun;
        CombatClock.Deadline root, skillRoot;
        int accepted;
        final List<Slow> slows = new ArrayList<>();

        void advance(long now) {
            slows.removeIf(slow -> !slow.expiry().isActiveAt(now));
            if (immunity != null && !immunity.isActiveAt(now)) immunity = null;
            if (window != null && !window.isActiveAt(now)) {
                window = null;
                accepted = 0;
            }
        }
    }

    // The DR window belongs to the session. A cleanse only replaces the skill timer.
    CcResult applySkillControl(SessionKey key, CcInput input, long now) {
        State state = sessions.acquire(key, State::new);
        return state == null ? new CcResult(0, false, 0) : apply(state, input, now);
    }

    CombatClock.Deadline replaceSkillControl(SessionKey key, CombatClock.Deadline hard,
                                               CombatClock.Deadline root, long now) {
        State state = sessions.peek(key);
        if (state == null) return null;
        state.skillStun = hard;
        state.skillRoot = root;
        CombatClock.Deadline longest = state.stun;
        if (RemainingTime.nanos(state.root, now) > RemainingTime.nanos(longest, now)) longest = state.root;
        if (RemainingTime.nanos(hard, now) > RemainingTime.nanos(longest, now)) longest = hard;
        return RemainingTime.nanos(root, now) > RemainingTime.nanos(longest, now) ? root : longest;
    }

    public CcResult apply(SessionKey key, CcInput input, long now) {
        State state = sessions.acquire(key, State::new);
        if (state == null) return new CcResult(0, false, 0);
        CcResult result = apply(state, input, now);
        long duration = result.effectiveDuration();
        if (input.kind() == CcInput.Kind.HARD_CC && duration > RemainingTime.nanos(state.stun, now)) {
            state.stun = new CombatClock.Deadline(now, duration);
        } else if (input.kind() == CcInput.Kind.ROOT && duration > RemainingTime.nanos(state.root, now)) {
            state.root = new CombatClock.Deadline(now, duration);
        }
        return result;
    }

    static CcResult apply(State state,CcInput input,long now) {
        state.advance(now);
        if (input.kind() == CcInput.Kind.SLOW) {
            double ratio = Math.min(input.slowRatio(), input.isBoss() ? 0.30 : 0.50);
            state.slows.add(new Slow(ratio, new CombatClock.Deadline(now, input.baseNanos())));
            return new CcResult(input.baseNanos(), false, 0);
        }
        if (input.isBoss()) return new CcResult(0, true, input.bossPoiseDamage());
        if (input.kind() == CcInput.Kind.KNOCKBACK) return new CcResult(input.baseNanos(), false, 0);
        if (state.immunity != null) return new CcResult(0, true, 0);
        if (state.accepted == 3) {
            state.immunity = new CombatClock.Deadline(now, IMMUNITY_NANOS);
            state.window = null;
            state.accepted = 0;
            return new CcResult(0, true, 0);
        }
        if (state.accepted == 0) state.window = new CombatClock.Deadline(now, WINDOW_NANOS);
        int divisor = 1 << state.accepted;
        state.accepted++;
        return new CcResult(input.baseNanos() / divisor, false, 0);
    }

    public double activeSlowRatio(SessionKey key, long now) {
        State state = sessions.read(key);
        if (state == null) return 0;
        return slow(state,now);
    }

    static double slow(State state,long now) {
        state.advance(now);
        return state.slows.stream().mapToDouble(Slow::ratio).max().orElse(0);
    }

    public void clearSession(SessionKey key) {
        sessions.clear(key);
    }

    public record Status(double slowRatio, long slowRemainingNanos, long immunityRemainingNanos,
                         long stunRemainingNanos, long rootRemainingNanos) {}

    public Status peekStatus(SessionKey key, long now) {
        State state = sessions.peek(key);
        if (state == null) return new Status(0, 0, 0, 0, 0);
        double ratio = 0;
        long remaining = 0;
        for (Slow slow : state.slows) {
            long ttl = RemainingTime.nanos(slow.expiry(), now);
            if (ttl > 0 && (slow.ratio() > ratio || (slow.ratio() == ratio && ttl > remaining))) {
                ratio = slow.ratio();
                remaining = ttl;
            }
        }
        return new Status(ratio, remaining, RemainingTime.nanos(state.immunity, now),
                Math.max(RemainingTime.nanos(state.stun, now), RemainingTime.nanos(state.skillStun, now)),
                Math.max(RemainingTime.nanos(state.root, now), RemainingTime.nanos(state.skillRoot, now)));
    }
}

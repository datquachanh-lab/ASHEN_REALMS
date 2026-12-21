package com.ashenrealms.rpg.combat;

/** Evaluate and apply one hit on the owning thread before evaluating the next hit on that session. */
public final class PoiseManager {
    private static final long IMMUNITY_NANOS = 2_500_000_000L;
    private final SessionStates<State> sessions = new SessionStates<>();

    static final class State {
        PoiseInput pendingHit;
        CombatClock.Deadline stagger;
        CombatClock.Deadline protection;
        boolean bossBreak;
        int refillsDue;

        void advance(long now) {
            if (stagger != null && !stagger.isActiveAt(now)) {
                stagger = null;
                refillsDue++;
            }
            if (protection != null && !protection.isActiveAt(now)) protection = null;
        }
    }

    public PoiseImpact evaluate(SessionKey key, PoiseInput input, long now) {
        double scaled = input.basePoise() * (1 + 0.03 * (input.level() - 1));
        double ratio = input.shieldAbsorbedAll() || input.hyperArmor() ? 0.5 : 1;
        var impact = new PoiseImpact(scaled * ratio);
        State state = sessions.acquire(key, State::new);
        if (state == null) return new PoiseImpact(0);
        state.advance(now);
        state.pendingHit = input;
        return impact;
    }

    public StaggerResult onPoiseApplied(SessionKey key, AppliedLoss loss, long now) {
        State state = at(key, now);
        return finish(state,loss,now);
    }

    static StaggerResult finish(State state,AppliedLoss loss,long now) {
        return finish(state,loss,now,false);
    }
    static StaggerResult finish(State state,AppliedLoss loss,long now,boolean coreBreak) {
        return finish(state,loss,now,coreBreak,false);
    }
    static StaggerResult finish(State state,AppliedLoss loss,long now,boolean coreBreak,boolean guardian) {
        if (state == null || state.pendingHit == null) return StaggerResult.NONE;
        PoiseInput hit = state.pendingHit;
        state.pendingHit = null;
        if (loss.status() != AppliedLoss.Status.APPLIED || !loss.crossedZero() || state.protection != null) {
            return StaggerResult.NONE;
        }
        long duration = guardian ? 2_000_000_000L : coreBreak && hit.target()==TargetKind.BOSS ? 1_500_000_000L : hit.target().staggerNanos;
        state.stagger = new CombatClock.Deadline(now, duration);
        state.protection = new CombatClock.Deadline(now, duration + IMMUNITY_NANOS);
        state.bossBreak = hit.target() == TargetKind.BOSS;
        return new StaggerResult(true, duration, guardian ? .50 : state.bossBreak ? 0.15 : 0,
                hit.casting(), hit.casting() ? 0.5 : 0, hit.casting() ? 2_000_000_000L : 0);
    }

    public boolean isStaggered(SessionKey key, long now) {
        State state = at(key, now);
        return state != null && state.stagger != null;
    }

    public boolean isStaggerImmune(SessionKey key, long now) {
        State state = at(key, now);
        return state != null && state.stagger == null && state.protection != null;
    }

    public boolean isBossBreakVulnerable(SessionKey key, long now) {
        State state = at(key, now);
        return state != null && state.stagger != null && state.bossBreak;
    }

    public boolean pollStaggerEndedRefill(SessionKey key, long now) {
        State state = at(key, now);
        if (state == null || state.refillsDue == 0) return false;
        state.refillsDue--;
        return true;
    }

    private State at(SessionKey key, long now) {
        State state = sessions.read(key);
        if (state != null) state.advance(now);
        return state;
    }

    public void clearSession(SessionKey key) {
        sessions.clear(key);
    }

    public record Status(long staggerRemainingNanos, long immunityRemainingNanos) {}

    public Status peekStatus(SessionKey key, long now) {
        State state = sessions.peek(key);
        if (state == null) return new Status(0, 0);
        long stagger = RemainingTime.nanos(state.stagger, now);
        return new Status(stagger, stagger > 0 ? 0 : RemainingTime.nanos(state.protection, now));
    }
}

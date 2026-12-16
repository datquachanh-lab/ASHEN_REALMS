package com.ashenrealms.rpg.hud;

import com.ashenrealms.rpg.combat.CombatClock;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import java.util.Objects;
import static com.ashenrealms.rpg.hud.ActionBarDecision.Reason.*;

/** One instance per admitted life. Its owner supplies the latest background key at each evaluation. */
public final class HudThrottlePolicy {
    public static final long POLL_NANOS = 200_000_000L;
    public static final long TTL_NANOS = 1_500_000_000L;
    public record Alert(int priority, String text, long expiryNanos) {
        public Alert { Objects.requireNonNull(text); }
    }
    public record Telemetry(long evaluations, long sentChanged, long sentTtlRefresh, long sentAlert,
                            long skippedUnchanged, long skippedThrottled, long skippedUnavailable) {}

    private final CombatClock clock;
    private final Life owner;
    private String lastText;
    private long lastSend, lastTick;
    private Alert alert;
    private long evaluations, changed, refreshed, alerts, unchanged, throttled, unavailable;

    public HudThrottlePolicy(CombatClock clock, Life owner) {
        this.clock = Objects.requireNonNull(clock);
        this.owner = Objects.requireNonNull(owner);
    }

    public void offerAlert(Life life, Alert offered) {
        long now = clock.monotonicNanos();
        if (!owner.equals(life) || offered.expiryNanos() - now <= 0) return;
        if (alert == null || alert.expiryNanos() - now <= 0 || offered.priority() >= alert.priority()) alert = offered;
    }

    public ActionBarDecision evaluate(Life life, long tick, HudRenderedKey background) {
        evaluations++;
        if (!owner.equals(life) || background == null) {
            unavailable++;
            return new ActionBarDecision(false, "", SKIPPED_UNAVAILABLE);
        }
        long now = clock.monotonicNanos();
        if (alert != null && alert.expiryNanos() - now <= 0) alert = null;
        String text = alert == null ? background.text() : alert.text();
        boolean same = text.equals(lastText);
        // Clearing a settled background needs one send, never a periodic blank refresh.
        if (same && (text.isEmpty() || now - lastSend < TTL_NANOS)) {
            unchanged++;
            return new ActionBarDecision(false, "", SKIPPED_UNCHANGED);
        }
        if (lastText != null && (tick == lastTick || now - lastSend < POLL_NANOS)) {
            throttled++;
            return new ActionBarDecision(false, "", SKIPPED_THROTTLED);
        }
        lastText = text;
        lastTick = tick;
        lastSend = now;
        if (same) {
            refreshed++;
            return new ActionBarDecision(true, text, TTL_REFRESH);
        }
        if (alert != null) {
            alerts++;
            return new ActionBarDecision(true, text, ALERT);
        }
        changed++;
        return new ActionBarDecision(true, text, CHANGED);
    }

    public Telemetry telemetry() {
        return new Telemetry(evaluations, changed, refreshed, alerts, unchanged, throttled, unavailable);
    }
}

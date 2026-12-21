package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.CombatClock;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.hud.ActionBarDecision;
import com.ashenrealms.rpg.hud.ActionBarFormatter;
import com.ashenrealms.rpg.hud.HudPlayerSnapshot;
import com.ashenrealms.rpg.hud.HudRenderedKey;
import com.ashenrealms.rpg.hud.HudThrottlePolicy;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import net.kyori.adventure.text.Component;
import org.bukkit.entity.Player;

import java.util.HashMap;
import java.util.Map;
import java.util.Objects;
import java.util.UUID;

/**
 * Single Main-Thread owner of ActionBar rendering and priority/TTL arbitration (Q06 A).
 * Evaluates {@link HudThrottlePolicy} before allocating any Adventure {@link Component}.
 */
public final class ActionBarPublisher implements AutoCloseable {

    public record Telemetry(
            long evaluations,
            long componentAllocations,
            long actionBarSends,
            long skippedUnchanged,
            long skippedThrottled,
            long ttlResends,
            long alerts
    ) {}

    private static final class Entry {
        final Life owner;
        final HudThrottlePolicy policy;
        boolean reading;
        long readUntil;

        Entry(Life owner, CombatClock clock) {
            this.owner = owner;
            this.policy = new HudThrottlePolicy(clock, owner);
        }
    }

    private final java.util.function.Predicate<Player> panelOpen;
    private final CombatClock clock;
    private final Map<UUID, Entry> entries = new HashMap<>();
    private boolean open = true;

    private long evaluations;
    private long componentAllocations;
    private long actionBarSends;
    private long skippedUnchanged;
    private long skippedThrottled;
    private long ttlResends;
    private long alerts;

    public ActionBarPublisher(CombatClock clock) {
        this(clock, com.ashenrealms.rpg.gui.AshenGuiHolder::hasOpenPanel);
    }

    ActionBarPublisher(CombatClock clock, java.util.function.Predicate<Player> panelOpen) {
        this.panelOpen = Objects.requireNonNull(panelOpen);
        this.clock = Objects.requireNonNull(clock, "clock must not be null");
    }

    public void admit(Life life) {
        if (!open || life == null) return;
        Entry existing = entries.get(life.id());
        if (existing != null && existing.owner.equals(life)) return;
        entries.put(life.id(), new Entry(life, clock));
    }

    public void retire(Life life) {
        if (life == null) return;
        Entry existing = entries.get(life.id());
        if (existing != null && existing.owner.equals(life)) {
            entries.remove(life.id());
        }
    }

    public void retire(UUID playerId) {
        if (playerId != null) {
            entries.remove(playerId);
        }
    }

    void readingProfile(SessionKey session, UUID world) {
        if (!open || session == null) return;
        Entry entry = entries.get(session.uuid());
        if (entry != null && entry.owner.session().equals(session) && entry.owner.world().equals(world))
            readingChat(entry.owner);
    }

    /** One Vanilla chat fade interval. Retirement discards the deadline with its life. */
    void readingChat(Life life) {
        if (!open || life == null) return;
        Entry entry = entries.get(life.id());
        if (entry == null || !entry.owner.equals(life)) return;
        entry.reading = true;
        entry.readUntil = clock.monotonicNanos() + 10_000_000_000L;
    }

    public void offerAlert(Life life, HudThrottlePolicy.Alert alert) {
        if (!open || life == null || alert == null) return;
        Entry entry = entries.get(life.id());
        if (entry != null && entry.owner.equals(life)) {
            entry.policy.offerAlert(life, alert);
        }
    }

    /**
     * Evaluates the throttle policy and sends the ActionBar only when a send is required.
     * Returns the decision so callers and tests can observe skip reasons directly.
     */
    public ActionBarDecision publish(Player player, Life life, HudPlayerSnapshot snapshot, long tick) {
        evaluations++;
        if (!open || player == null || life == null || snapshot == null
                || !player.isOnline()
                || !player.getUniqueId().equals(life.id())
                || !player.getWorld().getUID().equals(life.world())) {
            return new ActionBarDecision(false, "", ActionBarDecision.Reason.SKIPPED_UNAVAILABLE);
        }

        Entry entry = entries.get(life.id());
        if (entry == null || !entry.owner.equals(life)) {
            return new ActionBarDecision(false, "", ActionBarDecision.Reason.SKIPPED_UNAVAILABLE);
        }

        if (entry.reading && entry.readUntil - clock.monotonicNanos() <= 0) entry.reading = false;
        HudRenderedKey key = ActionBarFormatter.format(snapshot, entry.reading || panelOpen.test(player));
        ActionBarDecision decision = entry.policy.evaluate(life, tick, key);
        if (!decision.shouldSend()) {
            if (decision.reason() == ActionBarDecision.Reason.SKIPPED_UNCHANGED) {
                skippedUnchanged++;
            } else if (decision.reason() == ActionBarDecision.Reason.SKIPPED_THROTTLED) {
                skippedThrottled++;
            }
            return decision;
        }

        Component component = palette(decision.text(), decision.text().equals(key.text()));
        componentAllocations++;
        player.sendActionBar(component);
        actionBarSends++;
        if (decision.reason() == ActionBarDecision.Reason.TTL_REFRESH) {
            ttlResends++;
        } else if (decision.reason() == ActionBarDecision.Reason.ALERT) {
            alerts++;
        }
        return decision;
    }

    // Stack counters can outlive the cooldown. Keep the same spacing until both
    // disappear so the rightmost counter doesn't jump onto the sword guard.
    static Component palette(String text, boolean background) {
        if (text.isEmpty()) return Component.empty();
        boolean compact = background && (text.contains(" | CD ")
                || text.contains(" | RES x") || text.contains(" | GRC x"));
        var result=Component.text();
        int start=0;
        while (start<text.length()) {
            int end=text.indexOf(" | ",start);
            String part=text.substring(start,end<0?text.length():end);
            int color=part.startsWith("HP ")?0xff6861:part.startsWith("MP ")?0x66baff:
                    part.startsWith("STA ")?0xa1e969:part.startsWith("POISE ")?0xde9eff:0xffd77b;
            if (compact && (part.startsWith("HP ") || part.startsWith("MP ")
                    || part.startsWith("STA ") || part.startsWith("POISE "))) {
                int space = part.indexOf(' ');
                part = part.substring(0, space) + part.substring(space + 1);
            }
            if (start>0) result.append(Component.text(compact ? " " : " | ",net.kyori.adventure.text.format.TextColor.color(0xb59062)));
            result.append(Component.text(part,net.kyori.adventure.text.format.TextColor.color(color)));
            if (end<0) break;
            start=end+3;
        }
        return result.build();
    }

    public Telemetry telemetry() {
        return new Telemetry(evaluations, componentAllocations, actionBarSends,
                skippedUnchanged, skippedThrottled, ttlResends, alerts);
    }

    @Override
    public void close() {
        open = false;
        entries.clear();
    }
}

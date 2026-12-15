package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.combat.CombatClock;
import com.ashenrealms.rpg.combat.RemainingTime;
import java.util.*;
import static com.ashenrealms.rpg.skills.SkillPorts.*;
import static com.ashenrealms.rpg.skills.ActiveEffectRegistry.nanos;

/** Sole S2 gateway to S1 deadlines. A distinct blink cycle key permits shortening its visible deadline. */
final class CastCooldowns {
    private final CombatClock clock;
    private final CooldownManager core;
    private final Map<UUID,Windows> windows = new HashMap<>();
    private static final String BLINK = "shadow_step";
    private static final class Windows {
        CombatClock.Deadline gcd, micro, basic, blink;
        long shaved;
        final Map<String,CombatClock.Deadline> penalties = new HashMap<>();
    }
    CastCooldowns(CombatClock clock, SkillCatalog catalog) {
        this.clock = clock;
        core = new CooldownManager(clock, catalog);
    }
    private Windows state(UUID id) { return windows.computeIfAbsent(id, ignored -> new Windows()); }
    private boolean active(CombatClock.Deadline d) { return d != null && d.isActiveAt(clock.monotonicNanos()); }
    boolean available(UUID id, SkillDefinition s) {
        Windows w = state(id);
        if (active(w.penalties.get(s.id()))) return false;
        if (s.slot() == 1) return !active(w.basic);
        if (active(w.micro) || (!s.microGcd() && active(w.gcd))) return false;
        if (s.behavior() == SkillBehaviorId.ELVEN_FOCUS && core.focusReady(id)) return false;
        return s.id().equals(BLINK) ? !active(w.blink) : core.remaining(id, s.id()) == 0;
    }
    boolean commit(Cast cast) {
        UUID id = cast.life().id();
        SkillDefinition s = cast.skill();
        if (!available(id,s)) return false;
        Windows w = state(id);
        if (s.slot() == 1) {
            w.basic = BasicAttackRules.nextAttack(s, cast.actor().stat("AGI"), clock.monotonicNanos());
            return true;
        }
        boolean blink = s.id().equals(BLINK);
        SkillDefinition key = blink ? cycleKey(s,cast.id()) : s;
        if (!core.commit(id,key,true,cast.actor().cdr())) return false;
        if (blink) {
            w.blink = clock.deadlineAfter(core.remaining(id,key.id()));
            w.shaved = 0;
        }
        w.gcd = clock.deadlineAfter(nanos(.5));
        if (s.microGcd()) w.micro = clock.deadlineAfter(nanos(.25));
        return true;
    }
    private SkillDefinition cycleKey(SkillDefinition s, UUID cycle) {
        return new SkillDefinition(BLINK + "/" + cycle,s.ownerType(),s.ownerId(),s.slot(),s.behavior(),s.resource(),
                s.baseCost(),s.cooldownSec(),s.castTimeSec(),s.durationSec(),s.basePower(),s.multiplier(),s.hits(),
                s.scalingStat(),s.element(),s.basePoise(),s.aoeTargets(),s.range(),s.radius(),s.angleDeg(),
                s.ultimate(),s.heal(),s.shield(),s.partyScale(),s.microGcd(),s.phases(),s.parameters());
    }
    void shaveBlink(UUID id) {
        Windows w = state(id);
        if (!active(w.blink)) return;
        long shave = Math.min(nanos(.5), nanos(3) - w.shaved);
        w.shaved += shave;
        w.blink = new CombatClock.Deadline(w.blink.startedAt(), w.blink.durationNanos() - shave);
    }
    long remaining(UUID id, String skill) {
        Windows w = state(id);
        var d = w.penalties.get(skill);
        if (!active(d) && skill.equals(BLINK)) d = w.blink;
        if (active(d)) return d.durationNanos() - (clock.monotonicNanos() - d.startedAt());
        return core.remaining(id,skill);
    }
    void penalty(Cast c,double sec) { state(c.life().id()).penalties.put(c.skill().id(),clock.deadlineAfter(nanos(sec))); }
    boolean proc(UUID id,String key,double seconds) { return core.tryInternal(id,key,nanos(seconds)); }
    void death(UUID id) { core.onDeath(id); windows.remove(id); }
    void prune() {
        core.pruneExpired(clock.monotonicNanos());
        windows.values().removeIf(w -> {
            w.penalties.values().removeIf(d -> !active(d));
            return w.penalties.isEmpty() && !active(w.blink) && !active(w.basic) && !active(w.gcd) && !active(w.micro);
        });
    }

    CooldownManager.Peek peek(UUID id, String skill, int slot, boolean micro, long now) {
        var base = core.peek(id, skill, slot, micro, now);
        Windows w = windows.get(id);
        if (w == null) return base;
        CombatClock.Deadline cycle = slot == 1 ? w.basic : BLINK.equals(skill) ? w.blink : null;
        long remaining = Math.max(base.skillRemainingNanos(), RemainingTime.nanos(cycle, now));
        remaining = Math.max(remaining, RemainingTime.nanos(w.penalties.get(skill), now));
        return new CooldownManager.Peek(remaining, base.gcdRemainingNanos(),
                base.focusReadyRemainingNanos(), base.focusCooldownRemainingNanos());
    }
}

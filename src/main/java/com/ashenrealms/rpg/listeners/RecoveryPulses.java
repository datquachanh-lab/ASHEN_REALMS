package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.resources.CharacterResources;
import com.ashenrealms.rpg.resources.PassiveRecovery;
import com.ashenrealms.rpg.resources.PassiveRecovery.Admission;
import com.ashenrealms.rpg.resources.PassiveRecovery.Event;
import com.ashenrealms.rpg.resources.ResourceManager;
import com.ashenrealms.rpg.resources.ResourceSnapshot;
import com.ashenrealms.rpg.resources.ResourceType;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.combat.CombatClock;
import com.ashenrealms.rpg.combat.CombatLife;
import java.util.UUID;
import java.util.EnumSet;
import java.util.HashMap;
import java.util.Map;
import java.util.function.BooleanSupplier;
import java.util.function.Predicate;

/** Owner-thread adapter. Events begin their delays at the first pulse after acceptance. */
final class RecoveryPulses {
    private static final class Window {
        final Admission owner;
        final CharacterResources entry;
        final PassiveRecovery clock;
        ResourceSnapshot previous;
        boolean previousSeal,previousSafe;
        final EnumSet<Event> events = EnumSet.noneOf(Event.class);
        Window(Admission owner, CharacterResources entry, long now, PassiveRecovery.Delays delays) {
            this.owner = owner;
            this.entry = entry;
            clock = new PassiveRecovery(owner, now, delays);
        }
    }

    private final Map<Life, Window> windows = new HashMap<>();
    private final ResourceManager resources;

    private record Pause(long generation, long epoch, PassiveRecovery.Delays delays, CombatClock.Deadline tag) {
        boolean expired(long now) {
            return delays.expired(now) && (tag == null || !tag.isActiveAt(now));
        }
    }
    private final Map<UUID, Pause> paused = new HashMap<>();
    private final CombatLife combatLife;

    RecoveryPulses(ResourceManager resources) { this(resources, null); }
    RecoveryPulses(ResourceManager resources, CombatLife combatLife) {
        this.resources = resources;
        this.combatLife = combatLife;
    }

    void suspend(Life life, long now) {
        Window w = windows.remove(life);
        if (w == null) return;
        var delays = w.clock.detach(now, w.events);
        if (delays == null) return;
        var pause = new Pause(w.owner.characterGeneration(), life.session().sessionEpoch(),
                delays, combatLife == null ? null : combatLife.combatDeadline(life.session()));
        if (!pause.expired(now)) paused.merge(life.id(), pause, (a,b) -> a.epoch > b.epoch ? a : b);
    }

    void died(Life life) {
        retire(life);
        paused.computeIfPresent(life.id(), (id,p) -> p.epoch <= life.session().sessionEpoch() ? null : p);
    }

    void prune(long now) {
        if (!paused.isEmpty()) paused.values().removeIf(p -> p.expired(now));
    }

    void note(Life life, Event event) {
        Window window = windows.get(life);
        if (window != null) window.events.add(event);
    }

    void retire(Life life) {
        Window old = windows.remove(life);
        if (old != null) old.clock.retire();
    }

    void pulse(Life life, long generation, long now, boolean staggered, boolean tagged,
               BooleanSupplier admitted, Predicate<ResourceType> reserved) {
        pulse(life,generation,now,staggered,tagged,admitted,reserved,false);
    }
    void pulse(Life life, long generation, long now, boolean staggered, boolean tagged,
               BooleanSupplier admitted, Predicate<ResourceType> reserved,boolean seal) {
        pulse(life,generation,now,staggered,tagged,admitted,reserved,seal,false);
    }
    void pulse(Life life, long generation, long now, boolean staggered, boolean tagged,
               BooleanSupplier admitted, Predicate<ResourceType> reserved,boolean seal,boolean safe) {
        var entry = resources.recoveryPools(life.id(), generation, life.session().sessionEpoch()).orElse(null);
        if (generation <= 0 || entry == null || !admitted.getAsBoolean()
                || resources.isCustodyPending(life.id())) {
            retire(life);
            return;
        }
        Window w = windows.get(life);
        if (w == null || w.entry != entry || w.owner.characterGeneration() != generation) {
            retire(life);
            Pause pause = paused.get(life.id());
            if (pause != null && pause.epoch > life.session().sessionEpoch()) return;
            paused.remove(life.id());
            boolean resume = pause != null && pause.generation == generation && !pause.expired(now);
            w = new Window(new Admission(life, generation), entry, now, resume ? pause.delays : null);
            windows.put(life, w);
            if (resume && combatLife != null) combatLife.resumeCombatTag(life.session(), pause.tag);
            if (!resume && tagged) w.events.add(Event.TOOK_HIT);
        }
        var snapshot = entry.snapshot();
        var previous = w.previous;
        boolean fullInterval=seal && w.previousSeal;
        boolean resting=safe && w.previousSafe;
        w.previousSafe=safe;
        w.previousSeal=seal;
        w.previous = snapshot;
        var gains = w.clock.settle(w.owner, now, snapshot, staggered, w.events);
        // A loss observed since the previous pulse must not benefit from time before it.
        boolean combat = tagged || w.events.contains(Event.TOOK_HIT)
                || w.events.contains(Event.DEALT_DAMAGE) || w.events.contains(Event.COMBAT_CAST);
        boolean hit = w.events.contains(Event.TOOK_HIT);
        boolean mana = w.events.contains(Event.SPENT_MP);
        boolean stamina = w.events.contains(Event.SPENT_STA) || w.events.contains(Event.DODGED);
        w.events.clear();
        for (var type : ResourceType.values()) {
            Double gain = gains.get(type);
            // The change instant is unknown. Discard only this pool's crossing interval,
            // while keeping combat and spend deadlines on the original clock.
            if (gain == null || previous == null || previous.getMax(type) != snapshot.getMax(type)
                    || reserved.test(type)) continue;
            if (switch (type) {
                case HP -> combat;
                case POISE -> hit;
                case MP -> mana;
                case STA -> stamina;
            }) continue;
            if (windows.get(life) != w || !admitted.getAsBoolean()) return;
            if(type==ResourceType.HP && (fullInterval || resting))
                gain=Math.min(snapshot.getMax(type)-snapshot.getCurrent(type),
                        gain*(resting?2.0:1.0)*(fullInterval?1.10:1.0));
            if (!resources.restorePassive(entry, generation, snapshot, type, gain)) return;
        }
    }
}

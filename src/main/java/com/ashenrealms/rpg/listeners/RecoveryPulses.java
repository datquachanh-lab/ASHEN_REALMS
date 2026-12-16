package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.resources.CharacterResources;
import com.ashenrealms.rpg.resources.PassiveRecovery;
import com.ashenrealms.rpg.resources.PassiveRecovery.Admission;
import com.ashenrealms.rpg.resources.PassiveRecovery.Event;
import com.ashenrealms.rpg.resources.ResourceManager;
import com.ashenrealms.rpg.resources.ResourceSnapshot;
import com.ashenrealms.rpg.resources.ResourceType;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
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
        final EnumSet<Event> events = EnumSet.noneOf(Event.class);
        Window(Admission owner, CharacterResources entry, long now) {
            this.owner = owner;
            this.entry = entry;
            clock = new PassiveRecovery(owner, now);
        }
    }

    private final Map<Life, Window> windows = new HashMap<>();
    private final ResourceManager resources;

    RecoveryPulses(ResourceManager resources) { this.resources = resources; }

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
        var entry = resources.recoveryPools(life.id(), generation, life.session().sessionEpoch()).orElse(null);
        if (generation <= 0 || entry == null || !admitted.getAsBoolean()
                || resources.isCustodyPending(life.id())) {
            retire(life);
            return;
        }
        Window w = windows.get(life);
        if (w == null || w.entry != entry || w.owner.characterGeneration() != generation) {
            retire(life);
            w = new Window(new Admission(life, generation), entry, now);
            windows.put(life, w);
            if (tagged) w.events.add(Event.TOOK_HIT);
        }
        var snapshot = entry.snapshot();
        var previous = w.previous;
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
            if (!resources.restorePassive(entry, generation, snapshot, type, gain)) return;
        }
    }
}

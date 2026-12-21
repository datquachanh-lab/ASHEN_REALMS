package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.world.valthera.ValtheraLoot.Kill;
import java.util.*;
import java.util.function.BooleanSupplier;

/** Main thread. A death callback is evidence only for the synchronous HP write that caused it. */
final class ValtheraDeaths {
    record Encounter(UUID entity, UUID world, String mob, int level) {}
    record Source(Life life, long generation, int level) {}
    private static final class Window {
        final Source source;
        BooleanSupplier cancelled;
        boolean ambiguous;
        Window(Source source) { this.source = source; }
    }
    private final Map<UUID,Encounter> live = new HashMap<>();
    private final Map<UUID,Window> pending = new HashMap<>();

    void add(Encounter mob) {
        if (live.putIfAbsent(mob.entity,mob)!=null) throw new IllegalArgumentException("Duplicate encounter");
    }
    void retire(UUID id) { live.remove(id); pending.remove(id); }

    boolean begin(UUID id, UUID world, Source source) {
        var mob = live.get(id);
        if (mob==null || !mob.world.equals(world) || source==null || source.generation<=0 || source.level<1
                || !world.equals(source.life.world())) return false;
        return pending.putIfAbsent(id,new Window(source))==null;
    }
    void observe(UUID id, BooleanSupplier cancelled) {
        var window = pending.get(id);
        if (window==null) return;
        if (window.cancelled!=null) window.ambiguous=true;
        window.cancelled=cancelled;
    }
    Optional<Kill> finish(UUID id, UUID world, boolean dead, Source current) {
        var window = pending.remove(id);
        var mob = dead ? live.remove(id) : null;
        if (window==null || mob==null || !mob.world.equals(world) || window.ambiguous
                || window.cancelled==null || window.cancelled.getAsBoolean()
                || !window.source.equals(current)) return Optional.empty();
        return Optional.of(new Kill(id,current.life.id(),current.generation,mob.mob,mob.level,current.level));
    }
}

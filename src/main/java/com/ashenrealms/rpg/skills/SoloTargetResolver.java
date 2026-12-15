package com.ashenrealms.rpg.skills;

import java.util.*;
import static com.ashenrealms.rpg.skills.SkillPorts.*;

public final class SoloTargetResolver {
    private final WorldPort world;
    public SoloTargetResolver(WorldPort world) { this.world = world; }

    public List<Target> allies(Actor actor, double range) {
        if (!world.partyAvailable(actor.life())) return List.of();
        Set<UUID> selected = new HashSet<>();
        return world.partyMembers(actor.life()).stream()
                .filter(t -> !t.id().equals(actor.life().id()) && t.distance() <= range
                        && world.liveTarget(t.id(), actor.life().world()))
                .sorted(Comparator.comparingDouble(Target::hpFraction).thenComparing(Target::id))
                .filter(t -> selected.add(t.id())).toList();
    }
}

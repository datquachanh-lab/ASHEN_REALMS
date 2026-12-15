package com.ashenrealms.rpg.combat;

import java.util.*;
import java.util.function.Predicate;

public record CombatCandidate(CombatTarget target, double distance, boolean npc, boolean safeZone,
        boolean invulnerable, boolean sameTeam, boolean duelAllowed, boolean pvpAllowed, boolean inCombatWorld,
        boolean lineOfSight, boolean collisionClear) {
    public CombatCandidate {
        Objects.requireNonNull(target);
        if (!Double.isFinite(distance) || distance < 0) throw new IllegalArgumentException("Invalid contact distance");
    }
    public boolean eligible(String world) {
        return target.worldId().equals(world) && inCombatWorld && lineOfSight && collisionClear && !npc && !safeZone
                && !invulnerable && (!sameTeam || duelAllowed)
                && (target.kind()!=TargetKind.PLAYER || duelAllowed || pvpAllowed);
    }
    public static List<CombatCandidate> select(List<CombatCandidate> snapshot, String world, int cap,
                                               Predicate<CombatTarget> current) {
        Set<UUID> seen=new HashSet<>();
        return List.copyOf(snapshot).stream().filter(c -> c.eligible(world) && current.test(c.target))
                .sorted(Comparator.comparingDouble(CombatCandidate::distance).thenComparing(c -> c.target.id()))
                .filter(c -> seen.add(c.target.id())).limit(cap).toList();
    }
}

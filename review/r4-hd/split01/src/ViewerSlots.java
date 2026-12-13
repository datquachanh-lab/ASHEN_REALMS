package com.ashenrealms.rpg.appearance;

import java.util.*;

/** One instance per viewer. The viewer is reserved first. Bindings survive changes of look. */
final class ViewerSlots {
    private final UUID self;
    private final Map<UUID, UUID> ids = new LinkedHashMap<>();
    ViewerSlots(UUID self) {
        this.self = self;
        ids.put(self, self);
    }

    UUID add(UUID player) {
        UUID bound = ids.get(player);
        if (bound != null) return bound;
        if (ids.size() >= 18) throw new IllegalStateException("No default skin slot available");
        boolean[] used = new boolean[18];
        for (UUID id : ids.values()) used[R4Roster.slot(id)] = true;
        int natural = R4Roster.slot(player);
        int slot = natural;
        while (used[slot]) {
            slot = (slot + 1) % 18;
            if (slot / 9 != natural / 9) {
                int first = natural / 9 * 9;
                for (int i = first; i < natural; i++) if (!used[i]) { slot = i; break; }
                break;
            }
        }
        if (used[slot]) {
            slot = 0;
            while (used[slot]) slot++;
        }
        UUID displayed = slot == natural ? player : alias(player, slot);
        ids.put(player, displayed);
        return displayed;
    }

    // Offline identities are v3. Use a separate version (8) for ephemeral local render identities.
    private static UUID alias(UUID player, int slot) {
        long hi = (player.getMostSignificantBits() & ~0xf000L) | 0x8000L;
        long lo = player.getLeastSignificantBits();
        int hash = new UUID(hi, lo).hashCode();
        return new UUID(hi, lo ^ Integer.toUnsignedLong(hash ^ slot));
    }

    void remove(UUID player) {
        if (!player.equals(self)) ids.remove(player);
    }
    Map<UUID, UUID> snapshot() { return Map.copyOf(ids); }

    R4Roster roster(Map<UUID, Optional<R4Roster.Look>> online) {
        Map<UUID, Optional<R4Roster.Look>> projected = new HashMap<>();
        online.forEach((id, look) -> projected.put(Objects.requireNonNull(ids.get(id)), look));
        if (online.size() != projected.size()) throw new IllegalStateException("Non-unique display identity");
        return R4Roster.resolve(projected);
    }
}

package com.ashenrealms.rpg.combat;

import java.util.Objects;
import java.util.UUID;

public sealed interface CombatTarget {
    UUID id();
    String worldId();
    TargetKind kind();

    record PlayerTarget(SessionKey session, String worldId) implements CombatTarget {
        public PlayerTarget { Objects.requireNonNull(session); Objects.requireNonNull(worldId); }
        public UUID id() { return session.uuid(); }
        public TargetKind kind() { return TargetKind.PLAYER; }
    }
    record NonPlayerTarget(UUID entityId, String worldId, long generation, TargetKind kind) implements CombatTarget {
        public NonPlayerTarget {
            Objects.requireNonNull(entityId); Objects.requireNonNull(worldId);
            if (generation < 0 || (kind != TargetKind.MOB && kind != TargetKind.BOSS))
                throw new IllegalArgumentException("Invalid non-player identity");
        }
        public UUID id() { return entityId; }
    }
}

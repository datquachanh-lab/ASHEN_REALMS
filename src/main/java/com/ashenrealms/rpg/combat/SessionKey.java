package com.ashenrealms.rpg.combat;

import java.util.Objects;
import java.util.UUID;

public record SessionKey(UUID uuid, long sessionEpoch) {
    public SessionKey {
        Objects.requireNonNull(uuid, "uuid");
        if (sessionEpoch < 0) throw new IllegalArgumentException("Negative session epoch");
    }
}

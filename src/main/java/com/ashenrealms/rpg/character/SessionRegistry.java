package com.ashenrealms.rpg.character;

import com.ashenrealms.rpg.combat.SessionKey;

import java.util.HashMap;
import java.util.Map;
import java.util.Objects;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicLong;

/** The registry monitor also serializes character publication with admission and retirement. */
public final class SessionRegistry {
    private static final AtomicLong sequence = new AtomicLong();
    private final Map<UUID, Long> active = new HashMap<>();

    public synchronized SessionKey beginSession(UUID uuid) {
        Objects.requireNonNull(uuid);
        long epoch = sequence.updateAndGet(Math::incrementExact);
        active.put(uuid, epoch);
        return new SessionKey(uuid, epoch);
    }

    /** Returns zero for an offline UUID. Issued epochs start at one. */
    public synchronized long currentEpoch(UUID uuid) {
        return active.getOrDefault(uuid, 0L);
    }

    public synchronized boolean isCurrent(UUID uuid, long epoch) {
        return epoch > 0 && currentEpoch(uuid) == epoch;
    }

    public synchronized boolean endSession(UUID uuid, long epoch) {
        return active.remove(uuid, epoch);
    }

    synchronized void clear() {
        active.clear();
    }
}

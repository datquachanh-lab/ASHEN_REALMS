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
    // Only outstanding management previews retain stamps. A single login invalidates them, even after quit.
    static final class OfflineStamp { private OfflineStamp() {} }
    private final Map<OfflineStamp,UUID> offline=new java.util.WeakHashMap<>();
    synchronized OfflineStamp watchOffline(UUID id){
        if(active.containsKey(id)||resetting.contains(id))return null;
        var stamp=new OfflineStamp();
        offline.put(stamp,id);
        return stamp;
    }
    synchronized boolean stillOffline(UUID id,OfflineStamp stamp){
        return !active.containsKey(id)&&!resetting.contains(id)&&id.equals(offline.get(stamp));
    }

    private final java.util.Set<UUID> resetting = new java.util.HashSet<>();

    synchronized boolean reserveReset(UUID id) {
        return !active.containsKey(id) && resetting.add(id);
    }

    synchronized void releaseReset(UUID id) { resetting.remove(id); }

    public synchronized SessionKey beginSession(UUID uuid) {
        if (resetting.contains(uuid)) throw new IllegalStateException("Character reset in progress");
        Objects.requireNonNull(uuid);
        long epoch = sequence.updateAndGet(Math::incrementExact);
        offline.values().removeIf(uuid::equals);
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
        offline.clear();
    }
}

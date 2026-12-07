package com.ashenrealms.r5harness;

import java.util.*;

/**
 * R5.4.3 Strict Owned Resource Registry (R543-AUDIT-03).
 * Tracks ONLY explicitly owned sandbox NPCs/entities by tag & UUID.
 * Never sweeps global EntityTrackerRegistry.registries().
 */
public final class OwnedResourceRegistry {

    public static final class OwnedEntityRecord {
        private final String tag;
        private final UUID uuid;
        private final String modelName;
        private final long createdAtNano;

        public OwnedEntityRecord(String tag, UUID uuid, String modelName, long createdAtNano) {
            this.tag = tag;
            this.uuid = uuid;
            this.modelName = modelName;
            this.createdAtNano = createdAtNano;
        }

        public String tag() { return tag; }
        public UUID uuid() { return uuid; }
        public String modelName() { return modelName; }
        public long createdAtNano() { return createdAtNano; }
    }

    @FunctionalInterface
    public interface CleanupSink {
        void destroyOwnedEntity(OwnedEntityRecord record);
    }

    private final Map<String, OwnedEntityRecord> ownedNpcsByTag = new LinkedHashMap<>();
    private final Map<UUID, String> ownedTagByUuid = new HashMap<>();

    public synchronized OwnedEntityRecord registerNpc(String rawTag, UUID uuid, String modelName, long nowNano) {
        String tag = rawTag.toLowerCase(Locale.ROOT);
        OwnedEntityRecord rec = new OwnedEntityRecord(tag, uuid, modelName, nowNano);
        ownedNpcsByTag.put(tag, rec);
        ownedTagByUuid.put(uuid, tag);
        return rec;
    }

    public synchronized OwnedEntityRecord unregisterNpc(String rawTag) {
        if (rawTag == null) return null;
        String tag = rawTag.toLowerCase(Locale.ROOT);
        OwnedEntityRecord rec = ownedNpcsByTag.remove(tag);
        if (rec != null) {
            ownedTagByUuid.remove(rec.uuid());
        }
        return rec;
    }

    public synchronized boolean isOwned(UUID uuid) {
        return uuid != null && ownedTagByUuid.containsKey(uuid);
    }

    public synchronized UUID getNpcUuid(String rawTag) {
        if (rawTag == null) return null;
        OwnedEntityRecord rec = ownedNpcsByTag.get(rawTag.toLowerCase(Locale.ROOT));
        return rec != null ? rec.uuid() : null;
    }

    public synchronized Map<String, UUID> snapshotTags() {
        Map<String, UUID> snap = new LinkedHashMap<>();
        for (Map.Entry<String, OwnedEntityRecord> e : ownedNpcsByTag.entrySet()) {
            snap.put(e.getKey(), e.getValue().uuid());
        }
        return Collections.unmodifiableMap(snap);
    }

    public synchronized int ownedCount() {
        return ownedNpcsByTag.size();
    }

    public synchronized int clearOwnedOnly(CleanupSink sink) {
        List<OwnedEntityRecord> snapshot = new ArrayList<>(ownedNpcsByTag.values());
        ownedNpcsByTag.clear();
        ownedTagByUuid.clear();
        int removed = 0;
        for (OwnedEntityRecord rec : snapshot) {
            sink.destroyOwnedEntity(rec);
            removed++;
        }
        return removed;
    }
}

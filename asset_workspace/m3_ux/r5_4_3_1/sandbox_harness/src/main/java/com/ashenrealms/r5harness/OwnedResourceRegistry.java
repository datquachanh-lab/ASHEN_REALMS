package com.ashenrealms.r5harness;

import java.util.*;
import java.util.regex.Pattern;

/** Main-thread entity ownership. Failed disposals keep both indexes for retry. */
public final class OwnedResourceRegistry {
    public record OwnedEntityRecord(String tag, UUID uuid, String modelName, long createdAtNano) {}
    @FunctionalInterface public interface CleanupSink { void destroyOwnedEntity(OwnedEntityRecord record); }

    private static final Pattern TAG = Pattern.compile("[a-z0-9_-]{1,64}");
    private final Map<String, OwnedEntityRecord> byTag = new LinkedHashMap<>();
    private final Map<UUID, String> byUuid = new HashMap<>();

    public static String normalizedTag(String value) {
        if (value == null) return null;
        String tag = value.toLowerCase(Locale.ROOT);
        return TAG.matcher(tag).matches() ? tag : null;
    }

    public boolean canRegister(String tag) {
        String key = normalizedTag(tag);
        return key != null && !byTag.containsKey(key);
    }

    public OwnedEntityRecord registerNpc(String rawTag, UUID uuid, String model, long now) {
        String tag = normalizedTag(rawTag);
        if (!canRegister(rawTag) || uuid == null || byUuid.containsKey(uuid))
            throw new IllegalArgumentException("Invalid or duplicate NPC identity");
        OwnedEntityRecord record = new OwnedEntityRecord(tag, uuid, model, now);
        byTag.put(tag, record);
        byUuid.put(uuid, tag);
        return record;
    }

    /** The spawned entity is registered before its tracker can fail. Cleanup failure is retryable. */
    public void initializeNpc(String tag, UUID uuid, String model, long now, Runnable initialize, CleanupSink dispose,
                              Runnable rollbackNewEntity) {
        try { registerNpc(tag, uuid, model, now); }
        catch (IllegalArgumentException rejected) {
            // The same UUID cannot denote two live Bukkit entities. Never remove a pre-existing UUID.
            if (uuid != null && !isOwned(uuid)) {
                try { rollbackNewEntity.run(); }
                catch (RuntimeException cleanup) {
                    rejected.addSuppressed(cleanup);
                    String recovery;
                    int suffix = 0;
                    do { recovery = "rollback_" + uuid + "_" + suffix++; }
                    while (!canRegister(recovery));
                    registerNpc(recovery,uuid,model,now);
                }
            }
            throw rejected;
        }
        try {
            initialize.run();
        } catch (RuntimeException failure) {
            try { removeNpc(tag, dispose); }
            catch (RuntimeException cleanupFailure) { failure.addSuppressed(cleanupFailure); }
            throw failure;
        }
    }

    public boolean removeNpc(String tag, CleanupSink sink) {
        OwnedEntityRecord record = byTag.get(normalizedTag(tag));
        if (record == null) return false;
        sink.destroyOwnedEntity(record);
        byTag.remove(record.tag());
        byUuid.remove(record.uuid());
        return true;
    }

    public boolean isOwned(UUID id) { return byUuid.containsKey(id); }
    public UUID getNpcUuid(String tag) {
        OwnedEntityRecord record = byTag.get(normalizedTag(tag));
        return record == null ? null : record.uuid();
    }

    public Map<String, UUID> snapshotTags() {
        Map<String, UUID> snapshot = new LinkedHashMap<>();
        byTag.forEach((tag, record) -> snapshot.put(tag, record.uuid()));
        return Collections.unmodifiableMap(snapshot);
    }

    public int ownedCount() { return byTag.size(); }
    public int clearOwnedOnly(CleanupSink sink) {
        int count = 0;
        RuntimeException failure = null;
        for (String tag : List.copyOf(byTag.keySet())) {
            try { if (removeNpc(tag, sink)) count++; }
            catch (RuntimeException error) {
                if (failure == null) failure = new IllegalStateException("Incomplete owned cleanup");
                failure.addSuppressed(error);
            }
        }
        if (failure != null) throw failure;
        return count;
    }
}

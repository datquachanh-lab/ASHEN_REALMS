package com.ashenrealms.rpg.resources;

import java.util.Objects;
import java.util.UUID;

/**
 * Immutable persisted row representing a character's 4 current resources stored in SQLite.
 *
 * <p>Allows raw numeric or {@code NaN} values when constructed from storage so downstream
 * restoration logic can safely sanitize and repair corrupted database rows.
 */
public record StoredResources(
        UUID uuid,
        double currentHp,
        double currentMp,
        double currentSta,
        double currentPoise,
        long updatedAt,
        long generation
) {
    public StoredResources(UUID id,double hp,double mp,double sta,double poise,long time) {
        this(id,hp,mp,sta,poise,time,0);
    }

    public StoredResources forGeneration(long n) {
        if (n<0 || (generation!=0 && n!=generation)) throw new IllegalArgumentException("Resource generation mismatch");
        return new StoredResources(uuid,currentHp,currentMp,currentSta,currentPoise,updatedAt,n);
    }

    public StoredResources {
        Objects.requireNonNull(uuid, "uuid must not be null");
    }

    public double get(ResourceType type) {
        Objects.requireNonNull(type, "type must not be null");
        return switch (type) {
            case HP -> currentHp;
            case MP -> currentMp;
            case STA -> currentSta;
            case POISE -> currentPoise;
        };
    }

    public static StoredResources fromSnapshot(ResourceSnapshot snapshot, long updatedAt) {
        Objects.requireNonNull(snapshot, "snapshot must not be null");
        return new StoredResources(
                snapshot.getOwnerUuid(),
                snapshot.getCurrent(ResourceType.HP),
                snapshot.getCurrent(ResourceType.MP),
                snapshot.getCurrent(ResourceType.STA),
                snapshot.getCurrent(ResourceType.POISE),
                updatedAt
        );
    }
}

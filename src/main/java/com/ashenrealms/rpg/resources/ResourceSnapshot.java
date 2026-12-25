package com.ashenrealms.rpg.resources;

import java.util.Collections;
import java.util.EnumMap;
import java.util.Map;
import java.util.Objects;
import java.util.UUID;

/**
 * Immutable read-only snapshot of a character's 4 resources (current and maximum values).
 */
public final class ResourceSnapshot {

    private final UUID ownerUuid;
    private final Map<ResourceType, Double> currentValues;
    private final Map<ResourceType, Double> maxValues;

    public ResourceSnapshot(
            UUID ownerUuid,
            Map<ResourceType, Double> currentValues,
            Map<ResourceType, Double> maxValues
    ) {
        this.ownerUuid = Objects.requireNonNull(ownerUuid, "ownerUuid must not be null");
        this.currentValues = Collections.unmodifiableMap(new EnumMap<>(currentValues));
        this.maxValues = Collections.unmodifiableMap(new EnumMap<>(maxValues));
    }

    boolean isComplete() {
        for (ResourceType type : ResourceType.values()) {
            if (currentValues.get(type) == null || maxValues.get(type) == null) return false;
        }
        return true;
    }

    public UUID getOwnerUuid() {
        return ownerUuid;
    }

    public double getCurrent(ResourceType type) {
        Objects.requireNonNull(type, "type must not be null");
        return currentValues.getOrDefault(type, 0.0);
    }

    public double getMax(ResourceType type) {
        Objects.requireNonNull(type, "type must not be null");
        return maxValues.getOrDefault(type, type.getMinMaximum());
    }

    public int getCurrentRounded(ResourceType type) {
        return (int) Math.round(getCurrent(type));
    }

    public int getMaxRounded(ResourceType type) {
        return (int) Math.round(getMax(type));
    }
}

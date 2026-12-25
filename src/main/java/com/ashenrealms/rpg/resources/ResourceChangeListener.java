package com.ashenrealms.rpg.resources;

import java.util.UUID;

/**
 * Read-only observer for resource consumption, restoration, and max-limit updates.
 * Designed for future HUD updates and ASHEN GUARD signal collection without overhead.
 */
public interface ResourceChangeListener {

    default void onResourceConsumed(UUID ownerUuid, ResourceType type, double amount, double newCurrent) {
    }

    default void onResourceRestored(UUID ownerUuid, ResourceType type, double amount, double newCurrent) {
    }

    default void onResourceMaxUpdated(UUID ownerUuid, ResourceType type, double newMax, double newCurrent) {
    }
}

package com.ashenrealms.rpg.resources;

import java.util.Objects;
import java.util.UUID;

/**
 * Immutable retry metadata tracking failed SQLite persistence attempts for a character snapshot (FIX C1).
 */
public record PendingRetryRecord(
        UUID uuid,
        long version,
        StoredResources stored,
        int attemptCount,
        long firstFailedAt,
        long nextRetryAt,
        String lastFailureReason
) {

    public PendingRetryRecord {
        Objects.requireNonNull(uuid, "uuid must not be null");
        Objects.requireNonNull(stored, "stored must not be null");
        if (attemptCount < 1) {
            throw new IllegalArgumentException("attemptCount must be >= 1");
        }
    }
}

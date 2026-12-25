package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.character.CharacterData;

import java.util.List;
import java.util.Objects;

/**
 * Immutable outcome of {@link CharacterRepository#updateBatch}.
 */
public record BatchUpdateResult(
        int committedCount,
        List<CharacterData> committedSnapshots,
        List<BatchFailure> failures
) {
    public BatchUpdateResult {
        if (committedCount < 0) {
            throw new IllegalArgumentException("committedCount must be >= 0");
        }
        committedSnapshots = List.copyOf(
                Objects.requireNonNull(committedSnapshots, "committedSnapshots must not be null")
        );
        failures = List.copyOf(
                Objects.requireNonNull(failures, "failures must not be null")
        );
    }
}

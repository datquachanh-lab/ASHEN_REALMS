package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.character.CharacterData;

import java.sql.SQLException;
import java.util.Objects;

/**
 * Immutable failure entry for a single {@link CharacterData} row during {@link CharacterRepository#updateBatch}.
 */
public record BatchFailure(
        CharacterData snapshot,
        Reason reason,
        SQLException error
) {
    public BatchFailure {
        Objects.requireNonNull(snapshot, "snapshot must not be null");
        Objects.requireNonNull(reason, "reason must not be null");
    }

    /**
     * Classification of a row-level batch persistence failure.
     */
    public enum Reason {
        MISSING_ROW,
        SQL_ERROR
    }
}

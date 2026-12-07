package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.items.Tier;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.time.Clock;
import java.util.Objects;
import java.util.UUID;

/**
 * JDBC repository for {@code pity_state}, tracking upgrade failure counts for target tiers T2..T7.
 */
public final class PityRepository {

    private static final String SELECT_FAIL_COUNT_SQL =
            "SELECT fail_count FROM pity_state WHERE owner_uuid = ? AND target_tier = ?";

    private static final String INCREMENT_SQL = """
            INSERT INTO pity_state (owner_uuid, target_tier, fail_count, updated_at)
            VALUES (?, ?, 1, ?)
            ON CONFLICT(owner_uuid, target_tier) DO UPDATE SET
                fail_count = fail_count + 1,
                updated_at = excluded.updated_at
            """;

    private static final String RESET_SQL = """
            INSERT INTO pity_state (owner_uuid, target_tier, fail_count, updated_at)
            VALUES (?, ?, 0, ?)
            ON CONFLICT(owner_uuid, target_tier) DO UPDATE SET
                fail_count = 0,
                updated_at = excluded.updated_at
            """;

    private final Clock clock;

    public PityRepository() {
        this(Clock.systemUTC());
    }

    public PityRepository(Clock clock) {
        this.clock = Objects.requireNonNull(clock, "clock must not be null");
    }

    public int getFailCount(Connection connection, UUID ownerUuid, Tier targetTier) throws SQLException {
        Objects.requireNonNull(connection, "connection must not be null");
        Objects.requireNonNull(ownerUuid, "ownerUuid must not be null");
        validateTargetTier(targetTier);

        try (PreparedStatement stmt = connection.prepareStatement(SELECT_FAIL_COUNT_SQL)) {
            stmt.setString(1, ownerUuid.toString());
            stmt.setInt(2, targetTier.getValue());
            try (ResultSet rs = stmt.executeQuery()) {
                return rs.next() ? rs.getInt("fail_count") : 0;
            }
        }
    }

    public int incrementFailCount(Connection connection, UUID ownerUuid, Tier targetTier) throws SQLException {
        Objects.requireNonNull(connection, "connection must not be null");
        Objects.requireNonNull(ownerUuid, "ownerUuid must not be null");
        validateTargetTier(targetTier);

        try (PreparedStatement stmt = connection.prepareStatement(INCREMENT_SQL)) {
            stmt.setString(1, ownerUuid.toString());
            stmt.setInt(2, targetTier.getValue());
            stmt.setLong(3, clock.millis());
            stmt.executeUpdate();
        }
        return getFailCount(connection, ownerUuid, targetTier);
    }

    public void resetFailCount(Connection connection, UUID ownerUuid, Tier targetTier) throws SQLException {
        Objects.requireNonNull(connection, "connection must not be null");
        Objects.requireNonNull(ownerUuid, "ownerUuid must not be null");
        validateTargetTier(targetTier);

        try (PreparedStatement stmt = connection.prepareStatement(RESET_SQL)) {
            stmt.setString(1, ownerUuid.toString());
            stmt.setInt(2, targetTier.getValue());
            stmt.setLong(3, clock.millis());
            stmt.executeUpdate();
        }
    }

    private static void validateTargetTier(Tier targetTier) {
        Objects.requireNonNull(targetTier, "targetTier must not be null");
        if (targetTier == Tier.T1) {
            throw new IllegalArgumentException("targetTier for pity must be T2..T7, got T1");
        }
    }
}

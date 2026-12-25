package com.ashenrealms.rpg.database;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.time.Clock;
import java.util.Objects;
import java.util.UUID;

/**
 * JDBC repository for {@code durability_death_ledger}, providing durable death-penalty idempotency.
 */
public final class DurabilityDeathLedger {

    private static final String SELECT_LAST_DEATH_SQL =
            "SELECT last_death_id FROM durability_death_ledger WHERE owner_uuid = ?";
    private static final String V4_SELECT_LAST_DEATH_SQL = "SELECT last_death_id FROM durability_death_ledger WHERE owner_generation_id=ashen_expected(owner_uuid) AND owner_uuid = ?";

    private static final String SELECT_MAX_DEATH_SQL =
            "SELECT COALESCE(MAX(last_death_id), 0) AS max_death_id FROM durability_death_ledger";
    private static final String V4_SELECT_MAX_DEATH_SQL = "SELECT MAX(max_death_id) AS max_death_id FROM (SELECT COALESCE(MAX(last_death_id),0) AS max_death_id FROM durability_death_ledger UNION ALL SELECT COALESCE(MAX(last_death_id),0) FROM legacy_durability_death_ledger)";

    private static final String UPSERT_CLAIM_SQL = """
            INSERT INTO durability_death_ledger (owner_uuid, last_death_id, updated_at)
            VALUES (?, ?, ?)
            ON CONFLICT(owner_uuid) DO UPDATE SET
                last_death_id = excluded.last_death_id,
                updated_at = excluded.updated_at
            WHERE excluded.last_death_id > durability_death_ledger.last_death_id
            """;
    private static final String V4_UPSERT_CLAIM_SQL = """
            INSERT INTO durability_death_ledger (owner_generation_id, owner_uuid, last_death_id, updated_at)
            VALUES (ashen_generation(), ?, ?, ?)
            ON CONFLICT(owner_uuid, owner_generation_id) DO UPDATE SET
                last_death_id = excluded.last_death_id,
                updated_at = excluded.updated_at
            WHERE excluded.last_death_id > durability_death_ledger.last_death_id
            """;

    private final Clock clock;

    public DurabilityDeathLedger() {
        this(Clock.systemUTC());
    }

    public DurabilityDeathLedger(Clock clock) {
        this.clock = Objects.requireNonNull(clock, "clock must not be null");
    }

    public long getLastDeathId(Connection connection, UUID ownerUuid) throws SQLException {
        Objects.requireNonNull(connection, "connection must not be null");
        Objects.requireNonNull(ownerUuid, "ownerUuid must not be null");

        try (PreparedStatement stmt = connection.prepareStatement(GenerationFence.enabled(connection) ? V4_SELECT_LAST_DEATH_SQL : SELECT_LAST_DEATH_SQL)) {
            stmt.setString(1, ownerUuid.toString());
            try (ResultSet rs = stmt.executeQuery()) {
                return rs.next() ? rs.getLong("last_death_id") : 0L;
            }
        }
    }

    public long maxLastDeathId(Connection connection) throws SQLException {
        Objects.requireNonNull(connection, "connection must not be null");
        try (PreparedStatement stmt = connection.prepareStatement(GenerationFence.enabled(connection) ? V4_SELECT_MAX_DEATH_SQL : SELECT_MAX_DEATH_SQL);
             ResultSet rs = stmt.executeQuery()) {
            return rs.next() ? rs.getLong("max_death_id") : 0L;
        }
    }

    /**
     * Atomically claims {@code deathId} if it is strictly greater than the last persisted death id.
     *
     * @return {@code true} if claimed (penalty should apply), {@code false} if already processed
     */
    public boolean tryClaimDeathId(Connection connection, UUID ownerUuid, long deathId) throws SQLException {
        Objects.requireNonNull(connection, "connection must not be null");
        Objects.requireNonNull(ownerUuid, "ownerUuid must not be null");
        if (deathId <= 0) {
            throw new IllegalArgumentException("deathId must be > 0, got: " + deathId);
        }

        try (PreparedStatement stmt = connection.prepareStatement(GenerationFence.enabled(connection) ? V4_UPSERT_CLAIM_SQL : UPSERT_CLAIM_SQL)) {
            stmt.setString(1, ownerUuid.toString());
            stmt.setLong(2, deathId);
            stmt.setLong(3, clock.millis());
            return stmt.executeUpdate() == 1;
        }
    }
}

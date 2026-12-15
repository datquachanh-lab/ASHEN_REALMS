package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.resources.ResourceType;
import com.ashenrealms.rpg.resources.StoredResources;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.List;
import java.util.Objects;
import java.util.Optional;
import java.util.UUID;

/**
 * JDBC repository for {@code character_resources} using {@link PreparedStatement} and explicit SQLite transactions.
 */
public final class ResourceRepository {

    private static final String SELECT_BY_UUID = """
            SELECT uuid, current_hp, current_mp, current_sta, current_poise, updated_at
            FROM character_resources
            WHERE uuid = ?
            """;

    private static final String UPSERT_SQL = """
            INSERT INTO character_resources (
                uuid, current_hp, current_mp, current_sta, current_poise, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(uuid) DO UPDATE SET
                current_hp = excluded.current_hp,
                current_mp = excluded.current_mp,
                current_sta = excluded.current_sta,
                current_poise = excluded.current_poise,
                updated_at = excluded.updated_at
            """;

    public Optional<StoredResources> findByUuid(Connection connection, UUID uuid) throws SQLException {
        Objects.requireNonNull(connection, "connection must not be null");
        Objects.requireNonNull(uuid, "uuid must not be null");

        try (PreparedStatement stmt = connection.prepareStatement(SELECT_BY_UUID)) {
            stmt.setString(1, uuid.toString());
            try (ResultSet rs = stmt.executeQuery()) {
                if (!rs.next()) {
                    return Optional.empty();
                }
                double hp = readSafeDouble(rs, "current_hp");
                double mp = readSafeDouble(rs, "current_mp");
                double sta = readSafeDouble(rs, "current_sta");
                double poise = readSafeDouble(rs, "current_poise");
                long updatedAt = rs.getLong("updated_at");
                return Optional.of(new StoredResources(uuid, hp, mp, sta, poise, updatedAt,Math.max(0,GenerationFence.state(connection,uuid))));
            }
        }
    }

    public boolean characterExists(Connection connection, UUID uuid) throws SQLException {
        Objects.requireNonNull(connection, "connection must not be null");
        Objects.requireNonNull(uuid, "uuid must not be null");

        try (PreparedStatement stmt = connection.prepareStatement("SELECT 1 FROM players WHERE uuid = ?")) {
            stmt.setString(1, uuid.toString());
            try (ResultSet rs = stmt.executeQuery()) {
                return rs.next();
            }
        }
    }

    public void upsert(Connection connection, StoredResources record) throws SQLException {
        Objects.requireNonNull(connection, "connection must not be null");
        Objects.requireNonNull(record, "record must not be null");
        validateWritable(record);

        boolean previousAutoCommit = connection.getAutoCommit();
        connection.setAutoCommit(false);
        try (var scope=GenerationFence.bind(connection,record.uuid(),record.generation());
             PreparedStatement stmt = connection.prepareStatement(UPSERT_SQL)) {
            bindUpsertParameters(stmt, record);
            stmt.executeUpdate();
            connection.commit();
        } catch (SQLException ex) {
            try {
                connection.rollback();
            } catch (SQLException rollbackEx) {
                ex.addSuppressed(rollbackEx);
            }
            throw ex;
        } finally {
            connection.setAutoCommit(previousAutoCommit);
        }
    }

    /**
     * Persists a batch of resource snapshots inside a single SQLite transaction.
     *
     * @param requireExistingPlayer if {@code true}, skips records whose {@code uuid} is missing from {@code players}
     *                              so pre-race or reset players never cause a foreign-key abort
     * @return number of records written in the batch
     */
    public int upsertBatch(
            Connection connection,
            List<StoredResources> records,
            boolean requireExistingPlayer
    ) throws SQLException {
        Objects.requireNonNull(connection, "connection must not be null");
        if (records == null || records.isEmpty()) {
            return 0;
        }

        for (StoredResources record : records) {
            validateWritable(record);
        }

        boolean previousAutoCommit = connection.getAutoCommit();
        connection.setAutoCommit(false);
        int queued = 0;
        var owners = new java.util.HashMap<UUID,Long>();
        for (var r:records) {
            var old = owners.put(r.uuid(),r.generation());
            if (old!=null && old!=r.generation()) {
                connection.setAutoCommit(previousAutoCommit);
                throw new SQLException("Mixed resource generations");
            }
        }
        try (var scope = GenerationFence.batch(connection,owners);
             PreparedStatement stmt = connection.prepareStatement(UPSERT_SQL)) {
            for (StoredResources record : records) {
                if (requireExistingPlayer && !characterExists(connection, record.uuid())) {
                    continue;
                }
                bindUpsertParameters(stmt, record);
                stmt.addBatch();
                queued++;
            }
            if (queued > 0) {
                stmt.executeBatch();
            }
            connection.commit();
            return queued;
        } catch (SQLException ex) {
            try {
                connection.rollback();
            } catch (SQLException rollbackEx) {
                ex.addSuppressed(rollbackEx);
            }
            throw ex;
        } finally {
            connection.setAutoCommit(previousAutoCommit);
        }
    }

    /** Atomic freshness check also excludes snapshots from a deleted character's previous lifetime. */
    public void restoreIfNewer(Connection connection, StoredResources snapshot) throws SQLException {
        validateWritable(snapshot);
        if (GenerationFence.enabled(connection) && (snapshot.generation()<=0 ||
                GenerationFence.state(connection,snapshot.uuid())!=snapshot.generation())) return;
        try (var scope=GenerationFence.bind(connection,snapshot.uuid(),snapshot.generation());
             PreparedStatement stmt = connection.prepareStatement("""
                INSERT INTO character_resources(uuid, current_hp, current_mp, current_sta, current_poise, updated_at)
                SELECT ?, ?, ?, ?, ?, ? WHERE EXISTS (SELECT 1 FROM players WHERE uuid = ? AND created_at <= ?)
                ON CONFLICT(uuid) DO UPDATE SET current_hp=excluded.current_hp, current_mp=excluded.current_mp,
                    current_sta=excluded.current_sta, current_poise=excluded.current_poise, updated_at=excluded.updated_at
                WHERE excluded.updated_at > character_resources.updated_at
                """)) {
            bindUpsertParameters(stmt, snapshot);
            stmt.setString(7, snapshot.uuid().toString());
            stmt.setLong(8, snapshot.updatedAt());
            stmt.executeUpdate();
        }
    }

    public boolean deleteByUuid(Connection connection, UUID uuid) throws SQLException {
        Objects.requireNonNull(connection, "connection must not be null");
        Objects.requireNonNull(uuid, "uuid must not be null");

        try (PreparedStatement stmt = connection.prepareStatement("DELETE FROM character_resources WHERE uuid = ?")) {
            stmt.setString(1, uuid.toString());
            return stmt.executeUpdate() > 0;
        }
    }

    private static void bindUpsertParameters(PreparedStatement stmt, StoredResources record) throws SQLException {
        stmt.setString(1, record.uuid().toString());
        stmt.setDouble(2, record.currentHp());
        stmt.setDouble(3, record.currentMp());
        stmt.setDouble(4, record.currentSta());
        stmt.setDouble(5, record.currentPoise());
        stmt.setLong(6, record.updatedAt());
    }

    private static void validateWritable(StoredResources record) {
        if (record == null) {
            throw new IllegalArgumentException("StoredResources record must not be null");
        }
        for (ResourceType type : ResourceType.values()) {
            double val = record.get(type);
            if (!Double.isFinite(val) || val < 0.0) {
                throw new IllegalArgumentException(
                        "Cannot persist invalid current value for " + type.name() + ": " + val);
            }
        }
    }

    private static double readSafeDouble(ResultSet rs, String column) throws SQLException {
        Object raw = rs.getObject(column);
        if (raw == null) {
            return Double.NaN;
        }
        if (raw instanceof Number number) {
            return number.doubleValue();
        }
        if (raw instanceof String text) {
            try {
                return Double.parseDouble(text.trim());
            } catch (NumberFormatException ignored) {
                return Double.NaN;
            }
        }
        return Double.NaN;
    }
}

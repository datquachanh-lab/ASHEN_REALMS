package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.race.Race;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import java.sql.Types;
import java.time.Clock;
import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.Objects;
import java.util.Optional;
import java.util.UUID;
import java.util.function.BooleanSupplier;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * JDBC repository for {@link CharacterData} using {@link PreparedStatement} and UUID primary keys.
 */
public final class CharacterRepository {

    public static final int DEFAULT_BATCH_CHUNK_SIZE = 50;

    private final Clock clock;

    public CharacterRepository() {
        this(Clock.systemUTC());
    }

    public CharacterRepository(Clock clock) {
        this.clock = Objects.requireNonNull(clock, "clock must not be null");
    }

    public Clock clock() {
        return clock;
    }

    private static final String SELECT_BY_UUID = """
            SELECT uuid, username, race, player_class, level, xp, current_floor,
                   gold, guild_id, tutorial_completed, created_at, updated_at
            FROM players
            WHERE uuid = ?
            """;

    private static final String INSERT_PLAYER = """
            INSERT INTO players (
                uuid, username, race, player_class, level, xp, current_floor,
                gold, guild_id, tutorial_completed, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """;

    private static final String INSERT_PLAYER_FLOORS = """
            INSERT INTO player_floors (
                uuid, unlocked_floors, obtained_seals, completed_quests, faction_rep
            ) VALUES (?, ?, '[]', '[]', '{}')
            """;

    private static final String UPDATE_PLAYER = """
            UPDATE players
            SET username = ?, race = ?, player_class = ?, level = ?, xp = ?,
                current_floor = ?, gold = ?, guild_id = ?, tutorial_completed = ?, updated_at = ?
            WHERE uuid = ?
            """;

    public Optional<CharacterData> findByUuid(Connection connection, UUID uuid) throws SQLException {
        try (PreparedStatement stmt = connection.prepareStatement(SELECT_BY_UUID)) {
            stmt.setString(1, uuid.toString());
            try (ResultSet rs = stmt.executeQuery()) {
                if (!rs.next()) {
                    return Optional.empty();
                }
                return Optional.of(mapRow(rs));
            }
        }
    }

    public boolean exists(Connection connection, UUID uuid) throws SQLException {
        try (PreparedStatement stmt = connection.prepareStatement("SELECT 1 FROM players WHERE uuid = ?")) {
            stmt.setString(1, uuid.toString());
            try (ResultSet rs = stmt.executeQuery()) {
                return rs.next();
            }
        }
    }

    /**
     * Inserts a new character row and its {@code player_floors} entry atomically.
     *
     * @return {@code false} if a record with the same UUID already exists
     */
    public boolean insert(Connection connection, CharacterData data) throws SQLException {
        if (exists(connection, data.getUuid())) {
            return false;
        }

        boolean previousAutoCommit = connection.getAutoCommit();
        connection.setAutoCommit(false);
        try {
            try (PreparedStatement stmt = connection.prepareStatement(INSERT_PLAYER)) {
                stmt.setString(1, data.getUuid().toString());
                stmt.setString(2, data.getUsername());
                setNullableString(stmt, 3, data.getRace() != null ? data.getRace().getId() : null);
                setNullableString(stmt, 4, data.getPlayerClass() != null ? data.getPlayerClass().getId() : null);
                stmt.setInt(5, data.getLevel());
                stmt.setLong(6, data.getXp());
                stmt.setInt(7, data.getCurrentFloor());
                stmt.setLong(8, data.getGold());
                setNullableString(stmt, 9, data.getGuildId());
                stmt.setInt(10, data.isTutorialCompleted() ? 1 : 0);
                stmt.setLong(11, data.getCreatedAt());
                stmt.setLong(12, data.getUpdatedAt());
                stmt.executeUpdate();
            }

            try (PreparedStatement floorStmt = connection.prepareStatement(INSERT_PLAYER_FLOORS)) {
                floorStmt.setString(1, data.getUuid().toString());
                floorStmt.setString(2, "[" + data.getCurrentFloor() + "]");
                floorStmt.executeUpdate();
            }

            connection.commit();
            return true;
        } catch (SQLException ex) {
            try {
                connection.rollback();
            } catch (SQLException rollbackEx) {
                ex.addSuppressed(rollbackEx);
            }
            if (isPrimaryKeyViolation(ex)) {
                return false;
            }
            throw ex;
        } finally {
            connection.setAutoCommit(previousAutoCommit);
        }
    }

    public boolean update(Connection connection, CharacterData data) throws SQLException {
        return updateWithUpdatedAt(connection, data, data.getUpdatedAt());
    }

    /**
     * Persists a list of {@link CharacterData} snapshots in transactionally bounded chunks using
     * {@link #DEFAULT_BATCH_CHUNK_SIZE}.
     */
    public BatchUpdateResult updateBatch(
            Connection connection,
            List<CharacterData> snapshots
    ) throws SQLException {
        return updateBatch(connection, snapshots, DEFAULT_BATCH_CHUNK_SIZE);
    }

    /**
     * Persists a list of {@link CharacterData} snapshots in transactionally bounded chunks.
     *
     * <p>Each chunk executes inside an explicit transaction ({@code autoCommit = false}). If any row
     * reports {@code 0} updated rows, {@link Statement#EXECUTE_FAILED}, or throws {@link SQLException},
     * the chunk is rolled back cleanly and salvaged per-row via {@code updateWithUpdatedAt}.</p>
     */
    public BatchUpdateResult updateBatch(
            Connection connection,
            List<CharacterData> snapshots,
            int chunkSize
    ) throws SQLException {
        return updateBatch(connection, snapshots, chunkSize, () -> false);
    }

    /**
     * Persists a list of {@link CharacterData} snapshots in transactionally bounded chunks with
     * an optional stop signal checked between chunks.
     *
     * <p>Each chunk executes inside an explicit transaction ({@code autoCommit = false}). If any row
     * reports {@code 0} updated rows, {@link Statement#EXECUTE_FAILED}, or throws {@link SQLException},
     * the chunk is rolled back cleanly and salvaged per-row via {@code updateWithUpdatedAt}. If
     * {@code shouldStop} returns {@code true} before a chunk starts, all remaining snapshots are
     * recorded as {@link BatchFailure.Reason#SQL_ERROR} so the caller can export them fail-closed.</p>
     */
    public BatchUpdateResult updateBatch(
            Connection connection,
            List<CharacterData> snapshots,
            int chunkSize,
            BooleanSupplier shouldStop
    ) throws SQLException {
        Objects.requireNonNull(connection, "connection must not be null");
        Objects.requireNonNull(snapshots, "snapshots must not be null");
        if (chunkSize < 1) {
            throw new IllegalArgumentException("chunkSize must be >= 1");
        }
        if (snapshots.isEmpty()) {
            return new BatchUpdateResult(0, List.of(), List.of());
        }

        long nowMillis = clock.millis();
        List<CharacterData> committedSnapshots = new ArrayList<>(snapshots.size());
        List<BatchFailure> failures = new ArrayList<>();

        for (int start = 0; start < snapshots.size(); start += chunkSize) {
            if (shouldStop != null && shouldStop.getAsBoolean()) {
                SQLException stopEx = new SQLException("Batch update stopped before chunk at index " + start);
                for (int i = start; i < snapshots.size(); i++) {
                    failures.add(new BatchFailure(snapshots.get(i), BatchFailure.Reason.SQL_ERROR, stopEx));
                }
                break;
            }
            int end = Math.min(start + chunkSize, snapshots.size());
            List<CharacterData> chunk = snapshots.subList(start, end);
            executeChunk(connection, chunk, nowMillis, committedSnapshots, failures);
        }

        return new BatchUpdateResult(committedSnapshots.size(), committedSnapshots, failures);
    }

    private void executeChunk(
            Connection connection,
            List<CharacterData> chunk,
            long nowMillis,
            List<CharacterData> committedSnapshots,
            List<BatchFailure> failures
    ) throws SQLException {
        boolean prevAutoCommit = connection.getAutoCommit();
        connection.setAutoCommit(false);
        try {
            try (PreparedStatement stmt = connection.prepareStatement(UPDATE_PLAYER)) {
                for (CharacterData row : chunk) {
                    bindUpdateParameters(stmt, row, nowMillis);
                    stmt.addBatch();
                }
                int[] counts = stmt.executeBatch();
                verifyBatchCounts(counts, chunk.size());
            }
            connection.commit();
            committedSnapshots.addAll(chunk);
        } catch (SQLException ex) {
            rollbackSafely(connection, ex);
            fallbackPerRow(connection, chunk, nowMillis, committedSnapshots, failures);
        } finally {
            connection.setAutoCommit(prevAutoCommit);
        }
    }

    private static void verifyBatchCounts(int[] counts, int expectedSize) throws SQLException {
        if (counts == null || counts.length != expectedSize) {
            throw new SQLException("Unexpected executeBatch count length: "
                    + (counts == null ? "null" : counts.length) + " (expected " + expectedSize + ")");
        }
        for (int i = 0; i < counts.length; i++) {
            int count = counts[i];
            if (count > 0 || count == Statement.SUCCESS_NO_INFO) {
                continue;
            }
            if (count == 0) {
                throw new SQLException("Missing row during batch update at chunk index " + i);
            }
            if (count == Statement.EXECUTE_FAILED) {
                throw new SQLException("Statement.EXECUTE_FAILED during batch update at chunk index " + i);
            }
            throw new SQLException("Unexpected batch update count " + count + " at chunk index " + i);
        }
    }

    private static void rollbackSafely(Connection connection, SQLException primaryEx) {
        try {
            connection.rollback();
        } catch (SQLException rollbackEx) {
            primaryEx.addSuppressed(rollbackEx);
        }
    }

    private void fallbackPerRow(
            Connection connection,
            List<CharacterData> chunk,
            long nowMillis,
            List<CharacterData> committedSnapshots,
            List<BatchFailure> failures
    ) {
        try {
            if (!connection.getAutoCommit()) {
                connection.setAutoCommit(true);
            }
        } catch (SQLException autoCommitEx) {
            for (CharacterData row : chunk) {
                failures.add(new BatchFailure(row, BatchFailure.Reason.SQL_ERROR, autoCommitEx));
            }
            return;
        }

        for (CharacterData row : chunk) {
            try {
                if (updateWithUpdatedAt(connection, row, nowMillis)) {
                    committedSnapshots.add(row);
                } else {
                    failures.add(new BatchFailure(row, BatchFailure.Reason.MISSING_ROW, null));
                }
            } catch (SQLException rowEx) {
                failures.add(new BatchFailure(row, BatchFailure.Reason.SQL_ERROR, rowEx));
            }
        }
    }

    private boolean updateWithUpdatedAt(
            Connection connection,
            CharacterData data,
            long updatedAtMillis
    ) throws SQLException {
        try (PreparedStatement stmt = connection.prepareStatement(UPDATE_PLAYER)) {
            bindUpdateParameters(stmt, data, updatedAtMillis);
            return stmt.executeUpdate() > 0;
        }
    }

    private static void bindUpdateParameters(
            PreparedStatement stmt,
            CharacterData data,
            long updatedAtMillis
    ) throws SQLException {
        stmt.setString(1, data.getUsername());
        setNullableString(stmt, 2, data.getRace() != null ? data.getRace().getId() : null);
        setNullableString(stmt, 3, data.getPlayerClass() != null ? data.getPlayerClass().getId() : null);
        stmt.setInt(4, data.getLevel());
        stmt.setLong(5, data.getXp());
        stmt.setInt(6, data.getCurrentFloor());
        stmt.setLong(7, data.getGold());
        setNullableString(stmt, 8, data.getGuildId());
        stmt.setInt(9, data.isTutorialCompleted() ? 1 : 0);
        stmt.setLong(10, updatedAtMillis);
        stmt.setString(11, data.getUuid().toString());
    }

    public boolean updateUsername(Connection connection, UUID uuid, String username) throws SQLException {
        try (PreparedStatement stmt = connection.prepareStatement(
                "UPDATE players SET username = ?, updated_at = ? WHERE uuid = ?")) {
            stmt.setString(1, username);
            stmt.setLong(2, Instant.now().toEpochMilli());
            stmt.setString(3, uuid.toString());
            return stmt.executeUpdate() > 0;
        }
    }

    public boolean updateRace(Connection connection, UUID uuid, Race race, boolean force) throws SQLException {
        String sql = force
                ? "UPDATE players SET race = ?, updated_at = ? WHERE uuid = ?"
                : "UPDATE players SET race = ?, updated_at = ? WHERE uuid = ? AND race IS NULL";
        try (PreparedStatement stmt = connection.prepareStatement(sql)) {
            setNullableString(stmt, 1, race != null ? race.getId() : null);
            stmt.setLong(2, Instant.now().toEpochMilli());
            stmt.setString(3, uuid.toString());
            return stmt.executeUpdate() > 0;
        }
    }

    public boolean updatePlayerClass(
            Connection connection,
            UUID uuid,
            PlayerClass playerClass,
            boolean force
    ) throws SQLException {
        String sql = force
                ? "UPDATE players SET player_class = ?, updated_at = ? WHERE uuid = ?"
                : "UPDATE players SET player_class = ?, updated_at = ? WHERE uuid = ? AND player_class IS NULL";
        try (PreparedStatement stmt = connection.prepareStatement(sql)) {
            setNullableString(stmt, 1, playerClass != null ? playerClass.getId() : null);
            stmt.setLong(2, Instant.now().toEpochMilli());
            stmt.setString(3, uuid.toString());
            return stmt.executeUpdate() > 0;
        }
    }

    public boolean updateTutorialCompleted(
            Connection connection,
            UUID uuid,
            boolean completed
    ) throws SQLException {
        boolean previousAutoCommit = connection.getAutoCommit();
        connection.setAutoCommit(false);
        try {
            int updated;
            try (PreparedStatement stmt = connection.prepareStatement(
                    "UPDATE players SET tutorial_completed = ?, updated_at = ? WHERE uuid = ?")) {
                stmt.setInt(1, completed ? 1 : 0);
                stmt.setLong(2, Instant.now().toEpochMilli());
                stmt.setString(3, uuid.toString());
                updated = stmt.executeUpdate();
            }

            if (updated > 0) {
                String existingQuests = "[]";
                try (PreparedStatement selectFloor = connection.prepareStatement(
                        "SELECT completed_quests FROM player_floors WHERE uuid = ?")) {
                    selectFloor.setString(1, uuid.toString());
                    try (ResultSet rs = selectFloor.executeQuery()) {
                        if (rs.next()) {
                            existingQuests = rs.getString("completed_quests");
                        }
                    }
                }

                String updatedQuests = updateQuestArrayJson(existingQuests, "floor_01_tutorial", completed);
                try (PreparedStatement floorStmt = connection.prepareStatement(
                        "UPDATE player_floors SET completed_quests = ? WHERE uuid = ?")) {
                    floorStmt.setString(1, updatedQuests);
                    floorStmt.setString(2, uuid.toString());
                    floorStmt.executeUpdate();
                }
            }

            connection.commit();
            return updated > 0;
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

    public boolean deleteByUuid(Connection connection, UUID uuid) throws SQLException {
        try (PreparedStatement stmt = connection.prepareStatement("DELETE FROM players WHERE uuid = ?")) {
            stmt.setString(1, uuid.toString());
            return stmt.executeUpdate() > 0;
        }
    }

    private CharacterData mapRow(ResultSet rs) throws SQLException {
        UUID uuid = UUID.fromString(rs.getString("uuid"));
        String username = rs.getString("username");
        Race race = Race.fromId(rs.getString("race")).orElse(null);
        PlayerClass playerClass = PlayerClass.fromId(rs.getString("player_class")).orElse(null);
        int level = rs.getInt("level");
        long xp = rs.getLong("xp");
        int currentFloor = rs.getInt("current_floor");
        long gold = rs.getLong("gold");
        String guildId = rs.getString("guild_id");
        boolean tutorialCompleted = rs.getInt("tutorial_completed") == 1;
        long createdAt = rs.getLong("created_at");
        long updatedAt = rs.getLong("updated_at");

        return new CharacterData(
                uuid,
                username,
                race,
                playerClass,
                level,
                xp,
                currentFloor,
                gold,
                guildId,
                tutorialCompleted,
                createdAt,
                updatedAt
        );
    }

    private static void setNullableString(PreparedStatement stmt, int index, String value) throws SQLException {
        if (value == null) {
            stmt.setNull(index, Types.VARCHAR);
        } else {
            stmt.setString(index, value);
        }
    }

    private static boolean isPrimaryKeyViolation(SQLException ex) {
        String msg = ex.getMessage();
        return msg != null && msg.contains("SQLITE_CONSTRAINT_PRIMARYKEY");
    }

    private static final Pattern JSON_STRING_PATTERN = Pattern.compile("\"([^\"]*)\"");

    static String updateQuestArrayJson(String rawJson, String questId, boolean present) {
        List<String> quests = new ArrayList<>();
        if (rawJson != null && !rawJson.isBlank()) {
            Matcher matcher = JSON_STRING_PATTERN.matcher(rawJson);
            while (matcher.find()) {
                String entry = matcher.group(1);
                if (!entry.isEmpty() && !quests.contains(entry)) {
                    quests.add(entry);
                }
            }
        }
        if (present) {
            if (!quests.contains(questId)) {
                quests.add(questId);
            }
        } else {
            quests.remove(questId);
        }

        StringBuilder sb = new StringBuilder("[");
        for (int i = 0; i < quests.size(); i++) {
            if (i > 0) {
                sb.append(',');
            }
            sb.append('"').append(quests.get(i)).append('"');
        }
        sb.append(']');
        return sb.toString();
    }

    /**
     * Atomically debits {@code amount} gold from {@code uuid} if {@code gold >= amount}.
     *
     * @return the updated gold balance if debited, or {@link Optional#empty()} if insufficient or missing
     */
    public Optional<Long> debitGold(Connection connection, UUID uuid, long amount, long updatedAt) throws SQLException {
        Objects.requireNonNull(connection, "connection must not be null");
        Objects.requireNonNull(uuid, "uuid must not be null");
        if (amount < 0L) {
            throw new IllegalArgumentException("amount must be >= 0, got: " + amount);
        }
        if (amount == 0L) {
            return findGold(connection, uuid);
        }
        try (PreparedStatement stmt = connection.prepareStatement(
                "UPDATE players SET gold = gold - ?, updated_at = ? WHERE uuid = ? AND gold >= ?")) {
            stmt.setLong(1, amount);
            stmt.setLong(2, updatedAt);
            stmt.setString(3, uuid.toString());
            stmt.setLong(4, amount);
            if (stmt.executeUpdate() != 1) {
                return Optional.empty();
            }
        }
        return findGold(connection, uuid);
    }

    /**
     * Atomically credits {@code amount} gold to {@code uuid}.
     *
     * @return the updated gold balance, or {@link Optional#empty()} if the player row does not exist
     */
    public Optional<Long> creditGold(Connection connection, UUID uuid, long amount, long updatedAt) throws SQLException {
        Objects.requireNonNull(connection, "connection must not be null");
        Objects.requireNonNull(uuid, "uuid must not be null");
        if (amount < 0L) {
            throw new IllegalArgumentException("amount must be >= 0, got: " + amount);
        }
        if (amount == 0L) {
            return findGold(connection, uuid);
        }
        try (PreparedStatement stmt = connection.prepareStatement(
                "UPDATE players SET gold = gold + ?, updated_at = ? WHERE uuid = ?")) {
            stmt.setLong(1, amount);
            stmt.setLong(2, updatedAt);
            stmt.setString(3, uuid.toString());
            if (stmt.executeUpdate() != 1) {
                return Optional.empty();
            }
        }
        return findGold(connection, uuid);
    }

    public Optional<Long> findGold(Connection connection, UUID uuid) throws SQLException {
        Objects.requireNonNull(connection, "connection must not be null");
        Objects.requireNonNull(uuid, "uuid must not be null");
        try (PreparedStatement stmt = connection.prepareStatement("SELECT gold FROM players WHERE uuid = ?")) {
            stmt.setString(1, uuid.toString());
            try (ResultSet rs = stmt.executeQuery()) {
                return rs.next() ? Optional.of(rs.getLong("gold")) : Optional.empty();
            }
        }
    }
}

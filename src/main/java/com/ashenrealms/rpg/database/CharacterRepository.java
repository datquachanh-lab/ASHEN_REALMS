package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.race.Race;

import com.google.gson.JsonArray;
import com.google.gson.Strictness;
import com.google.gson.stream.JsonReader;
import com.google.gson.stream.JsonToken;

import java.io.IOException;
import java.io.StringReader;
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

    // V4 social membership is authoritative in SQLite, independent of unload and recovery snapshots.
    private static final String UPDATE_V4 = UPDATE_PLAYER.replace("guild_id = ?, ", "");
    /** A read-only first-floor check. Reject malformed or ambiguous legacy progress. */
    public boolean hasValtheraAccess(Connection connection, UUID id) throws SQLException {
        try (PreparedStatement q = connection.prepareStatement(
                "SELECT unlocked_floors FROM player_floors WHERE uuid = ?")) {
            q.setString(1, id.toString());
            try (ResultSet rows = q.executeQuery()) {
                if (!rows.next()) return false;
                String raw = rows.getString(1);
                if (raw == null || rows.next()) return false;
                try (JsonReader reader = new JsonReader(new StringReader(raw))) {
                    reader.setStrictness(Strictness.STRICT);
                    reader.beginArray();
                    var floors = new java.util.HashSet<String>();
                    while (reader.hasNext()) {
                        if (reader.peek() != JsonToken.NUMBER) return false;
                        String floor = reader.nextString();
                        if (!floor.matches("[1-7]") || !floors.add(floor)) return false;
                    }
                    reader.endArray();
                    return reader.peek() == JsonToken.END_DOCUMENT && floors.contains("1");
                } catch (IOException | IllegalStateException invalid) {
                    return false;
                }
            }
        }
    }

    public Optional<CharacterData> findByUuid(Connection connection, UUID uuid) throws SQLException {
        try (PreparedStatement stmt = connection.prepareStatement(GenerationFence.enabled(connection)
                ? "SELECT p.*,g.generation_id FROM players p LEFT JOIN character_generations g ON p.uuid=g.uuid WHERE p.uuid=?"
                : SELECT_BY_UUID)) {
            stmt.setString(1, uuid.toString());
            try (ResultSet rs = stmt.executeQuery()) {
                if (!rs.next()) {
                    return Optional.empty();
                }
                CharacterData row = mapRow(rs);
                if (GenerationFence.enabled(connection)) {
                    long generation = rs.getLong("generation_id");
                    if (generation <= 0) throw new SQLException("Character generation missing");
                    String choice = rs.getString("gender");
                    row.withIdentity(generation, choice == null ? null :
                            com.ashenrealms.rpg.character.CharacterGender.valueOf(choice));
                }
                return Optional.of(row);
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
            if (GenerationFence.enabled(connection)) {
                if (data.generation()!=0 || data.gender()!=null) throw new SQLException("Cannot recreate from snapshot");
                GenerationFence.allocate(connection,data.getUuid());
            }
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
            if (GenerationFence.enabled(connection)) data.withIdentity(GenerationFence.expected(data.getUuid()), null);
            return true;
        } catch (SQLException | RuntimeException ex) {
            try {
                connection.rollback();
            } catch (SQLException rollbackEx) {
                ex.addSuppressed(rollbackEx);
            }
            if (ex instanceof SQLException sql && isPrimaryKeyViolation(sql)) {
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
        return updateBatch(connection, snapshots, chunkSize, shouldStop, false);
    }

    /** Persist the timestamp already embedded in every recovery snapshot, including per-row fallback. */
    public BatchUpdateResult updateShutdownBatch(
            Connection connection,
            List<CharacterData> snapshots,
            int chunkSize,
            BooleanSupplier shouldStop
    ) throws SQLException {
        return updateBatch(connection, snapshots, chunkSize, shouldStop, true);
    }

    private BatchUpdateResult updateBatch(
            Connection connection,
            List<CharacterData> snapshots,
            int chunkSize,
            BooleanSupplier shouldStop,
            boolean shutdown
    ) throws SQLException {
        Objects.requireNonNull(connection, "connection must not be null");
        Objects.requireNonNull(snapshots, "snapshots must not be null");
        if (chunkSize < 1) {
            throw new IllegalArgumentException("chunkSize must be >= 1");
        }
        if (snapshots.isEmpty()) {
            return new BatchUpdateResult(0, List.of(), List.of());
        }

        long nowMillis = shutdown ? snapshots.get(0).getUpdatedAt() : clock.millis();
        if (shutdown && snapshots.stream().anyMatch(row -> row.getUpdatedAt() != nowMillis)) {
            throw new IllegalArgumentException("Inconsistent shutdown snapshot timestamps");
        }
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
        if (!prevAutoCommit && GenerationFence.enabled(connection)) throw new SQLException("Batch requires its own transaction");
        boolean committing = false;
        boolean restore = true;
        connection.setAutoCommit(false);
        try {
            var owners = new java.util.HashMap<UUID,Long>();
            for (var row:chunk)
                if (owners.put(row.getUuid(),row.generation())!=null) throw new SQLException("Duplicate batch identity");
            try (var scope=GenerationFence.batch(connection,owners);
                 PreparedStatement stmt = connection.prepareStatement(GenerationFence.enabled(connection)?UPDATE_V4:UPDATE_PLAYER)) {
                for (CharacterData row : chunk) {
                    bindUpdateParameters(stmt, row, nowMillis,GenerationFence.enabled(connection));
                    stmt.addBatch();
                }
                int[] counts = stmt.executeBatch();
                verifyBatchCounts(counts, chunk.size(), GenerationFence.enabled(connection));
            }
            committing = true;
            connection.commit();
            committedSnapshots.addAll(chunk);
        } catch (SQLException | RuntimeException | Error ex) {
            try {
                connection.rollback();
            } catch (SQLException | RuntimeException rollback) {
                restore = false;
                ex.addSuppressed(rollback);
                try { connection.close(); } catch (SQLException close) { ex.addSuppressed(close); }
                throw ex;
            }
            if (committing || !(ex instanceof SQLException)) throw ex;
            fallbackPerRow(connection, chunk, nowMillis, committedSnapshots, failures);
        } finally {
            if (restore) connection.setAutoCommit(prevAutoCommit);
        }
    }

    static void verifyBatchCounts(int[] counts, int expectedSize, boolean fenced) throws SQLException {
        if (counts == null || counts.length != expectedSize) {
            throw new SQLException("Unexpected executeBatch count length: "
                    + (counts == null ? "null" : counts.length) + " (expected " + expectedSize + ")");
        }
        for (int i = 0; i < counts.length; i++) {
            int count = counts[i];
            if (count == 1 || (!fenced && count == Statement.SUCCESS_NO_INFO)) {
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
        try (var scope=GenerationFence.bind(connection,data.getUuid(),data.generation());
             PreparedStatement stmt = connection.prepareStatement(GenerationFence.enabled(connection)?UPDATE_V4:UPDATE_PLAYER)) {
            bindUpdateParameters(stmt, data, updatedAtMillis,GenerationFence.enabled(connection));
            return stmt.executeUpdate() == 1;
        }
    }

    private static void bindUpdateParameters(
            PreparedStatement stmt,
            CharacterData data,
            long updatedAtMillis, boolean fenced
    ) throws SQLException {
        stmt.setString(1, data.getUsername());
        setNullableString(stmt, 2, data.getRace() != null ? data.getRace().getId() : null);
        setNullableString(stmt, 3, data.getPlayerClass() != null ? data.getPlayerClass().getId() : null);
        stmt.setInt(4, data.getLevel());
        stmt.setLong(5, data.getXp());
        stmt.setInt(6, data.getCurrentFloor());
        stmt.setLong(7, data.getGold());
        int index=8;
        if(!fenced)setNullableString(stmt,index++,data.getGuildId());
        stmt.setInt(index++, data.isTutorialCompleted() ? 1 : 0);
        stmt.setLong(index++, updatedAtMillis);
        stmt.setString(index, data.getUuid().toString());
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
        return writeTutorial(connection, uuid, completed, 0).completed();
    }

    public record TrainingResult(boolean completed, boolean awarded, long gold) {
        public static final TrainingResult REJECTED = new TrainingResult(false, false, 0);
    }

    /** Only called for a server-confirmed pair of training actions, never by the admin flag. */
    public TrainingResult finishTraining(Connection connection, UUID uuid, long generation) throws SQLException {
        if (generation <= 0 || !GenerationFence.enabled(connection) || GenerationFence.expected(uuid) != generation)
            throw new SQLException("Training requires the captured generation");
        return writeTutorial(connection, uuid, true, generation);
    }

    private TrainingResult writeTutorial(Connection connection, UUID uuid, boolean completed,
                                         long rewardGeneration) throws SQLException {
        if (!connection.getAutoCommit()) throw new SQLException("Tutorial update requires its own transaction");
        boolean awarded = false;
        long gold = 0;
        connection.setAutoCommit(false);
        boolean resolved = false;
        try {
            int updated;
            try (PreparedStatement stmt = connection.prepareStatement(
                    "UPDATE players SET tutorial_completed = ?, updated_at = ? WHERE uuid = ?" +
                    (rewardGeneration == 0 ? "" : " AND tutorial_completed=0 AND player_class IS NULL" +
                            " AND race IS NOT NULL AND current_floor=1 AND EXISTS (SELECT 1 FROM character_generations g" +
                            " WHERE g.uuid=players.uuid AND g.generation_id=?)"))) {
                if (rewardGeneration > 0) stmt.setLong(4, rewardGeneration);
                stmt.setInt(1, completed ? 1 : 0);
                stmt.setLong(2, Instant.now().toEpochMilli());
                stmt.setString(3, uuid.toString());
                updated = stmt.executeUpdate();
            }

            if (updated > 0) {
                String existingQuests;
                try (PreparedStatement selectFloor = connection.prepareStatement(
                        "SELECT completed_quests FROM player_floors WHERE uuid = ?")) {
                    selectFloor.setString(1, uuid.toString());
                    try (ResultSet rs = selectFloor.executeQuery()) {
                        if (!rs.next()) throw new SQLException("Missing floor progress for tutorial");
                        existingQuests = rs.getString("completed_quests");
                    }
                }

                String updatedQuests = updateQuestArrayJson(existingQuests, "floor_01_tutorial", completed);
                if (rewardGeneration > 0) {
                    if (!hasValtheraAccess(connection, uuid)) throw new SQLException("Missing Valthera unlock");
                    String marker = "valthera_smith_grant_" + rewardGeneration;
                    String marked = updateQuestArrayJson(updatedQuests, marker, true);
                    // Compare parsed quest IDs, including escaped JSON. Admin tutorial toggles preserve this marker.
                    if (updateQuestArrayJson(updatedQuests, marker, false).equals(updatedQuests)) {
                        var wallet = new MaterialWalletRepository();
                        gold = Math.addExact(findGold(connection, uuid).orElseThrow(), 150L);
                        long iron = Math.addExact(wallet.getBalance(connection, uuid, "mat_floor_01"), 4L);
                        long moss = Math.addExact(wallet.getBalance(connection, uuid, "mat_floor_02"), 2L);
                        if (creditGold(connection, uuid, 150, Instant.now().toEpochMilli()).orElseThrow() != gold)
                            throw new SQLException("Training gold mismatch");
                        wallet.credit(connection, uuid, "mat_floor_01", 4);
                        wallet.credit(connection, uuid, "mat_floor_02", 2);
                        if (wallet.getBalance(connection, uuid, "mat_floor_01") != iron
                                || wallet.getBalance(connection, uuid, "mat_floor_02") != moss)
                            throw new SQLException("Training materials mismatch");
                        updatedQuests = marked;
                        awarded = true;
                    }
                }
                try (PreparedStatement floorStmt = connection.prepareStatement(
                        "UPDATE player_floors SET completed_quests = ? WHERE uuid = ?")) {
                    floorStmt.setString(1, updatedQuests);
                    floorStmt.setString(2, uuid.toString());
                    if (floorStmt.executeUpdate() != 1) throw new SQLException("Floor progress update rejected");
                }
            }

            connection.commit();
            resolved = true;
            return new TrainingResult(updated > 0, awarded, gold);
        } catch (SQLException | RuntimeException | Error ex) {
            try {
                connection.rollback();
                resolved = true;
            } catch (SQLException rollbackEx) {
                // Restoring auto-commit after a failed rollback could commit a partial update.
                ex.addSuppressed(rollbackEx);
                try { connection.close(); } catch (SQLException closeEx) { ex.addSuppressed(closeEx); }
                throw ex;
            }
            throw ex;
        } finally {
            if (resolved) connection.setAutoCommit(true);
        }
    }

    public boolean updateGender(Connection connection, UUID id, long generation,
                                com.ashenrealms.rpg.character.CharacterGender choice) throws SQLException {
        if (generation<=0 || GenerationFence.expected(id)!=generation) throw new SQLException("Unbound choice");
        try (var q=connection.prepareStatement("""
            UPDATE players SET gender=? WHERE uuid=? AND race IS NOT NULL
              AND EXISTS(SELECT 1 FROM character_generations g WHERE g.uuid=players.uuid AND g.generation_id=?)
            """)) {
            q.setString(1,choice.name());
            q.setString(2,id.toString());
            q.setLong(3,generation);
            return q.executeUpdate()==1;
        }
    }

    public boolean deleteByUuid(Connection connection, UUID uuid) throws SQLException {
        boolean fenced = GenerationFence.enabled(connection);
        if (fenced && (connection.getAutoCommit() ||
                !com.ashenrealms.rpg.character.CharacterManager.resetAuthorized(connection, uuid)))
            throw new SQLException("Missing reset confirmation");
        String sql = "DELETE FROM players WHERE uuid = ?" + (fenced
                ? " AND EXISTS (SELECT 1 FROM character_generations g WHERE g.uuid=players.uuid AND generation_id=?)" : "");
        try (PreparedStatement stmt = connection.prepareStatement(sql)) {
            stmt.setString(1, uuid.toString());
            if (fenced) stmt.setLong(2,GenerationFence.expected(uuid));
            return stmt.executeUpdate() == 1;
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

    static String updateQuestArrayJson(String rawJson, String questId, boolean present) throws SQLException {
        if (rawJson == null) throw new SQLException("Missing completed quests");
        JsonArray quests = new JsonArray();
        boolean found = false;
        try (JsonReader reader = new JsonReader(new StringReader(rawJson))) {
            reader.setStrictness(Strictness.STRICT);
            reader.beginArray();
            while (reader.hasNext()) {
                if (reader.peek() != JsonToken.STRING) throw new SQLException("Invalid completed quest ID");
                String entry = reader.nextString();
                if (!entry.equals(questId)) {
                    quests.add(entry);
                } else {
                    if (present && !found) quests.add(entry);
                    found = true;
                }
            }
            reader.endArray();
            if (reader.peek() != JsonToken.END_DOCUMENT) throw new SQLException("Trailing quest data");
        } catch (IOException | IllegalStateException malformed) {
            throw new SQLException("Invalid completed quest array", malformed);
        }
        if (present && !found) quests.add(questId);
        return quests.toString();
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
                "UPDATE players SET gold = gold + ?, updated_at = ? WHERE uuid = ? "
                        + "AND typeof(gold) = 'integer' AND gold BETWEEN 0 AND ?")) {
            stmt.setLong(1, amount);
            stmt.setLong(2, updatedAt);
            stmt.setString(3, uuid.toString());
            stmt.setLong(4, Long.MAX_VALUE - amount);
            int changed = stmt.executeUpdate();
            if (changed != 1) {
                if (changed == 0 && findGold(connection, uuid).isEmpty()) return Optional.empty();
                throw new SQLException("Gold credit rejected or out of range");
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

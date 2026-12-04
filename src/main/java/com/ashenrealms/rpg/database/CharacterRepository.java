package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.race.Race;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Types;
import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.UUID;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * JDBC repository for {@link CharacterData} using {@link PreparedStatement} and UUID primary keys.
 */
public final class CharacterRepository {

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
        try (PreparedStatement stmt = connection.prepareStatement(UPDATE_PLAYER)) {
            stmt.setString(1, data.getUsername());
            setNullableString(stmt, 2, data.getRace() != null ? data.getRace().getId() : null);
            setNullableString(stmt, 3, data.getPlayerClass() != null ? data.getPlayerClass().getId() : null);
            stmt.setInt(4, data.getLevel());
            stmt.setLong(5, data.getXp());
            stmt.setInt(6, data.getCurrentFloor());
            stmt.setLong(7, data.getGold());
            setNullableString(stmt, 8, data.getGuildId());
            stmt.setInt(9, data.isTutorialCompleted() ? 1 : 0);
            stmt.setLong(10, data.getUpdatedAt());
            stmt.setString(11, data.getUuid().toString());
            return stmt.executeUpdate() > 0;
        }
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
}

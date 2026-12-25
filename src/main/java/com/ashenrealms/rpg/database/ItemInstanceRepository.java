package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.items.DurabilityState;
import com.ashenrealms.rpg.items.ItemInstance;
import com.ashenrealms.rpg.items.Rarity;
import com.ashenrealms.rpg.items.SocketState;
import com.ashenrealms.rpg.items.Tier;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.List;
import java.util.Objects;
import java.util.Optional;
import java.util.UUID;

/**
 * JDBC repository for {@code item_instances} with optimistic locking via {@code revision}.
 */
public final class ItemInstanceRepository {

    private static final String INSERT_SQL = """
            INSERT INTO item_instances (
                instance_id, owner_uuid, template_id, rarity,
                enhancement_level, unlocked_sockets, broken_sockets, socketed_runes,
                tier, durability, max_durability, revision
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """;
    private static final String V4_INSERT_SQL = """
            INSERT INTO item_instances (
                owner_generation_id, instance_id, owner_uuid, template_id, rarity,
                enhancement_level, unlocked_sockets, broken_sockets, socketed_runes,
                tier, durability, max_durability, revision
            ) VALUES (ashen_generation(), ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """;

    private static final String SELECT_BY_ID_SQL = """
            SELECT instance_id, owner_uuid, template_id, rarity,
                   enhancement_level, unlocked_sockets, broken_sockets, socketed_runes,
                   tier, durability, max_durability, revision
            FROM item_instances
            WHERE instance_id = ?
            """;
    private static final String V4_SELECT_BY_ID_SQL = """
            SELECT owner_generation_id, instance_id, owner_uuid, template_id, rarity,
                   enhancement_level, unlocked_sockets, broken_sockets, socketed_runes,
                   tier, durability, max_durability, revision
            FROM item_instances
            WHERE owner_generation_id=ashen_expected(owner_uuid) AND instance_id = ?
            """;

    private static final String SELECT_BY_OWNER_SQL = """
            SELECT instance_id, owner_uuid, template_id, rarity,
                   enhancement_level, unlocked_sockets, broken_sockets, socketed_runes,
                   tier, durability, max_durability, revision
            FROM item_instances
            WHERE owner_uuid = ?
            """;
    private static final String V4_SELECT_BY_OWNER_SQL = """
            SELECT owner_generation_id, instance_id, owner_uuid, template_id, rarity,
                   enhancement_level, unlocked_sockets, broken_sockets, socketed_runes,
                   tier, durability, max_durability, revision
            FROM item_instances
            WHERE owner_generation_id=ashen_expected(owner_uuid) AND owner_uuid = ?
            """;

    private static final String UPDATE_OPTIMISTIC_SQL = """
            UPDATE item_instances
            SET owner_uuid = ?,
                template_id = ?,
                rarity = ?,
                enhancement_level = ?,
                unlocked_sockets = ?,
                broken_sockets = ?,
                socketed_runes = ?,
                tier = ?,
                durability = ?,
                max_durability = ?,
                revision = ?
            WHERE instance_id = ? AND revision = ?
            """;
    private static final String V4_UPDATE_OPTIMISTIC_SQL = """
            UPDATE item_instances
            SET owner_uuid = ?,
                template_id = ?,
                rarity = ?,
                enhancement_level = ?,
                unlocked_sockets = ?,
                broken_sockets = ?,
                socketed_runes = ?,
                tier = ?,
                durability = ?,
                max_durability = ?,
                revision = ?
            WHERE owner_generation_id=ashen_expected(owner_uuid) AND instance_id = ? AND revision = ?
            """;

    private static final String DELETE_BY_ID_SQL = "DELETE FROM item_instances WHERE instance_id = ?";
    private static final String V4_DELETE_BY_ID_SQL = "DELETE FROM item_instances WHERE owner_generation_id=ashen_expected(owner_uuid) AND instance_id = ?";

    public void insert(Connection connection, ItemInstance item) throws SQLException {
        Objects.requireNonNull(connection, "connection must not be null");
        Objects.requireNonNull(item, "item must not be null");
        if (GenerationFence.enabled(connection) && item.generation()!=GenerationFence.expected(item.ownerUuid()))
            throw new SQLException("Wrong item generation");

        try (PreparedStatement stmt = connection.prepareStatement(GenerationFence.enabled(connection) ? V4_INSERT_SQL : INSERT_SQL)) {
            stmt.setString(1, item.instanceId().toString());
            stmt.setString(2, item.ownerUuid().toString());
            stmt.setString(3, item.templateId());
            stmt.setString(4, item.rarity().name());
            stmt.setInt(5, item.enhancementLevel());
            stmt.setInt(6, item.sockets().unlockedSockets());
            stmt.setInt(7, item.sockets().brokenSockets());
            stmt.setString(8, serializeRunes(item.sockets().socketedRunes()));
            stmt.setInt(9, item.tier().getValue());
            stmt.setInt(10, item.durability().current());
            stmt.setInt(11, item.durability().max());
            stmt.setInt(12, item.revision());
            stmt.executeUpdate();
        }
    }

    public Optional<ItemInstance> findById(Connection connection, UUID instanceId) throws SQLException {
        Objects.requireNonNull(connection, "connection must not be null");
        Objects.requireNonNull(instanceId, "instanceId must not be null");

        try (PreparedStatement stmt = connection.prepareStatement(GenerationFence.enabled(connection) ? V4_SELECT_BY_ID_SQL : SELECT_BY_ID_SQL)) {
            stmt.setString(1, instanceId.toString());
            try (ResultSet rs = stmt.executeQuery()) {
                return rs.next() ? Optional.of(mapRow(rs)) : Optional.empty();
            }
        }
    }

    public List<ItemInstance> findByOwner(Connection connection, UUID ownerUuid) throws SQLException {
        Objects.requireNonNull(connection, "connection must not be null");
        Objects.requireNonNull(ownerUuid, "ownerUuid must not be null");

        List<ItemInstance> results = new ArrayList<>();
        try (PreparedStatement stmt = connection.prepareStatement(GenerationFence.enabled(connection) ? V4_SELECT_BY_OWNER_SQL : SELECT_BY_OWNER_SQL)) {
            stmt.setString(1, ownerUuid.toString());
            try (ResultSet rs = stmt.executeQuery()) {
                while (rs.next()) {
                    results.add(mapRow(rs));
                }
            }
        }
        return List.copyOf(results);
    }

    /**
     * Updates an item instance only if its persisted {@code revision} matches {@code expectedRevision}.
     */
    public boolean updateWithRevision(
            Connection connection,
            ItemInstance updated,
            int expectedRevision
    ) throws SQLException {
        Objects.requireNonNull(connection, "connection must not be null");
        Objects.requireNonNull(updated, "updated must not be null");
        if (GenerationFence.enabled(connection) && (updated.generation()<=0 ||
                updated.generation()!=GenerationFence.expected(updated.ownerUuid()))) return false;

        try (PreparedStatement stmt = connection.prepareStatement(GenerationFence.enabled(connection) ? V4_UPDATE_OPTIMISTIC_SQL : UPDATE_OPTIMISTIC_SQL)) {
            stmt.setString(1, updated.ownerUuid().toString());
            stmt.setString(2, updated.templateId());
            stmt.setString(3, updated.rarity().name());
            stmt.setInt(4, updated.enhancementLevel());
            stmt.setInt(5, updated.sockets().unlockedSockets());
            stmt.setInt(6, updated.sockets().brokenSockets());
            stmt.setString(7, serializeRunes(updated.sockets().socketedRunes()));
            stmt.setInt(8, updated.tier().getValue());
            stmt.setInt(9, updated.durability().current());
            stmt.setInt(10, updated.durability().max());
            stmt.setInt(11, updated.revision());
            stmt.setString(12, updated.instanceId().toString());
            stmt.setInt(13, expectedRevision);
            return stmt.executeUpdate() == 1;
        }
    }

    public boolean deleteById(Connection connection, UUID instanceId) throws SQLException {
        Objects.requireNonNull(connection, "connection must not be null");
        Objects.requireNonNull(instanceId, "instanceId must not be null");

        try (PreparedStatement stmt = connection.prepareStatement(GenerationFence.enabled(connection) ? V4_DELETE_BY_ID_SQL : DELETE_BY_ID_SQL)) {
            stmt.setString(1, instanceId.toString());
            return stmt.executeUpdate() == 1;
        }
    }

    private static ItemInstance mapRow(ResultSet rs) throws SQLException {
        UUID instanceId = UUID.fromString(rs.getString("instance_id"));
        UUID ownerUuid = UUID.fromString(rs.getString("owner_uuid"));
        String templateId = rs.getString("template_id");
        String rarityRaw = rs.getString("rarity");
        Rarity rarity = Rarity.fromKey(rarityRaw)
                .orElseThrow(() -> new SQLException("Unknown rarity in DB: " + rarityRaw));
        int enhancementLevel = rs.getInt("enhancement_level");
        int unlockedSockets = rs.getInt("unlocked_sockets");
        int brokenSockets = rs.getInt("broken_sockets");
        List<String> runes = parseRunes(rs.getString("socketed_runes"));
        Tier tier = Tier.fromValue(rs.getInt("tier"));
        int durability = rs.getInt("durability");
        int maxDurability = rs.getInt("max_durability");
        int revision = rs.getInt("revision");

        return new ItemInstance(
                instanceId,
                ownerUuid,
                templateId,
                rarity,
                tier,
                new DurabilityState(durability, maxDurability),
                revision,
                enhancementLevel,
                new SocketState(unlockedSockets, brokenSockets, runes),
                rs.getMetaData().getColumnCount()>12 ? rs.getLong("owner_generation_id") : 0
        );
    }

    static String serializeRunes(List<String> runes) {
        if (runes == null || runes.isEmpty()) {
            return "[]";
        }
        StringBuilder sb = new StringBuilder("[");
        for (int i = 0; i < runes.size(); i++) {
            if (i > 0) {
                sb.append(',');
            }
            String escaped = runes.get(i).replace("\\", "\\\\").replace("\"", "\\\"");
            sb.append('"').append(escaped).append('"');
        }
        sb.append(']');
        return sb.toString();
    }

    static List<String> parseRunes(String json) {
        if (json == null || json.isBlank()) {
            return List.of();
        }
        String trimmed = json.trim();
        if ("[]".equals(trimmed) || trimmed.length() < 2) {
            return List.of();
        }
        if (trimmed.startsWith("[") && trimmed.endsWith("]")) {
            trimmed = trimmed.substring(1, trimmed.length() - 1).trim();
        }
        if (trimmed.isEmpty()) {
            return List.of();
        }
        List<String> result = new ArrayList<>();
        StringBuilder current = new StringBuilder();
        boolean inQuotes = false;
        boolean escaping = false;
        for (int i = 0; i < trimmed.length(); i++) {
            char c = trimmed.charAt(i);
            if (escaping) {
                current.append(c);
                escaping = false;
            } else if (c == '\\') {
                escaping = true;
            } else if (c == '"') {
                inQuotes = !inQuotes;
            } else if (c == ',' && !inQuotes) {
                String token = current.toString().trim();
                if (!token.isEmpty()) {
                    result.add(token);
                }
                current.setLength(0);
            } else {
                current.append(c);
            }
        }
        String last = current.toString().trim();
        if (!last.isEmpty()) {
            result.add(last);
        }
        return List.copyOf(result);
    }
}

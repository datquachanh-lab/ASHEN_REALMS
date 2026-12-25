package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.items.EquipmentSlot;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.time.Clock;
import java.util.Collections;
import java.util.EnumMap;
import java.util.Map;
import java.util.Objects;
import java.util.Optional;
import java.util.UUID;

/**
 * JDBC repository for {@code player_equipment}, enforcing ownership matching against {@code item_instances}.
 */
public final class EquipmentRepository {

    private static final String CHECK_OWNER_SQL = "SELECT owner_uuid FROM item_instances WHERE instance_id = ?";
    private static final String V4_CHECK_OWNER_SQL = "SELECT owner_uuid FROM item_instances WHERE instance_id = ? AND owner_generation_id=ashen_expected(owner_uuid)";

    private static final String UPSERT_EQUIP_SQL = """
            INSERT INTO player_equipment (owner_uuid, slot, instance_id, equipped_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(owner_uuid, slot) DO UPDATE SET
                instance_id = excluded.instance_id,
                equipped_at = excluded.equipped_at
            """;

    private static final String DELETE_SLOT_SQL =
            "DELETE FROM player_equipment WHERE owner_uuid = ? AND slot = ?";

    private static final String SELECT_BY_OWNER_SQL =
            "SELECT slot, instance_id FROM player_equipment WHERE owner_uuid = ?";
    private static final String V4_SELECT_BY_OWNER_SQL = "SELECT slot, instance_id FROM player_equipment WHERE owner_uuid = ? AND EXISTS(SELECT 1 FROM item_instances i WHERE i.instance_id=player_equipment.instance_id AND i.owner_uuid=player_equipment.owner_uuid AND i.owner_generation_id=ashen_expected(i.owner_uuid))";

    private static final String SELECT_SLOT_SQL =
            "SELECT instance_id FROM player_equipment WHERE owner_uuid = ? AND slot = ?";
    private static final String V4_SELECT_SLOT_SQL = "SELECT instance_id FROM player_equipment WHERE owner_uuid = ? AND EXISTS(SELECT 1 FROM item_instances i WHERE i.instance_id=player_equipment.instance_id AND i.owner_uuid=player_equipment.owner_uuid AND i.owner_generation_id=ashen_expected(i.owner_uuid)) AND slot = ?";

    private final Clock clock;

    public EquipmentRepository() {
        this(Clock.systemUTC());
    }

    public EquipmentRepository(Clock clock) {
        this.clock = Objects.requireNonNull(clock, "clock must not be null");
    }

    /**
     * Equips {@code instanceId} into {@code slot} for {@code ownerUuid}, verifying item ownership.
     */
    public void equip(
            Connection connection,
            UUID ownerUuid,
            EquipmentSlot slot,
            UUID instanceId
    ) throws SQLException {
        Objects.requireNonNull(connection, "connection must not be null");
        Objects.requireNonNull(ownerUuid, "ownerUuid must not be null");
        Objects.requireNonNull(slot, "slot must not be null");
        Objects.requireNonNull(instanceId, "instanceId must not be null");

        String persistedOwner = findItemOwner(connection, instanceId)
                .orElseThrow(() -> new IllegalArgumentException("Item instance not found: " + instanceId));
        if (!ownerUuid.toString().equals(persistedOwner)) {
            throw new IllegalArgumentException(
                    "Ownership mismatch for item " + instanceId + ": expected " + persistedOwner + ", got " + ownerUuid);
        }

        try (PreparedStatement stmt = connection.prepareStatement(UPSERT_EQUIP_SQL)) {
            stmt.setString(1, ownerUuid.toString());
            stmt.setString(2, slot.name());
            stmt.setString(3, instanceId.toString());
            stmt.setLong(4, clock.millis());
            stmt.executeUpdate();
        }
    }

    public boolean unequip(Connection connection, UUID ownerUuid, EquipmentSlot slot) throws SQLException {
        Objects.requireNonNull(connection, "connection must not be null");
        Objects.requireNonNull(ownerUuid, "ownerUuid must not be null");
        Objects.requireNonNull(slot, "slot must not be null");

        try (PreparedStatement stmt = connection.prepareStatement(DELETE_SLOT_SQL)) {
            stmt.setString(1, ownerUuid.toString());
            stmt.setString(2, slot.name());
            return stmt.executeUpdate() == 1;
        }
    }

    public Map<EquipmentSlot, UUID> findEquippedByOwner(Connection connection, UUID ownerUuid) throws SQLException {
        Objects.requireNonNull(connection, "connection must not be null");
        Objects.requireNonNull(ownerUuid, "ownerUuid must not be null");

        EnumMap<EquipmentSlot, UUID> equipped = new EnumMap<>(EquipmentSlot.class);
        try (PreparedStatement stmt = connection.prepareStatement(GenerationFence.enabled(connection) ? V4_SELECT_BY_OWNER_SQL : SELECT_BY_OWNER_SQL)) {
            stmt.setString(1, ownerUuid.toString());
            try (ResultSet rs = stmt.executeQuery()) {
                while (rs.next()) {
                    EquipmentSlot slot = EquipmentSlot.valueOf(rs.getString("slot"));
                    UUID instanceId = UUID.fromString(rs.getString("instance_id"));
                    equipped.put(slot, instanceId);
                }
            }
        }
        return Collections.unmodifiableMap(equipped);
    }

    public Optional<UUID> findEquippedSlot(
            Connection connection,
            UUID ownerUuid,
            EquipmentSlot slot
    ) throws SQLException {
        Objects.requireNonNull(connection, "connection must not be null");
        Objects.requireNonNull(ownerUuid, "ownerUuid must not be null");
        Objects.requireNonNull(slot, "slot must not be null");

        try (PreparedStatement stmt = connection.prepareStatement(GenerationFence.enabled(connection) ? V4_SELECT_SLOT_SQL : SELECT_SLOT_SQL)) {
            stmt.setString(1, ownerUuid.toString());
            stmt.setString(2, slot.name());
            try (ResultSet rs = stmt.executeQuery()) {
                return rs.next() ? Optional.of(UUID.fromString(rs.getString("instance_id"))) : Optional.empty();
            }
        }
    }

    private static Optional<String> findItemOwner(Connection connection, UUID instanceId) throws SQLException {
        try (PreparedStatement stmt = connection.prepareStatement(GenerationFence.enabled(connection) ? V4_CHECK_OWNER_SQL : CHECK_OWNER_SQL)) {
            stmt.setString(1, instanceId.toString());
            try (ResultSet rs = stmt.executeQuery()) {
                return rs.next() ? Optional.of(rs.getString("owner_uuid")) : Optional.empty();
            }
        }
    }
}

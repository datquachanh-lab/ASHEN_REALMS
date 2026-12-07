package com.ashenrealms.rpg.database;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.time.Clock;
import java.util.ArrayList;
import java.util.HexFormat;
import java.util.List;
import java.util.Objects;
import java.util.Optional;
import java.util.UUID;

/**
 * JDBC repository for {@code item_tx_ledger}, supporting idempotent two-phase delivery recovery.
 */
public final class ItemTransactionLedger {

    public enum TxState {
        COMMITTED_PENDING_DELIVERY,
        DELIVERED,
        ROLLED_BACK
    }

    public record TxRecord(
            UUID txId,
            UUID ownerUuid,
            String action,
            String payloadJson,
            String payloadHash,
            TxState state,
            long createdAt,
            long updatedAt
    ) {
    }

    private static final String SELECT_BY_TX_ID_SQL = """
            SELECT tx_id, owner_uuid, action, payload_json, payload_hash, state, created_at, updated_at
            FROM item_tx_ledger
            WHERE tx_id = ?
            """;

    private static final String SELECT_PENDING_BY_OWNER_SQL = """
            SELECT tx_id, owner_uuid, action, payload_json, payload_hash, state, created_at, updated_at
            FROM item_tx_ledger
            WHERE owner_uuid = ? AND state = 'COMMITTED_PENDING_DELIVERY'
            ORDER BY created_at ASC
            """;

    private static final String SELECT_DELIVERED_BY_OWNER_SQL = """
            SELECT tx_id, owner_uuid, action, payload_json, payload_hash, state, created_at, updated_at
            FROM item_tx_ledger
            WHERE owner_uuid = ? AND state = 'DELIVERED'
            ORDER BY created_at ASC
            """;

    private static final String INSERT_SQL = """
            INSERT INTO item_tx_ledger (
                tx_id, owner_uuid, action, payload_json, payload_hash, state, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, 'COMMITTED_PENDING_DELIVERY', ?, ?)
            """;

    private static final String UPDATE_STATE_SQL = """
            UPDATE item_tx_ledger
            SET state = ?, updated_at = ?
            WHERE tx_id = ? AND state = 'COMMITTED_PENDING_DELIVERY'
            """;

    private final Clock clock;

    public ItemTransactionLedger() {
        this(Clock.systemUTC());
    }

    public ItemTransactionLedger(Clock clock) {
        this.clock = Objects.requireNonNull(clock, "clock must not be null");
    }

    /**
     * Records a new {@code COMMITTED_PENDING_DELIVERY} ledger entry.
     *
     * @return {@code true} if newly inserted, {@code false} if an identical idempotent {@code txId} already exists
     * @throws IllegalStateException if {@code txId} already exists with a different owner, action, or payload hash
     */
    public boolean recordPendingDelivery(
            Connection connection,
            UUID txId,
            UUID ownerUuid,
            String action,
            String payloadJson
    ) throws SQLException {
        Objects.requireNonNull(connection, "connection must not be null");
        Objects.requireNonNull(txId, "txId must not be null");
        Objects.requireNonNull(ownerUuid, "ownerUuid must not be null");
        if (action == null || action.isBlank()) {
            throw new IllegalArgumentException("action must not be blank");
        }
        Objects.requireNonNull(payloadJson, "payloadJson must not be null");

        String payloadHash = sha256Hex(payloadJson);
        Optional<TxRecord> existing = findByTxId(connection, txId);
        if (existing.isPresent()) {
            TxRecord prev = existing.get();
            if (!prev.ownerUuid().equals(ownerUuid)
                    || !prev.action().equals(action)
                    || !prev.payloadHash().equals(payloadHash)) {
                throw new IllegalStateException(
                        "Transaction ID collision/mismatch for tx_id=" + txId);
            }
            return false;
        }

        long now = clock.millis();
        try (PreparedStatement stmt = connection.prepareStatement(INSERT_SQL)) {
            stmt.setString(1, txId.toString());
            stmt.setString(2, ownerUuid.toString());
            stmt.setString(3, action);
            stmt.setString(4, payloadJson);
            stmt.setString(5, payloadHash);
            stmt.setLong(6, now);
            stmt.setLong(7, now);
            stmt.executeUpdate();
            return true;
        }
    }

    public boolean markDelivered(Connection connection, UUID txId) throws SQLException {
        return transitionFromPending(connection, txId, TxState.DELIVERED);
    }

    public boolean markRolledBack(Connection connection, UUID txId) throws SQLException {
        return transitionFromPending(connection, txId, TxState.ROLLED_BACK);
    }

    public Optional<TxRecord> findByTxId(Connection connection, UUID txId) throws SQLException {
        Objects.requireNonNull(connection, "connection must not be null");
        Objects.requireNonNull(txId, "txId must not be null");

        try (PreparedStatement stmt = connection.prepareStatement(SELECT_BY_TX_ID_SQL)) {
            stmt.setString(1, txId.toString());
            try (ResultSet rs = stmt.executeQuery()) {
                return rs.next() ? Optional.of(mapRow(rs)) : Optional.empty();
            }
        }
    }

    public List<TxRecord> findPendingByOwner(Connection connection, UUID ownerUuid) throws SQLException {
        return findByOwnerAndSql(connection, ownerUuid, SELECT_PENDING_BY_OWNER_SQL);
    }

    public List<TxRecord> findDeliveredByOwner(Connection connection, UUID ownerUuid) throws SQLException {
        return findByOwnerAndSql(connection, ownerUuid, SELECT_DELIVERED_BY_OWNER_SQL);
    }

    private List<TxRecord> findByOwnerAndSql(Connection connection, UUID ownerUuid, String sql) throws SQLException {
        Objects.requireNonNull(connection, "connection must not be null");
        Objects.requireNonNull(ownerUuid, "ownerUuid must not be null");

        List<TxRecord> records = new ArrayList<>();
        try (PreparedStatement stmt = connection.prepareStatement(sql)) {
            stmt.setString(1, ownerUuid.toString());
            try (ResultSet rs = stmt.executeQuery()) {
                while (rs.next()) {
                    records.add(mapRow(rs));
                }
            }
        }
        return List.copyOf(records);
    }

    private boolean transitionFromPending(
            Connection connection,
            UUID txId,
            TxState targetState
    ) throws SQLException {
        Objects.requireNonNull(connection, "connection must not be null");
        Objects.requireNonNull(txId, "txId must not be null");

        try (PreparedStatement stmt = connection.prepareStatement(UPDATE_STATE_SQL)) {
            stmt.setString(1, targetState.name());
            stmt.setLong(2, clock.millis());
            stmt.setString(3, txId.toString());
            return stmt.executeUpdate() == 1;
        }
    }

    private static TxRecord mapRow(ResultSet rs) throws SQLException {
        return new TxRecord(
                UUID.fromString(rs.getString("tx_id")),
                UUID.fromString(rs.getString("owner_uuid")),
                rs.getString("action"),
                rs.getString("payload_json"),
                rs.getString("payload_hash"),
                TxState.valueOf(rs.getString("state")),
                rs.getLong("created_at"),
                rs.getLong("updated_at")
        );
    }

    static String sha256Hex(String input) {
        try {
            MessageDigest digest = MessageDigest.getInstance("SHA-256");
            byte[] hash = digest.digest(input.getBytes(StandardCharsets.UTF_8));
            return HexFormat.of().formatHex(hash);
        } catch (NoSuchAlgorithmException ex) {
            throw new IllegalStateException("SHA-256 unavailable", ex);
        }
    }
}

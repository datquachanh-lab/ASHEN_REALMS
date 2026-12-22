package com.ashenrealms.rpg.database;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.time.Clock;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Objects;
import java.util.UUID;

/**
 * JDBC repository for {@code material_balances}, guaranteeing non-negative balances.
 */
public final class MaterialWalletRepository {

    private static final String SELECT_BALANCE_SQL =
            "SELECT quantity FROM material_balances WHERE owner_uuid = ? AND material_id = ?";
    private static final String V4_SELECT_BALANCE_SQL = "SELECT quantity FROM material_balances WHERE owner_generation_id=ashen_expected(owner_uuid) AND owner_uuid = ? AND material_id = ?";

    private static final String SELECT_ALL_SQL =
            "SELECT material_id, quantity FROM material_balances WHERE owner_uuid = ? ORDER BY material_id";
    private static final String V4_SELECT_ALL_SQL = "SELECT material_id, quantity FROM material_balances WHERE owner_generation_id=ashen_expected(owner_uuid) AND owner_uuid = ? ORDER BY material_id";

    private static final String CREDIT_SQL = """
            INSERT INTO material_balances (owner_uuid, material_id, quantity, updated_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(owner_uuid, material_id) DO UPDATE SET
                quantity = quantity + excluded.quantity,
                updated_at = excluded.updated_at
            WHERE typeof(quantity) = 'integer' AND quantity BETWEEN 0 AND 9223372036854775807 - excluded.quantity
            """;
    private static final String V4_CREDIT_SQL = """
            INSERT INTO material_balances (owner_generation_id, owner_uuid, material_id, quantity, updated_at)
            VALUES (ashen_generation(), ?, ?, ?, ?)
            ON CONFLICT(owner_uuid, owner_generation_id, material_id) DO UPDATE SET
                quantity = quantity + excluded.quantity,
                updated_at = excluded.updated_at
            WHERE typeof(quantity) = 'integer' AND quantity BETWEEN 0 AND 9223372036854775807 - excluded.quantity
            """;

    private static final String DEBIT_SQL = """
            UPDATE material_balances
            SET quantity = quantity - ?,
                updated_at = ?
            WHERE owner_uuid = ? AND material_id = ? AND quantity >= ?
            """;
    private static final String V4_DEBIT_SQL = """
            UPDATE material_balances
            SET quantity = quantity - ?,
                updated_at = ?
            WHERE owner_generation_id=ashen_expected(owner_uuid) AND owner_uuid = ? AND material_id = ? AND quantity >= ?
            """;

    private final Clock clock;

    public MaterialWalletRepository() {
        this(Clock.systemUTC());
    }

    public MaterialWalletRepository(Clock clock) {
        this.clock = Objects.requireNonNull(clock, "clock must not be null");
    }

    public long getBalance(Connection connection, UUID ownerUuid, String materialId) throws SQLException {
        Objects.requireNonNull(connection, "connection must not be null");
        Objects.requireNonNull(ownerUuid, "ownerUuid must not be null");
        requireNonBlank(materialId, "materialId");

        try (PreparedStatement stmt = connection.prepareStatement(GenerationFence.enabled(connection) ? V4_SELECT_BALANCE_SQL : SELECT_BALANCE_SQL)) {
            stmt.setString(1, ownerUuid.toString());
            stmt.setString(2, materialId);
            try (ResultSet rs = stmt.executeQuery()) {
                return rs.next() ? rs.getLong("quantity") : 0L;
            }
        }
    }

    public Map<String, Long> getAllBalances(Connection connection, UUID ownerUuid) throws SQLException {
        Objects.requireNonNull(connection, "connection must not be null");
        Objects.requireNonNull(ownerUuid, "ownerUuid must not be null");

        Map<String, Long> balances = new LinkedHashMap<>();
        try (PreparedStatement stmt = connection.prepareStatement(GenerationFence.enabled(connection) ? V4_SELECT_ALL_SQL : SELECT_ALL_SQL)) {
            stmt.setString(1, ownerUuid.toString());
            try (ResultSet rs = stmt.executeQuery()) {
                while (rs.next()) {
                    balances.put(rs.getString("material_id"), rs.getLong("quantity"));
                }
            }
        }
        return Collections.unmodifiableMap(balances);
    }

    public void credit(Connection connection, UUID ownerUuid, String materialId, long amount) throws SQLException {
        Objects.requireNonNull(connection, "connection must not be null");
        Objects.requireNonNull(ownerUuid, "ownerUuid must not be null");
        requireNonBlank(materialId, "materialId");
        if (amount <= 0) {
            throw new IllegalArgumentException("credit amount must be > 0, got: " + amount);
        }

        try (PreparedStatement stmt = connection.prepareStatement(GenerationFence.enabled(connection) ? V4_CREDIT_SQL : CREDIT_SQL)) {
            stmt.setString(1, ownerUuid.toString());
            stmt.setString(2, materialId);
            stmt.setLong(3, amount);
            stmt.setLong(4, clock.millis());
            // A skipped credit must abort the enclosing exchange, including the payer's debit.
            if (stmt.executeUpdate() != 1) {
                throw new SQLException("Material credit rejected or out of range");
            }
        }
    }

    /**
     * Atomically debits {@code amount} if {@code quantity >= amount}. Returns {@code false} if insufficient.
     */
    public boolean debit(Connection connection, UUID ownerUuid, String materialId, long amount) throws SQLException {
        Objects.requireNonNull(connection, "connection must not be null");
        Objects.requireNonNull(ownerUuid, "ownerUuid must not be null");
        requireNonBlank(materialId, "materialId");
        if (amount <= 0) {
            throw new IllegalArgumentException("debit amount must be > 0, got: " + amount);
        }

        try (PreparedStatement stmt = connection.prepareStatement(GenerationFence.enabled(connection) ? V4_DEBIT_SQL : DEBIT_SQL)) {
            stmt.setLong(1, amount);
            stmt.setLong(2, clock.millis());
            stmt.setString(3, ownerUuid.toString());
            stmt.setString(4, materialId);
            stmt.setLong(5, amount);
            return stmt.executeUpdate() == 1;
        }
    }

    private static void requireNonBlank(String value, String field) {
        if (value == null || value.isBlank()) {
            throw new IllegalArgumentException(field + " must not be blank");
        }
    }
}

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
            long updatedAt,
            long generation, String requestKey, String attempt
    ) {
        public TxRecord(UUID tx,UUID owner,String action,String json,String hash,TxState state,long created,long updated) {
            this(tx,owner,action,json,hash,state,created,updated,0,null,null);
        }
        public boolean intact() { return sha256Hex(payloadJson).equals(payloadHash); }
    }

    private static final String SELECT_BY_TX_ID_SQL = """
            SELECT tx_id, owner_uuid, action, payload_json, payload_hash, state, created_at, updated_at
            FROM item_tx_ledger
            WHERE tx_id = ?
            """;
    private static final String V4_SELECT_BY_TX_ID_SQL = """
            SELECT owner_generation_id, request_key, delivery_attempt, tx_id, owner_uuid, action, payload_json, payload_hash, state, created_at, updated_at
            FROM item_tx_ledger
            WHERE tx_id = ?
            """;

    private static final String SELECT_PENDING_BY_OWNER_SQL = """
            SELECT tx_id, owner_uuid, action, payload_json, payload_hash, state, created_at, updated_at
            FROM item_tx_ledger
            WHERE owner_uuid = ? AND state = 'COMMITTED_PENDING_DELIVERY'
            ORDER BY created_at ASC
            """;
    private static final String V4_SELECT_PENDING_BY_OWNER_SQL = """
            SELECT owner_generation_id, request_key, delivery_attempt, tx_id, owner_uuid, action, payload_json, payload_hash, state, created_at, updated_at
            FROM item_tx_ledger
            WHERE owner_uuid = ? AND owner_generation_id=ashen_expected(owner_uuid) AND delivery_attempt IS NULL AND state = 'COMMITTED_PENDING_DELIVERY'
            ORDER BY created_at ASC
            """;

    private static final String SELECT_DELIVERED_BY_OWNER_SQL = """
            SELECT tx_id, owner_uuid, action, payload_json, payload_hash, state, created_at, updated_at
            FROM item_tx_ledger
            WHERE owner_uuid = ? AND state = 'DELIVERED'
            ORDER BY created_at ASC
            """;
    private static final String V4_SELECT_DELIVERED_BY_OWNER_SQL = """
            SELECT owner_generation_id, request_key, delivery_attempt, tx_id, owner_uuid, action, payload_json, payload_hash, state, created_at, updated_at
            FROM item_tx_ledger
            WHERE owner_uuid = ? AND owner_generation_id=ashen_expected(owner_uuid) AND delivery_attempt IS NULL AND state = 'DELIVERED'
            ORDER BY created_at ASC
            """;

    private static final String INSERT_SQL = """
            INSERT INTO item_tx_ledger (
                tx_id, owner_uuid, action, payload_json, payload_hash, state, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, 'COMMITTED_PENDING_DELIVERY', ?, ?)
            """;
    private static final String V4_INSERT_SQL = """
            INSERT INTO item_tx_ledger (
                owner_generation_id, request_key, tx_id, owner_uuid, action, payload_json, payload_hash, state, created_at, updated_at
            ) VALUES (ashen_generation(), ?, ?, ?, ?, ?, ?, 'COMMITTED_PENDING_DELIVERY', ?, ?)
            """;

    private static final String UPDATE_STATE_SQL = """
            UPDATE item_tx_ledger
            SET state = ?, updated_at = ?
            WHERE tx_id = ? AND state = 'COMMITTED_PENDING_DELIVERY'
            """;
    private static final String V4_UPDATE_STATE_SQL = """
            UPDATE item_tx_ledger
            SET state = ?, updated_at = ?
            WHERE tx_id = ? AND owner_generation_id=ashen_expected(owner_uuid) AND delivery_attempt IS NULL AND state = 'COMMITTED_PENDING_DELIVERY'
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
        return recordPendingDelivery(connection,txId,ownerUuid,action,payloadJson,action);
    }

    public boolean recordPendingDelivery(Connection connection, UUID txId, UUID ownerUuid, String action,
                                         String payloadJson, String requestKey) throws SQLException {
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
            if ((GenerationFence.enabled(connection) && (prev.generation()!=GenerationFence.expected(ownerUuid) || !Objects.equals(prev.requestKey(),requestKey)))
                    || !prev.ownerUuid().equals(ownerUuid)
                    || !prev.action().equals(action)
                    || !prev.payloadHash().equals(payloadHash)) {
                throw new IllegalStateException(
                        "Transaction ID collision/mismatch for tx_id=" + txId);
            }
            return false;
        }

        long now = clock.millis();
        try (PreparedStatement stmt = connection.prepareStatement(GenerationFence.enabled(connection) ? V4_INSERT_SQL : INSERT_SQL)) {
            int offset = GenerationFence.enabled(connection) ? 1 : 0;
            if (offset==1) stmt.setString(1, requestKey);
            stmt.setString(offset+1, txId.toString());
            stmt.setString(offset+2, ownerUuid.toString());
            stmt.setString(offset+3, action);
            stmt.setString(offset+4, payloadJson);
            stmt.setString(offset+5, payloadHash);
            stmt.setLong(offset+6, now);
            stmt.setLong(offset+7, now);
            stmt.executeUpdate();
            return true;
        }
    }

    /** Compare and set the durable delivery claim. An unknown outcome leaves it in place. */
    public boolean attempt(Connection c, TxRecord tx, String expected, String next, boolean delivered) throws SQLException {
        if (!c.getAutoCommit() || tx.generation()<=0 || tx.generation()!=GenerationFence.expected(tx.ownerUuid()))
            throw new SQLException("Delivery requires a committed, scoped transaction");
        try (var q=c.prepareStatement("""
            UPDATE item_tx_ledger SET delivery_attempt=?, state=?, updated_at=?
            WHERE tx_id=? AND owner_uuid=? AND owner_generation_id=?
            AND state='COMMITTED_PENDING_DELIVERY' AND delivery_attempt IS ?
            AND action=? AND payload_hash=? AND payload_json=? AND request_key IS ?
            """)) {
            q.setString(1,next);
            q.setString(2,delivered ? "DELIVERED" : "COMMITTED_PENDING_DELIVERY");
            q.setLong(3,clock.millis());
            q.setString(4,tx.txId().toString());
            q.setString(5,tx.ownerUuid().toString());
            q.setLong(6,tx.generation());
            q.setString(7,expected);
            q.setString(8,tx.action());
            q.setString(9,tx.payloadHash());
            q.setString(10,tx.payloadJson());
            q.setString(11,tx.requestKey());
            return q.executeUpdate()==1;
        }
    }

    public boolean markDelivered(Connection connection, UUID txId) throws SQLException {
        if (GenerationFence.enabled(connection)) {
            var record=findByTxId(connection,txId).orElse(null);
            if (record==null || "CRAFT_T1".equals(record.action())) return false;
        }
        return transitionFromPending(connection, txId, TxState.DELIVERED);
    }

    public boolean markRolledBack(Connection connection, UUID txId) throws SQLException {
        return transitionFromPending(connection, txId, TxState.ROLLED_BACK);
    }

    public Optional<TxRecord> findByTxId(Connection connection, UUID txId) throws SQLException {
        Objects.requireNonNull(connection, "connection must not be null");
        Objects.requireNonNull(txId, "txId must not be null");

        try (PreparedStatement stmt = connection.prepareStatement(GenerationFence.enabled(connection) ? V4_SELECT_BY_TX_ID_SQL : SELECT_BY_TX_ID_SQL)) {
            stmt.setString(1, txId.toString());
            try (ResultSet rs = stmt.executeQuery()) {
                return rs.next() ? Optional.of(mapRow(rs)) : Optional.empty();
            }
        }
    }

    // Provenance must also see claimed and pending rows. Do not filter on delivery status.
    List<TxRecord> instanceHistory(Connection c, UUID owner, UUID item) throws SQLException {
        try (var stmt=c.prepareStatement("""
                SELECT owner_generation_id, request_key, delivery_attempt, tx_id, owner_uuid, action,
                       payload_json, payload_hash, state, created_at, updated_at FROM item_tx_ledger
                WHERE owner_uuid=? AND owner_generation_id=ashen_expected(owner_uuid)
                  AND (instr(request_key,?)=1 OR instr(payload_json,?)>0) ORDER BY tx_id
                """)) {
            stmt.setString(1,owner.toString());
            stmt.setString(2,item + "/");
            stmt.setString(3,item.toString());
            var rows = new ArrayList<TxRecord>();
            try (var rs=stmt.executeQuery()) {
                while (rs.next()) rows.add(mapRow(rs));
            }
            return List.copyOf(rows);
        }
    }

    public List<TxRecord> findPendingByOwner(Connection connection, UUID ownerUuid) throws SQLException {
        return findByOwnerAndSql(connection, ownerUuid, GenerationFence.enabled(connection) ? V4_SELECT_PENDING_BY_OWNER_SQL : SELECT_PENDING_BY_OWNER_SQL);
    }

    public List<TxRecord> findDeliveredByOwner(Connection connection, UUID ownerUuid) throws SQLException {
        return findByOwnerAndSql(connection, ownerUuid, GenerationFence.enabled(connection) ? V4_SELECT_DELIVERED_BY_OWNER_SQL : SELECT_DELIVERED_BY_OWNER_SQL);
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

        try (PreparedStatement stmt = connection.prepareStatement(GenerationFence.enabled(connection) ? V4_UPDATE_STATE_SQL : UPDATE_STATE_SQL)) {
            stmt.setString(1, targetState.name());
            stmt.setLong(2, clock.millis());
            stmt.setString(3, txId.toString());
            return stmt.executeUpdate() == 1;
        }
    }

    /** A cycle is shared by every voter. Read history including earlier generations to prevent repeat votes. */
    public List<TxRecord> councilBallots(Connection c,String cycle)throws SQLException{
        if(!cycle.matches("[a-z0-9_-]{1,32}"))throw new IllegalArgumentException("Invalid cycle");
        var result=new ArrayList<TxRecord>();
        try(var q=c.prepareStatement("""
                SELECT owner_generation_id, request_key, delivery_attempt, tx_id, owner_uuid, action,
                       payload_json, payload_hash, state, created_at, updated_at FROM item_tx_ledger
                WHERE action=?
                """)){
            q.setString(1,"ETERNAL_VOTE_V1/"+cycle);
            try(var rows=q.executeQuery()){while(rows.next())result.add(mapRow(rows));}
        }
        return List.copyOf(result);
    }

    public List<TxRecord> endlessHistory(Connection c,UUID owner,String cycle)throws SQLException{
        if(!cycle.matches("[a-z0-9_-]{1,32}"))throw new IllegalArgumentException("Invalid cycle");
        var records=new ArrayList<TxRecord>();
        try(var q=c.prepareStatement("""
                SELECT owner_generation_id, request_key, delivery_attempt, tx_id, owner_uuid, action,
                       payload_json, payload_hash, state, created_at, updated_at FROM item_tx_ledger
                WHERE owner_uuid=? AND owner_generation_id=ashen_expected(owner_uuid) AND action=?
                """)){
            q.setString(1,owner.toString());
            q.setString(2,"ENDLESS_V1/"+cycle);
            try(var rows=q.executeQuery()){while(rows.next())records.add(mapRow(rows));}
        }
        return records;
    }
    /** Owner-local window, before collapsing the opening and closing entries of each lot. */
    public record HistoryPage<T>(List<T> entries, UUID before) {
        public HistoryPage { entries = List.copyOf(entries); }
    }

    /** At most 64 delivered headers plus one lookahead. Never read unrelated payloads. */
    private record Header(UUID id, String action) {}
    private List<Header> historyWindow(Connection c, UUID owner, UUID before) throws SQLException {
        long boundary = 0;
        if (before != null) {
            try (var anchor = c.prepareStatement("""
                    SELECT rowid FROM item_tx_ledger WHERE tx_id=? AND owner_uuid=?
                      AND owner_generation_id=ashen_expected(owner_uuid) AND state='DELIVERED'
                    """)) {
                anchor.setString(1, before.toString());
                anchor.setString(2, owner.toString());
                try (var rs = anchor.executeQuery()) {
                    if (!rs.next()) throw new SQLException("Unavailable history cursor");
                    boundary = rs.getLong(1);
                }
            }
        }
        var result = new ArrayList<Header>();
        String sql = "SELECT tx_id, action FROM item_tx_ledger INDEXED BY idx_item_tx_ledger_generation "
                + "WHERE owner_uuid=? AND owner_generation_id=ashen_expected(?) "
                + "AND state='DELIVERED' " + (before == null ? "" : "AND rowid<? ")
                + "ORDER BY rowid DESC LIMIT 65";
        try (var query = c.prepareStatement(sql)) {
            query.setString(1, owner.toString());
            query.setString(2, owner.toString());
            if (before != null) query.setLong(3, boundary);
            try (var rs = query.executeQuery()) {
                while (rs.next()) result.add(new Header(UUID.fromString(rs.getString(1)),rs.getString(2)));
            }
        }
        return result;
    }

    @FunctionalInterface
    public interface HistoryReader<T> {
        Optional<T> verify(TxRecord row) throws SQLException;
    }

    /** Advance on every examined header, including those filtered out by the reader. */
    public <T> HistoryPage<T> personalPage(Connection c, UUID owner, UUID before,
            java.util.Set<String> actions, HistoryReader<T> reader) throws SQLException {
        var headers = historyWindow(c, owner, before);
        List<T> entries = new ArrayList<>(5);
        UUID next = null;
        for (int i = 0; i < Math.min(64, headers.size()); i++) {
            Header header = headers.get(i);
            next = i + 1 < headers.size() ? header.id() : null;
            if (!actions.contains(header.action())) continue;
            var row = findByTxId(c, header.id()).orElseThrow(() -> new SQLException("Missing receipt"));
            if (!owner.equals(row.ownerUuid()) || !header.action().equals(row.action())
                    || row.state() != TxState.DELIVERED) throw new SQLException("Changed receipt");
            reader.verify(row).ifPresent(entries::add);
            if (entries.size() == 5) break;
        }
        return new HistoryPage<>(entries, next);
    }


    /** Read at most one window via the V3 owner/state index. Never scan all past kills to find a boss. */
    public List<TxRecord> recentHuntReceipts(Connection c,UUID owner)throws SQLException{
        return findByOwnerAndSql(c,owner,"""
                SELECT owner_generation_id, request_key, delivery_attempt, tx_id, owner_uuid, action,
                       payload_json, payload_hash, state, created_at, updated_at FROM (
                    SELECT rowid AS seq, * FROM item_tx_ledger
                    WHERE owner_uuid=? AND state='DELIVERED' ORDER BY rowid DESC LIMIT 64
                ) WHERE owner_generation_id=ashen_expected(owner_uuid) AND action='VALTHERA_MATERIALS_V1'
                ORDER BY seq DESC
                """);
    }
    /** Includes reserved attempts, which must never be treated as a fresh start. */
    public boolean hasUnsettledForge(Connection c,UUID owner)throws SQLException{
        try(var stmt=c.prepareStatement("""
                SELECT 1 FROM item_tx_ledger
                WHERE owner_uuid=? AND owner_generation_id=ashen_expected(owner_uuid)
                AND action IN ('CRAFT_T1','TIER_UPGRADE')
                AND (state='COMMITTED_PENDING_DELIVERY' OR delivery_attempt IS NOT NULL)
                LIMIT 1
                """)){
            stmt.setString(1,owner.toString());
            try(var rows=stmt.executeQuery()){return rows.next();}
        }
    }
    /** Quest evidence only. Do not load kill, trade or other unrelated payloads. */
    public List<TxRecord> deliveredForgeHistory(Connection c,UUID owner)throws SQLException{
        return findByOwnerAndSql(c,owner,"""
                SELECT owner_generation_id, request_key, delivery_attempt, tx_id, owner_uuid, action,
                       payload_json, payload_hash, state, created_at, updated_at FROM item_tx_ledger
                WHERE owner_uuid=? AND owner_generation_id=ashen_expected(owner_uuid)
                  AND delivery_attempt IS NULL AND state='DELIVERED' AND action IN ('CRAFT_T1','TIER_UPGRADE')
                ORDER BY created_at ASC
                """);
    }
    public List<TxRecord> reputationHistory(Connection c,UUID owner)throws SQLException{
        return findByOwnerAndSql(c,owner,"""
                SELECT owner_generation_id, request_key, delivery_attempt, tx_id, owner_uuid, action,
                       payload_json, payload_hash, state, created_at, updated_at FROM item_tx_ledger
                WHERE owner_uuid=? AND owner_generation_id=ashen_expected(owner_uuid) AND action='FACTION_REPUTATION_V1'
                """);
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
                rs.getLong("updated_at"),
                rs.getMetaData().getColumnCount()>8 ? rs.getLong("owner_generation_id") : 0,
                rs.getMetaData().getColumnCount()>8 ? rs.getString("request_key") : null,
                rs.getMetaData().getColumnCount()>8 ? rs.getString("delivery_attempt") : null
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

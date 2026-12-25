package com.ashenrealms.rpg.crafting;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.character.CharacterManager;
import com.ashenrealms.rpg.database.CharacterRepository;
import com.ashenrealms.rpg.database.DatabaseManager;
import com.ashenrealms.rpg.database.ItemInstanceRepository;
import com.ashenrealms.rpg.database.ItemTransactionLedger;
import com.ashenrealms.rpg.database.MaterialWalletRepository;
import com.ashenrealms.rpg.database.PityRepository;
import com.ashenrealms.rpg.items.EquipmentManager;
import com.ashenrealms.rpg.items.ItemInstance;
import com.ashenrealms.rpg.stats.StatManager;

import java.sql.Connection;
import java.sql.SQLException;
import java.time.Clock;
import java.util.ArrayList;
import java.util.List;
import java.util.Objects;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.Predicate;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Pure-Java atomic transaction coordinator for all Blacksmith & Crafting operations.
 *
 * <p>Guarantees:
 * <ul>
 *   <li>Per-player operation serialization (in-flight guard + single {@code ashen-db-worker} queue)</li>
 *   <li>Unique {@code tx_id} idempotency via {@link ItemTransactionLedger}</li>
 *   <li>Optimistic {@code revision} validation on {@link ItemInstance} mutations</li>
 *   <li>Atomic SQLite commit (Material + Stone + Gold + Pity + ItemInstance + Ledger)</li>
 *   <li>Post-commit {@link CharacterManager} Gold cache sync &amp; {@link EquipmentManager} sync</li>
 *   <li>Two-phase {@code COMMITTED_PENDING_DELIVERY -> DELIVERED} reconciliation for full-bag/disconnect/crash</li>
 * </ul>
 */
public final class TransactionCoordinator {

    public enum TxStatus {
        COMMITTED_DELIVERED,
        COMMITTED_PENDING_DELIVERY,
        IDEMPOTENT_REPLAY,
        REJECTED_IN_FLIGHT,
        REJECTED_VALIDATION,
        REJECTED_INSUFFICIENT_RESOURCES,
        REJECTED_REVISION_CONFLICT,
        ROLLED_BACK,
        DATABASE_ERROR
    }

    public enum TxCheckpoint {
        BEFORE_COMMIT,
        AFTER_COMMIT_BEFORE_DELIVERY,
        AFTER_DELIVERY_BEFORE_ACK,
        AFTER_ACK_BEFORE_SAVE
    }

    @FunctionalInterface
    public interface TxCheckpointListener {
        void onCheckpoint(TxCheckpoint checkpoint, UUID txId);
    }

    public enum DeliveryResult { NOT_GIVEN, VERIFIED, UNKNOWN }

    /** false guarantees no mutation and no outstanding callback. Ambiguity must throw. */
    @FunctionalInterface
    public interface DeliveryCallback {
        boolean tryDeliver(UUID ownerUuid, ItemTransactionLedger.TxRecord record);

        /** Optional recipient-specific check on the DB worker, before reservation and again before ACK. */
        default boolean accepts(ItemTransactionLedger.TxRecord record, ItemInstance item) { return true; }
    }

    public record WorkResult(
            String payloadJson,
            Long updatedGold,
            ItemInstance updatedItem
    ) {
    }

    @FunctionalInterface
    public interface TransactionalWork {
        WorkResult execute(Connection connection) throws SQLException;
    }

    public record TxOutcome(
            UUID txId,
            TxStatus status,
            String payloadJson,
            Long updatedGold,
            ItemInstance updatedItem,
            String message
    ) {
        public boolean isCommitted() {
            return status == TxStatus.COMMITTED_DELIVERED
                    || status == TxStatus.COMMITTED_PENDING_DELIVERY
                    || status == TxStatus.IDEMPOTENT_REPLAY;
        }
    }

    public static final class ValidationException extends RuntimeException {
        public ValidationException(String message) {
            super(message);
        }
    }

    public static final class InsufficientResourcesException extends RuntimeException {
        public InsufficientResourcesException(String message) {
            super(message);
        }
    }

    public static final class RevisionConflictException extends RuntimeException {
        public RevisionConflictException(String message) {
            super(message);
        }
    }

    private final DatabaseManager databaseManager;
    private final CharacterManager characterManager;
    private final CharacterRepository characterRepository;
    private final ItemInstanceRepository itemRepository;
    private final MaterialWalletRepository walletRepository;
    private final ItemTransactionLedger ledger;
    private final PityRepository pityRepository;
    private final EquipmentManager equipmentManager;
    private final StatManager statManager;
    private final Clock clock;
    private final Set<UUID> inFlightPlayers = ConcurrentHashMap.newKeySet();
    private volatile TxCheckpointListener checkpointListener = (cp, txId) -> {};

    public TransactionCoordinator(
            DatabaseManager databaseManager,
            CharacterManager characterManager,
            CharacterRepository characterRepository,
            ItemInstanceRepository itemRepository,
            MaterialWalletRepository walletRepository,
            ItemTransactionLedger ledger,
            PityRepository pityRepository,
            EquipmentManager equipmentManager,
            StatManager statManager,
            Clock clock
    ) {
        this.databaseManager = Objects.requireNonNull(databaseManager, "databaseManager must not be null");
        this.characterManager = characterManager;
        this.characterRepository = Objects.requireNonNull(characterRepository, "characterRepository must not be null");
        this.itemRepository = Objects.requireNonNull(itemRepository, "itemRepository must not be null");
        this.walletRepository = Objects.requireNonNull(walletRepository, "walletRepository must not be null");
        this.ledger = Objects.requireNonNull(ledger, "ledger must not be null");
        this.pityRepository = Objects.requireNonNull(pityRepository, "pityRepository must not be null");
        this.equipmentManager = equipmentManager;
        this.statManager = statManager;
        this.clock = Objects.requireNonNull(clock, "clock must not be null");
    }

    public void setCheckpointListenerForTest(TxCheckpointListener listener) {
        this.checkpointListener = listener != null ? listener : (cp, txId) -> {};
    }

    public CharacterRepository characterRepository() {
        return characterRepository;
    }

    public ItemInstanceRepository itemRepository() {
        return itemRepository;
    }

    public MaterialWalletRepository walletRepository() {
        return walletRepository;
    }

    public ItemTransactionLedger ledger() {
        return ledger;
    }

    public PityRepository pityRepository() {
        return pityRepository;
    }

    public Clock clock() {
        return clock;
    }

    /** One object per admission. The very same object travels with its completion. */
    public record Operation(UUID owner, long generation, long epoch, UUID tx) {}

    public interface WeaponMutation {
        void begin(Operation op, String action, String request);
        void finish(Operation op, TxOutcome result, Throwable error);
    }
    private volatile WeaponMutation mutation;
    public void bindWeaponMutation(WeaponMutation listener) {
        mutation = Objects.requireNonNull(listener);
    }

    public boolean isPlayerBusy(UUID ownerUuid) {
        return ownerUuid != null && inFlightPlayers.contains(ownerUuid);
    }

    /**
     * Executes an atomic crafting/enhancement transaction asynchronously on {@code ashen-db-worker}.
     */
    public CompletableFuture<TxOutcome> executeAsync(
            UUID txId,
            UUID ownerUuid,
            String action,
            TransactionalWork work,
            DeliveryCallback deliveryCallback
    ) {
        return executeAsync(txId,ownerUuid,action,action,work,deliveryCallback);
    }

    public CompletableFuture<TxOutcome> executeAsync(UUID txId, UUID ownerUuid, String action, String requestKey,
            TransactionalWork work, DeliveryCallback deliveryCallback) {
        Objects.requireNonNull(txId, "txId must not be null");
        Objects.requireNonNull(ownerUuid, "ownerUuid must not be null");
        if (action == null || action.isBlank()) {
            throw new IllegalArgumentException("action must not be blank");
        }
        Objects.requireNonNull(work, "work must not be null");

        if (com.ashenrealms.rpg.database.DeathDurability.ACTION.equals(action))
            throw new IllegalArgumentException("Death receipts never use delivery");
        if (!inFlightPlayers.add(ownerUuid)) {
            return CompletableFuture.completedFuture(new TxOutcome(
                    txId,
                    TxStatus.REJECTED_IN_FLIGHT,
                    null,
                    null,
                    null,
                    "Another blacksmith transaction is already in progress for this player"
            ));
        }

        long life=databaseManager.generation(ownerUuid);
        long epoch=characterManager==null ? 0 : characterManager.sessions().currentEpoch(ownerUuid);
        WeaponMutation guard = com.ashenrealms.rpg.items.WeaponCustody.MUTATIONS.contains(action)
                ? mutation : null;
        Operation op = guard == null ? null : new Operation(ownerUuid,life,epoch,txId);
        if (guard != null) {
            try {
                guard.begin(op, action, requestKey);
            } catch (RuntimeException invalid) {
                inFlightPlayers.remove(ownerUuid);
                return CompletableFuture.completedFuture(new TxOutcome(txId, TxStatus.REJECTED_VALIDATION,
                        null, null, null, invalid.getMessage()));
            }
        }
        return databaseManager.forGeneration(ownerUuid,life, conn -> {
            if (databaseManager.usesIdentity() && (life<=0 || (characterManager!=null &&
                    characterManager.sessions().currentEpoch(ownerUuid)!=epoch)))
                throw new SQLException("Retired transaction owner");
            return executeOnConnection(conn, txId, ownerUuid, action, requestKey, work, deliveryCallback,epoch);
        })
                .whenComplete((res, err) -> {
                    inFlightPlayers.remove(ownerUuid);
                    if (guard != null) guard.finish(op, res, err);
                });
    }

    private TxOutcome executeOnConnection(
            Connection conn,
            UUID txId,
            UUID ownerUuid,
            String action,
            String requestKey,
            TransactionalWork work,
            DeliveryCallback deliveryCallback,long acceptedEpoch
    ) {
        try {
            Optional<ItemTransactionLedger.TxRecord> existingOpt = ledger.findByTxId(conn, txId);
            if (existingOpt.isPresent()) {
                ItemTransactionLedger.TxRecord existing = existingOpt.get();
                if (!existing.ownerUuid().equals(ownerUuid) || !existing.action().equals(action)
                        || (databaseManager.usesIdentity() && (!existing.intact()
                        || existing.generation()!=databaseManager.generation(ownerUuid)
                        || !Objects.equals(requestKey,existing.requestKey())))) {
                    return new TxOutcome(txId, TxStatus.REJECTED_VALIDATION, null, null, null,
                            "Transaction ID mismatch for tx_id=" + txId);
                }
                if (existing.state() == ItemTransactionLedger.TxState.DELIVERED) {
                    return new TxOutcome(txId, TxStatus.IDEMPOTENT_REPLAY, existing.payloadJson(), null, null,
                            "Already delivered");
                }
                if (existing.state() == ItemTransactionLedger.TxState.ROLLED_BACK) {
                    return new TxOutcome(txId, TxStatus.ROLLED_BACK, existing.payloadJson(), null, null,
                            "Transaction was rolled back");
                }
                boolean delivered = databaseManager.usesIdentity()
                        ? deliverScoped(conn,existing,deliveryCallback)
                        : deliveryCallback == null || deliveryCallback.tryDeliver(ownerUuid, existing);
                if (delivered && !databaseManager.usesIdentity()) {
                    ledger.markDelivered(conn, txId);
                }
                return new TxOutcome(txId, TxStatus.IDEMPOTENT_REPLAY, existing.payloadJson(), null, null,
                        delivered ? "Pending delivery completed" : "Still pending delivery");
            }

            WorkResult result;
            boolean previousAutoCommit = conn.getAutoCommit();
            boolean committing = false;
            conn.setAutoCommit(false);
            try {
                result = work.execute(conn);
                ledger.recordPendingDelivery(conn, txId, ownerUuid, action, result.payloadJson(),requestKey);
                checkpointListener.onCheckpoint(TxCheckpoint.BEFORE_COMMIT, txId);
                committing = true;
                conn.commit();
            } catch (ValidationException ex) {
                rollbackQuietly(conn, ex);
                return new TxOutcome(txId, TxStatus.REJECTED_VALIDATION, null, null, null, ex.getMessage());
            } catch (InsufficientResourcesException ex) {
                rollbackQuietly(conn, ex);
                return new TxOutcome(txId, TxStatus.REJECTED_INSUFFICIENT_RESOURCES, null, null, null, ex.getMessage());
            } catch (RevisionConflictException ex) {
                rollbackQuietly(conn, ex);
                return new TxOutcome(txId, TxStatus.REJECTED_REVISION_CONFLICT, null, null, null, ex.getMessage());
            } catch (SQLException | RuntimeException ex) {
                rollbackQuietly(conn, ex);
                if (mutation != null && (committing || ex.getSuppressed().length > 0)) {
                    databaseManager.freezeForReconciliation();
                    return new TxOutcome(txId, TxStatus.DATABASE_ERROR, null, null, null, "Uncertain commit or rollback");
                }
                return new TxOutcome(txId, TxStatus.ROLLED_BACK, null, null, null, ex.getMessage());
            } finally {
                if (mutation == null || !databaseManager.requiresReconciliation())
                    conn.setAutoCommit(previousAutoCommit);
            }

            // Post-commit in-memory sync on ashen-db-worker so batch shutdown never overwrites Gold/Equipment
            boolean sameSession = !databaseManager.usesIdentity() || characterManager==null ||
                    characterManager.sessions().currentEpoch(ownerUuid)==acceptedEpoch;
            if (sameSession && result.updatedGold() != null && characterManager != null) {
                characterManager.syncCachedGold(ownerUuid, result.updatedGold(), clock.millis());
            }
            if (sameSession && result.updatedItem() != null && equipmentManager != null
                    && (mutation == null || !com.ashenrealms.rpg.items.WeaponCustody.MUTATIONS.contains(action))) {
                equipmentManager.syncUpdatedItemInLoadout(ownerUuid, result.updatedItem());
                if (statManager != null && characterManager != null) {
                    Optional<CharacterData> cached = characterManager.getCached(ownerUuid);
                    if (cached.isPresent()) {
                        long epoch = characterManager.sessions().currentEpoch(ownerUuid);
                        if (epoch > 0 && (!databaseManager.usesIdentity() || epoch==acceptedEpoch)) {
                            statManager.recalculate(cached.get().copy(), epoch);
                        }
                    }
                }
            }

            checkpointListener.onCheckpoint(TxCheckpoint.AFTER_COMMIT_BEFORE_DELIVERY, txId);

            ItemTransactionLedger.TxRecord committedRecord = ledger.findByTxId(conn, txId).orElse(null);
            boolean delivered = databaseManager.usesIdentity()
                    ? sameSession && deliverScoped(conn,committedRecord,deliveryCallback)
                    : deliveryCallback == null || (committedRecord != null && deliveryCallback.tryDeliver(ownerUuid, committedRecord));
            if (delivered) {
                if (!databaseManager.usesIdentity()) {
                    checkpointListener.onCheckpoint(TxCheckpoint.AFTER_DELIVERY_BEFORE_ACK, txId);
                    ledger.markDelivered(conn, txId);
                }
                checkpointListener.onCheckpoint(TxCheckpoint.AFTER_ACK_BEFORE_SAVE, txId);
                return new TxOutcome(txId, TxStatus.COMMITTED_DELIVERED, result.payloadJson(),
                        result.updatedGold(), result.updatedItem(), "Committed and delivered");
            }
            return new TxOutcome(txId, TxStatus.COMMITTED_PENDING_DELIVERY, result.payloadJson(),
                    result.updatedGold(), result.updatedItem(), "Committed; delivery pending");
        } catch (SQLException ex) {
            return new TxOutcome(txId, TxStatus.DATABASE_ERROR, null, null, null, ex.getMessage());
        }
    }

    private static final Pattern INSTANCE_ID_JSON_PATTERN =
            Pattern.compile("\"instanceId\"\\s*:\\s*\"([0-9a-fA-F\\-]{36})\"");

    /**
     * Reconciles all {@code COMMITTED_PENDING_DELIVERY} transactions for {@code ownerUuid} on login or restart.
     */
    public CompletableFuture<List<UUID>> reconcilePendingDeliveries(UUID ownerUuid, DeliveryCallback callback) {
        return reconcilePendingDeliveries(ownerUuid, null, callback);
    }

    /**
     * Reconciles {@code COMMITTED_PENDING_DELIVERY} transactions and, when {@code inventoryHasInstance} is provided,
     * also reconciles {@code DELIVERED} item-grant transactions whose owned unequipped {@code ItemInstance} is missing
     * from the player's restored inventory snapshot (CR-01: crash after ACK before player-save).
     */
    public CompletableFuture<List<UUID>> reconcilePendingDeliveries(
            UUID ownerUuid,
            Predicate<UUID> inventoryHasInstance,
            DeliveryCallback callback
    ) {
        Objects.requireNonNull(ownerUuid, "ownerUuid must not be null");
        Objects.requireNonNull(callback, "callback must not be null");
        long life=databaseManager.generation(ownerUuid);
        long epoch=characterManager==null ? 0 : characterManager.sessions().currentEpoch(ownerUuid);
        return databaseManager.forGeneration(ownerUuid,life,conn -> {
            List<ItemTransactionLedger.TxRecord> pending = ledger.findPendingByOwner(conn, ownerUuid);
            List<UUID> deliveredTxIds = new ArrayList<>();
            for (ItemTransactionLedger.TxRecord record : pending) {
                if (databaseManager.usesIdentity()) {
                    if (characterManager!=null && epoch!=characterManager.sessions().currentEpoch(ownerUuid)) break;
                    if (deliverScoped(conn,record,callback)) deliveredTxIds.add(record.txId());
                } else if (callback.tryDeliver(ownerUuid, record)) {
                    ledger.markDelivered(conn, record.txId());
                    deliveredTxIds.add(record.txId());
                }
            }
            if (!databaseManager.usesIdentity() && inventoryHasInstance != null) {
                for (ItemTransactionLedger.TxRecord record : ledger.findDeliveredByOwner(conn, ownerUuid)) {
                    if (deliveredTxIds.contains(record.txId())) {
                        continue;
                    }
                    UUID instanceId = extractInstanceId(record.payloadJson());
                    if (instanceId == null || inventoryHasInstance.test(instanceId)) {
                        continue;
                    }
                    Optional<ItemInstance> owned = itemRepository.findById(conn, instanceId);
                    if (owned.isEmpty() || !owned.get().isOwnedBy(ownerUuid)) {
                        continue;
                    }
                    boolean equipped = equipmentManager != null
                            && equipmentManager.getLoadout(ownerUuid).equippedItems().stream()
                            .anyMatch(item -> item.instanceId().equals(instanceId));
                    if (!equipped && callback.tryDeliver(ownerUuid, record)) {
                        deliveredTxIds.add(record.txId());
                    }
                }
            }
            return List.copyOf(deliveredTxIds);
        });
    }

    private boolean deliverScoped(Connection c, ItemTransactionLedger.TxRecord record,
                                  DeliveryCallback callback) throws SQLException {
        if (record==null || record.generation()<=0 || record.attempt()!=null || !record.intact()
                || record.generation()!=databaseManager.generation(record.ownerUuid())) return false;
        if (record.state()!=ItemTransactionLedger.TxState.COMMITTED_PENDING_DELIVERY) return false;
        if (!DualMaterialCraftingEngine.ACTION_CRAFT_T1.equals(record.action()))
            return switch (record.action()) {
                case "TIER_UPGRADE","STONE_FUSION","UNLOCK_SOCKET","INFUSE_RUNE",
                     "REPAIR_BROKEN_SOCKET","EQUIP_REPAIR" -> ledger.markDelivered(c,record.txId());
                default -> false;
            };
        UUID id = extractInstanceId(record.payloadJson());
        if (id==null || callback==null || !eligible(c,record,id,callback)) return false;
        String claim = UUID.randomUUID().toString();
        if (!ledger.attempt(c,record,null,claim,false)) return false;
        // Claim persists even if the callback throws or resumes after the wait timed out.
        var claimed=ledger.findByTxId(c,record.txId()).orElseThrow();
        if (!claim.equals(claimed.attempt())) throw new SQLException("Claim lost");
        boolean delivered = callback.tryDeliver(record.ownerUuid(),claimed);
        if (delivered) checkpointListener.onCheckpoint(TxCheckpoint.AFTER_DELIVERY_BEFORE_ACK,record.txId());
        if (!eligible(c,record,id,callback)) throw new SQLException("Instance changed during delivery");
        if (!ledger.attempt(c,record,claim,null,delivered)) throw new SQLException("Lost delivery claim");
        return delivered;
    }

    private boolean eligible(Connection c,ItemTransactionLedger.TxRecord tx,UUID id,
                             DeliveryCallback callback) throws SQLException {
        var item=itemRepository.findById(c,id).orElse(null);
        if (item==null || !item.isOwnedBy(tx.ownerUuid()) || item.generation()!=tx.generation()
                || item.revision()!=0 || !"T1".equals(item.tier().name())
                || com.ashenrealms.rpg.database.GenerationFence.state(c,tx.ownerUuid())!=tx.generation()) return false;
        if (!callback.accepts(tx,item)) return false;
        String payload=tx.payloadJson();
        if (!payload.contains("\"templateId\":\""+item.templateId()+"\"")
                || payload.indexOf("\"templateId\"")!=payload.lastIndexOf("\"templateId\"")
                || payload.indexOf("\"instanceId\"")!=payload.lastIndexOf("\"instanceId\"")) return false;
        try (var q=c.prepareStatement("""
                SELECT NOT EXISTS(SELECT 1 FROM player_equipment WHERE instance_id=?)
                   AND NOT EXISTS(SELECT 1 FROM auction_listings WHERE item_instance_id=?)
                """)) {
            q.setString(1,id.toString());
            q.setString(2,id.toString());
            try (var r=q.executeQuery()) { return r.next() && r.getBoolean(1); }
        }
    }

    private static UUID extractInstanceId(String payloadJson) {
        if (payloadJson == null || payloadJson.isBlank()) {
            return null;
        }
        Matcher m = INSTANCE_ID_JSON_PATTERN.matcher(payloadJson);
        if (!m.find()) {
            return null;
        }
        try {
            return UUID.fromString(m.group(1));
        } catch (IllegalArgumentException ex) {
            return null;
        }
    }

    private void rollbackQuietly(Connection conn, Throwable cause) {
        try {
            conn.rollback();
        } catch (SQLException rollbackEx) {
            if (mutation != null) databaseManager.freezeForReconciliation();
            cause.addSuppressed(rollbackEx);
        }
    }
}

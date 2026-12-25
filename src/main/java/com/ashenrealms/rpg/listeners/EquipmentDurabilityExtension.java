package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.database.DatabaseManager;
import com.ashenrealms.rpg.database.DurabilityDeathLedger;
import com.ashenrealms.rpg.database.EquipmentRepository;
import com.ashenrealms.rpg.database.ItemInstanceRepository;
import com.ashenrealms.rpg.items.EquipmentLoadout;
import com.ashenrealms.rpg.items.EquipmentManager;
import com.ashenrealms.rpg.items.EquipmentSlot;
import com.ashenrealms.rpg.items.ItemInstance;

import java.sql.Connection;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.Collection;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.ToLongFunction;
import java.util.logging.Level;
import java.util.logging.Logger;

/**
 * {@link PaperCombat.Extensions} implementation that captures equipped item IDs at death claim
 * and atomically decrements durability + records the death token in {@link DurabilityDeathLedger}
 * so relog, restart, crash, or recovery never double-applies the same {@code deathId}.
 */
public final class EquipmentDurabilityExtension implements PaperCombat.Extensions {

    public static final int DEFAULT_DURABILITY_LOSS_PER_DEATH = 10;
    public static final long DEFAULT_DB_TIMEOUT_MS = 2_000L;

    private record DeathSnapshot(long deathId, List<UUID> itemIds, long generation) {}

    private java.util.function.Consumer<SessionKey> beforeWrite = ignored -> {};
    public void beforeWrite(java.util.function.Consumer<SessionKey> guard) {
        beforeWrite = Objects.requireNonNull(guard);
    }

    private final DatabaseManager databaseManager;
    private final EquipmentManager equipmentManager;
    private final ItemInstanceRepository itemRepository;
    private final EquipmentRepository equipmentRepository;
    private final DurabilityDeathLedger deathLedger;
    private final ToLongFunction<SessionKey> deathIdLookup;
    private final int durabilityLossPerDeath;
    private final Logger logger;
    private final Map<SessionKey, DeathSnapshot> capturedAtClaim = new ConcurrentHashMap<>();

    public EquipmentDurabilityExtension(
            DatabaseManager databaseManager,
            EquipmentManager equipmentManager,
            ItemInstanceRepository itemRepository,
            EquipmentRepository equipmentRepository,
            DurabilityDeathLedger deathLedger,
            ToLongFunction<SessionKey> deathIdLookup,
            int durabilityLossPerDeath,
            Logger logger
    ) {
        this.databaseManager = Objects.requireNonNull(databaseManager, "databaseManager must not be null");
        this.equipmentManager = Objects.requireNonNull(equipmentManager, "equipmentManager must not be null");
        this.itemRepository = Objects.requireNonNull(itemRepository, "itemRepository must not be null");
        this.equipmentRepository = Objects.requireNonNull(equipmentRepository, "equipmentRepository must not be null");
        this.deathLedger = Objects.requireNonNull(deathLedger, "deathLedger must not be null");
        this.deathIdLookup = Objects.requireNonNull(deathIdLookup, "deathIdLookup must not be null");
        if (durabilityLossPerDeath < 1) {
            throw new IllegalArgumentException("durabilityLossPerDeath must be >= 1, got: " + durabilityLossPerDeath);
        }
        this.durabilityLossPerDeath = durabilityLossPerDeath;
        this.logger = Objects.requireNonNull(logger, "logger must not be null");
    }

    public AutoCloseable register(PaperCombat.Contributions contributions) {
        Objects.requireNonNull(contributions, "contributions must not be null");
        return contributions.register(this);
    }

    /**
     * Captures the player's currently equipped item IDs at death claim time, before respawn/recovery.
     */
    public void captureAtDeathClaim(SessionKey key) {
        if (databaseManager.usesIdentity()) return; // legacy adapter only
        Objects.requireNonNull(key, "key must not be null");
        long deathId = deathIdLookup.applyAsLong(key);
        if (deathId <= 0L) {
            return;
        }
        EquipmentLoadout loadout = equipmentManager.getLoadout(key.uuid());
        List<UUID> ids = loadout.equippedItems().stream()
                .map(ItemInstance::instanceId)
                .toList();
        capturedAtClaim.put(key, new DeathSnapshot(deathId, ids,databaseManager.generation(key.uuid())));
    }

    @Override
    public void durability(SessionKey player) {
        // V4 uses the confirmed death event and the DB worker, never the restore hook.
        if (databaseManager.usesIdentity()) return;
        if (player == null) {
            return;
        }
        long deathId = deathIdLookup.applyAsLong(player);
        if (deathId <= 0L) {
            return;
        }

        DeathSnapshot snapshot = capturedAtClaim.get(player);
        List<UUID> capturedIds = (snapshot != null && snapshot.deathId() == deathId)
                ? snapshot.itemIds()
                : null;


        try {
            // A death receipt has no instance/revision tuple. Revoke first, never infer a PDC transition.
            beforeWrite.accept(player);
            List<ItemInstance> updatedItems = databaseManager.executeSyncWithTimeout(
                    conn -> {
                        try (var scope=com.ashenrealms.rpg.database.GenerationFence.bind(conn,player.uuid(),
                                snapshot==null ? 0 : snapshot.generation())) {
                            return applyDurabilityInTransaction(conn,player.uuid(),deathId,capturedIds);
                        }
                    },
                    DEFAULT_DB_TIMEOUT_MS
            );
            for (ItemInstance updated : updatedItems) {
                equipmentManager.syncUpdatedItemInLoadout(player.uuid(), updated);
            }
            if (snapshot != null && snapshot.deathId() == deathId) {
                capturedAtClaim.remove(player, snapshot);
            }
        } catch (SQLException ex) {
            logger.log(Level.SEVERE, "Failed to apply durable death durability loss for " + player.uuid()
                    + " deathId=" + deathId, ex);
        }
    }

    private List<ItemInstance> applyDurabilityInTransaction(
            Connection conn,
            UUID ownerUuid,
            long deathId,
            List<UUID> capturedIds
    ) throws SQLException {
        boolean previousAutoCommit = conn.getAutoCommit();
        conn.setAutoCommit(false);
        try {
            if (!deathLedger.tryClaimDeathId(conn, ownerUuid, deathId)) {
                conn.rollback();
                return List.of();
            }

            Collection<UUID> targetIds = capturedIds;
            if (targetIds == null) {
                EquipmentLoadout inMemory = equipmentManager.getLoadout(ownerUuid);
                if (!inMemory.isEmpty()) {
                    targetIds = inMemory.equippedItems().stream().map(ItemInstance::instanceId).toList();
                } else {
                    Map<EquipmentSlot, UUID> persisted = equipmentRepository.findEquippedByOwner(conn, ownerUuid);
                    targetIds = persisted.values();
                }
            }

            List<ItemInstance> updated = new ArrayList<>();
            for (UUID instanceId : targetIds) {
                ItemInstance current = itemRepository.findById(conn, instanceId).orElse(null);
                if (current == null || !current.isOwnedBy(ownerUuid) || current.isBroken()) {
                    continue;
                }
                ItemInstance damaged = current
                        .withDurability(current.durability().withDamage(durabilityLossPerDeath))
                        .withNextRevision();
                if (itemRepository.updateWithRevision(conn, damaged, current.revision())) {
                    updated.add(damaged);
                }
            }

            conn.commit();
            return List.copyOf(updated);
        } catch (SQLException | RuntimeException ex) {
            try {
                conn.rollback();
            } catch (SQLException suppressed) {
                ex.addSuppressed(suppressed);
            }
            throw ex;
        } finally {
            conn.setAutoCommit(previousAutoCommit);
        }
    }
}

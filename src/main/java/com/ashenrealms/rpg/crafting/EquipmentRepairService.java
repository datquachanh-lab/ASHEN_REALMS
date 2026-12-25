package com.ashenrealms.rpg.crafting;

import com.ashenrealms.rpg.items.ItemInstance;

import java.util.Objects;
import java.util.Optional;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;

/**
 * Pure-Java Equipment Repair Service restoring durability {@code 0..max} with Gold cost.
 */
public final class EquipmentRepairService {

    public static final String ACTION_REPAIR = "EQUIP_REPAIR";

    private final TransactionCoordinator coordinator;
    private final EnhancementConfig enhancementConfig;

    public EquipmentRepairService(
            TransactionCoordinator coordinator,
            EnhancementConfig enhancementConfig
    ) {
        this.coordinator = Objects.requireNonNull(coordinator, "coordinator must not be null");
        this.enhancementConfig = Objects.requireNonNull(enhancementConfig, "enhancementConfig must not be null");
    }

    public CompletableFuture<TransactionCoordinator.TxOutcome> repair(
            UUID txId,
            UUID ownerUuid,
            UUID instanceId,
            int expectedRevision
    ) {
        Objects.requireNonNull(txId, "txId must not be null");
        Objects.requireNonNull(ownerUuid, "ownerUuid must not be null");
        Objects.requireNonNull(instanceId, "instanceId must not be null");

        return coordinator.executeAsync(txId, ownerUuid, ACTION_REPAIR, instanceId + "/" + expectedRevision, conn -> {
            ItemInstance item = coordinator.itemRepository().findById(conn, instanceId)
                    .orElseThrow(() -> new TransactionCoordinator.ValidationException(
                            "Item instance not found: " + instanceId));
            if (!item.isOwnedBy(ownerUuid)) {
                throw new TransactionCoordinator.ValidationException(
                        "Ownership mismatch for item " + instanceId);
            }
            if (item.revision() != expectedRevision) {
                throw new TransactionCoordinator.RevisionConflictException(
                        "Stale item revision: expected " + expectedRevision + ", actual " + item.revision());
            }
            if (item.durability().isFull()) {
                throw new TransactionCoordinator.ValidationException(
                        "Item durability is already full");
            }

            int missing = item.durability().max() - item.durability().current();
            long goldCost = enhancementConfig.getRepair().calculateCost(missing);
            long now = coordinator.clock().millis();
            Optional<Long> newGold = coordinator.characterRepository().debitGold(
                    conn, ownerUuid, goldCost, now);
            if (newGold.isEmpty()) {
                throw new TransactionCoordinator.InsufficientResourcesException(
                        "Insufficient Gold for repair (need " + goldCost + ")");
            }

            ItemInstance repaired = item.withDurability(item.durability().repairedFull()).withNextRevision();
            if (!coordinator.itemRepository().updateWithRevision(conn, repaired, expectedRevision)) {
                throw new TransactionCoordinator.RevisionConflictException(
                        "Concurrent modification repairing item " + instanceId);
            }

            String payload = "{\"instanceId\":\"" + instanceId
                    + "\",\"restored\":" + missing
                    + ",\"goldCost\":" + goldCost
                    + ",\"revision\":" + repaired.revision() + "}";
            return new TransactionCoordinator.WorkResult(payload, newGold.get(), repaired);
        }, null);
    }
}

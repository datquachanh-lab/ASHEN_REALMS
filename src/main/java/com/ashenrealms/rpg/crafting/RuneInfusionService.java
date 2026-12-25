package com.ashenrealms.rpg.crafting;

import com.ashenrealms.rpg.items.ItemInstance;
import com.ashenrealms.rpg.items.ItemRegistry;
import com.ashenrealms.rpg.items.ItemTemplate;
import com.ashenrealms.rpg.items.SocketState;

import java.util.Objects;
import java.util.Optional;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;
import java.util.function.DoubleSupplier;

/**
 * Pure-Java Rune &amp; Socket Service: socket unlock, rune infusion (6 runes),
 * Broken Socket handling on failure, and Broken Socket repair.
 */
public final class RuneInfusionService {

    public static final String ACTION_UNLOCK_SOCKET = "UNLOCK_SOCKET";
    public static final String ACTION_INFUSE_RUNE = "INFUSE_RUNE";
    public static final String ACTION_REPAIR_BROKEN_SOCKET = "REPAIR_BROKEN_SOCKET";

    private final TransactionCoordinator coordinator;
    private final ItemRegistry itemRegistry;
    private final EnhancementConfig enhancementConfig;
    private final DoubleSupplier rng;

    public RuneInfusionService(
            TransactionCoordinator coordinator,
            ItemRegistry itemRegistry,
            EnhancementConfig enhancementConfig,
            DoubleSupplier rng
    ) {
        this.coordinator = Objects.requireNonNull(coordinator, "coordinator must not be null");
        this.itemRegistry = Objects.requireNonNull(itemRegistry, "itemRegistry must not be null");
        this.enhancementConfig = Objects.requireNonNull(enhancementConfig, "enhancementConfig must not be null");
        this.rng = Objects.requireNonNull(rng, "rng must not be null");
    }

    public CompletableFuture<TransactionCoordinator.TxOutcome> unlockSocket(
            UUID txId,
            UUID ownerUuid,
            UUID instanceId,
            int expectedRevision
    ) {
        Objects.requireNonNull(txId, "txId must not be null");
        Objects.requireNonNull(ownerUuid, "ownerUuid must not be null");
        Objects.requireNonNull(instanceId, "instanceId must not be null");

        return coordinator.executeAsync(txId, ownerUuid, ACTION_UNLOCK_SOCKET, instanceId + "/" + expectedRevision, conn -> {
            ItemInstance item = requireOwnedItem(conn, ownerUuid, instanceId, expectedRevision);
            ItemTemplate template = itemRegistry.requireTemplate(item.templateId());
            SocketState sockets = item.sockets();
            if (sockets.unlockedSockets() + sockets.brokenSockets() >= template.maxSockets()) {
                throw new TransactionCoordinator.ValidationException(
                        "Maximum sockets (" + template.maxSockets() + ") already reached");
            }

            long cost = enhancementConfig.getRuneInfusion().unlockSocketGoldCost();
            long now = coordinator.clock().millis();
            Optional<Long> newGold = coordinator.characterRepository().debitGold(conn, ownerUuid, cost, now);
            if (newGold.isEmpty()) {
                throw new TransactionCoordinator.InsufficientResourcesException(
                        "Insufficient Gold to unlock socket (need " + cost + ")");
            }

            ItemInstance updated = item.withSockets(sockets.withUnlockedSocket()).withNextRevision();
            if (!coordinator.itemRepository().updateWithRevision(conn, updated, expectedRevision)) {
                throw new TransactionCoordinator.RevisionConflictException(
                        "Concurrent modification unlocking socket on " + instanceId);
            }

            String payload = "{\"instanceId\":\"" + instanceId
                    + "\",\"unlockedSockets\":" + updated.sockets().unlockedSockets()
                    + ",\"revision\":" + updated.revision() + "}";
            return new TransactionCoordinator.WorkResult(payload, newGold.get(), updated);
        }, null);
    }

    public CompletableFuture<TransactionCoordinator.TxOutcome> infuseRune(
            UUID txId,
            UUID ownerUuid,
            UUID instanceId,
            int expectedRevision,
            String runeId
    ) {
        Objects.requireNonNull(txId, "txId must not be null");
        Objects.requireNonNull(ownerUuid, "ownerUuid must not be null");
        Objects.requireNonNull(instanceId, "instanceId must not be null");
        if (runeId == null || runeId.isBlank() || itemRegistry.findRune(runeId).isEmpty()) {
            return CompletableFuture.completedFuture(new TransactionCoordinator.TxOutcome(
                    txId,
                    TransactionCoordinator.TxStatus.REJECTED_VALIDATION,
                    null,
                    null,
                    null,
                    "Unknown rune id: " + runeId
            ));
        }

        return coordinator.executeAsync(txId, ownerUuid, ACTION_INFUSE_RUNE, instanceId + "/" + expectedRevision + "/" + runeId, conn -> {
            ItemInstance item = requireOwnedItem(conn, ownerUuid, instanceId, expectedRevision);
            SocketState sockets = item.sockets();
            if (sockets.freeSockets() <= 0) {
                throw new TransactionCoordinator.ValidationException("No free unlocked sockets available");
            }

            EnhancementConfig.RuneInfusionRule rule = enhancementConfig.getRuneInfusion();
            long now = coordinator.clock().millis();
            Optional<Long> newGold = coordinator.characterRepository().debitGold(
                    conn, ownerUuid, rule.infusionGoldCost(), now);
            if (newGold.isEmpty()) {
                throw new TransactionCoordinator.InsufficientResourcesException(
                        "Insufficient Gold for rune infusion (need " + rule.infusionGoldCost() + ")");
            }

            boolean succeeded = rng.getAsDouble() < rule.infusionSuccessRate();
            SocketState nextSockets;
            if (succeeded) {
                nextSockets = sockets.withSocketedRune(runeId);
            } else if (rule.brokenSocketOnFail()) {
                nextSockets = new SocketState(
                        sockets.unlockedSockets() - 1,
                        sockets.brokenSockets() + 1,
                        sockets.socketedRunes()
                );
            } else {
                nextSockets = sockets;
            }

            ItemInstance updated = item.withSockets(nextSockets).withNextRevision();
            if (!coordinator.itemRepository().updateWithRevision(conn, updated, expectedRevision)) {
                throw new TransactionCoordinator.RevisionConflictException(
                        "Concurrent modification infusing rune on " + instanceId);
            }

            String payload = "{\"instanceId\":\"" + instanceId
                    + "\",\"runeId\":\"" + runeId
                    + "\",\"succeeded\":" + succeeded
                    + ",\"brokenSockets\":" + updated.sockets().brokenSockets()
                    + ",\"revision\":" + updated.revision() + "}";
            return new TransactionCoordinator.WorkResult(payload, newGold.get(), updated);
        }, null);
    }

    public CompletableFuture<TransactionCoordinator.TxOutcome> repairBrokenSocket(
            UUID txId,
            UUID ownerUuid,
            UUID instanceId,
            int expectedRevision
    ) {
        Objects.requireNonNull(txId, "txId must not be null");
        Objects.requireNonNull(ownerUuid, "ownerUuid must not be null");
        Objects.requireNonNull(instanceId, "instanceId must not be null");

        return coordinator.executeAsync(txId, ownerUuid, ACTION_REPAIR_BROKEN_SOCKET, instanceId + "/" + expectedRevision, conn -> {
            ItemInstance item = requireOwnedItem(conn, ownerUuid, instanceId, expectedRevision);
            SocketState sockets = item.sockets();
            if (sockets.brokenSockets() <= 0) {
                throw new TransactionCoordinator.ValidationException("No broken sockets to repair");
            }

            long cost = enhancementConfig.getRuneInfusion().repairBrokenSocketGoldCost();
            long now = coordinator.clock().millis();
            Optional<Long> newGold = coordinator.characterRepository().debitGold(conn, ownerUuid, cost, now);
            if (newGold.isEmpty()) {
                throw new TransactionCoordinator.InsufficientResourcesException(
                        "Insufficient Gold to repair broken socket (need " + cost + ")");
            }

            ItemInstance updated = item.withSockets(sockets.withRepairedBrokenSocket()).withNextRevision();
            if (!coordinator.itemRepository().updateWithRevision(conn, updated, expectedRevision)) {
                throw new TransactionCoordinator.RevisionConflictException(
                        "Concurrent modification repairing broken socket on " + instanceId);
            }

            String payload = "{\"instanceId\":\"" + instanceId
                    + "\",\"unlockedSockets\":" + updated.sockets().unlockedSockets()
                    + ",\"brokenSockets\":" + updated.sockets().brokenSockets()
                    + ",\"revision\":" + updated.revision() + "}";
            return new TransactionCoordinator.WorkResult(payload, newGold.get(), updated);
        }, null);
    }

    private ItemInstance requireOwnedItem(
            java.sql.Connection conn,
            UUID ownerUuid,
            UUID instanceId,
            int expectedRevision
    ) throws java.sql.SQLException {
        ItemInstance item = coordinator.itemRepository().findById(conn, instanceId)
                .orElseThrow(() -> new TransactionCoordinator.ValidationException(
                        "Item instance not found: " + instanceId));
        if (!item.isOwnedBy(ownerUuid)) {
            throw new TransactionCoordinator.ValidationException("Ownership mismatch for item " + instanceId);
        }
        if (item.revision() != expectedRevision) {
            throw new TransactionCoordinator.RevisionConflictException(
                    "Stale item revision: expected " + expectedRevision + ", actual " + item.revision());
        }
        return item;
    }
}

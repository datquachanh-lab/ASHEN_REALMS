package com.ashenrealms.rpg.crafting;

import com.ashenrealms.rpg.items.EnhancementStoneDefinition;
import com.ashenrealms.rpg.items.ItemInstance;
import com.ashenrealms.rpg.items.ItemRegistry;
import com.ashenrealms.rpg.items.Tier;

import java.util.Objects;
import java.util.Optional;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;
import java.util.function.DoubleSupplier;

/**
 * Pure-Java Probabilistic Tier Upgrade Engine (M3-Q03 Option B, M3-Q02 Option A).
 *
 * <p>Supports the 6 transitions {@code T1->T2} through {@code T6->T7} with Enhancement Stones,
 * Gold cost, deterministic/injected RNG, per-target-tier Pity tracking, and zero {@code +0..+10} logic.
 */
public final class TierUpgradeEngine {

    public static final String ACTION_TIER_UPGRADE = "TIER_UPGRADE";

    private final TransactionCoordinator coordinator;
    private final ItemRegistry itemRegistry;
    private final EnhancementConfig enhancementConfig;
    private final DoubleSupplier rng;

    public TierUpgradeEngine(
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

    public CompletableFuture<TransactionCoordinator.TxOutcome> upgrade(
            UUID txId,
            UUID ownerUuid,
            UUID instanceId,
            int expectedRevision
    ) {
        Objects.requireNonNull(txId, "txId must not be null");
        Objects.requireNonNull(ownerUuid, "ownerUuid must not be null");
        Objects.requireNonNull(instanceId, "instanceId must not be null");

        return coordinator.executeAsync(txId, ownerUuid, ACTION_TIER_UPGRADE, instanceId + "/" + expectedRevision, conn -> {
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
            if (item.tier() == Tier.T7) {
                throw new TransactionCoordinator.ValidationException(
                        "Item is already at MAX TIER (T7)");
            }

            EnhancementConfig.TierUpgradeRule rule = enhancementConfig.findUpgradeRule(item.tier())
                    .orElseThrow(() -> new TransactionCoordinator.ValidationException(
                            "No upgrade rule for tier " + item.tier()));
            EnhancementStoneDefinition stone = itemRegistry.findStone(rule.stoneTier())
                    .orElseThrow(() -> new TransactionCoordinator.ValidationException(
                            "Missing stone definition for tier " + rule.stoneTier()));

            if (!coordinator.walletRepository().debit(conn, ownerUuid, stone.id(), rule.stoneCost())) {
                throw new TransactionCoordinator.InsufficientResourcesException(
                        "Insufficient stones: " + stone.id() + " (need " + rule.stoneCost() + ")");
            }
            long now = coordinator.clock().millis();
            Optional<Long> newGold = coordinator.characterRepository().debitGold(
                    conn, ownerUuid, rule.goldCost(), now);
            if (newGold.isEmpty()) {
                throw new TransactionCoordinator.InsufficientResourcesException(
                        "Insufficient Gold (need " + rule.goldCost() + ")");
            }

            int currentFails = coordinator.pityRepository().getFailCount(conn, ownerUuid, rule.toTier());
            boolean pityTriggered = currentFails >= rule.pityThreshold();
            boolean succeeded = pityTriggered || rng.getAsDouble() < rule.successRate();

            int newPityCount;
            ItemInstance updated;
            if (succeeded) {
                coordinator.pityRepository().resetFailCount(conn, ownerUuid, rule.toTier());
                newPityCount = 0;
                updated = item.withTier(rule.toTier()).withNextRevision();
            } else {
                newPityCount = coordinator.pityRepository().incrementFailCount(conn, ownerUuid, rule.toTier());
                updated = item.withNextRevision();
            }

            if (!coordinator.itemRepository().updateWithRevision(conn, updated, expectedRevision)) {
                throw new TransactionCoordinator.RevisionConflictException(
                        "Concurrent modification updating item " + instanceId);
            }

            String payload = "{\"instanceId\":\"" + instanceId
                    + "\",\"succeeded\":" + succeeded
                    + ",\"pityTriggered\":" + pityTriggered
                    + ",\"tierBefore\":\"" + item.tier().name()
                    + "\",\"tierAfter\":\"" + updated.tier().name()
                    + "\",\"pityCount\":" + newPityCount
                    + ",\"revision\":" + updated.revision() + "}";
            return new TransactionCoordinator.WorkResult(payload, newGold.get(), updated);
        }, null);
    }
}

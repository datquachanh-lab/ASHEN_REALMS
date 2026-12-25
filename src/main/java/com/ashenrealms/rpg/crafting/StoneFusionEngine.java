package com.ashenrealms.rpg.crafting;

import com.ashenrealms.rpg.items.EnhancementStoneDefinition;
import com.ashenrealms.rpg.items.ItemRegistry;
import com.ashenrealms.rpg.items.Tier;

import java.util.Objects;
import java.util.Optional;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;

/**
 * Pure-Java 5:1 Enhancement Stone Fusion Engine (M3-Q02 Option A), capped at {@link Tier#T7}.
 */
public final class StoneFusionEngine {

    public static final String ACTION_STONE_FUSION = "STONE_FUSION";

    private final TransactionCoordinator coordinator;
    private final ItemRegistry itemRegistry;
    private final EnhancementConfig enhancementConfig;

    public StoneFusionEngine(
            TransactionCoordinator coordinator,
            ItemRegistry itemRegistry,
            EnhancementConfig enhancementConfig
    ) {
        this.coordinator = Objects.requireNonNull(coordinator, "coordinator must not be null");
        this.itemRegistry = Objects.requireNonNull(itemRegistry, "itemRegistry must not be null");
        this.enhancementConfig = Objects.requireNonNull(enhancementConfig, "enhancementConfig must not be null");
    }

    public CompletableFuture<TransactionCoordinator.TxOutcome> fuse(
            UUID txId,
            UUID ownerUuid,
            Tier sourceTier
    ) {
        Objects.requireNonNull(txId, "txId must not be null");
        Objects.requireNonNull(ownerUuid, "ownerUuid must not be null");
        Objects.requireNonNull(sourceTier, "sourceTier must not be null");

        EnhancementConfig.StoneFusionRule rule = enhancementConfig.getStoneFusion();
        if (sourceTier.getValue() >= rule.maxTier().getValue() || sourceTier == Tier.T7) {
            return CompletableFuture.completedFuture(new TransactionCoordinator.TxOutcome(
                    txId,
                    TransactionCoordinator.TxStatus.REJECTED_VALIDATION,
                    null,
                    null,
                    null,
                    "Stone fusion is capped at " + rule.maxTier() + "; cannot fuse " + sourceTier
            ));
        }

        Tier targetTier = sourceTier.next()
                .orElseThrow(() -> new IllegalStateException("Missing next tier after " + sourceTier));

        EnhancementStoneDefinition sourceStone = itemRegistry.findStone(sourceTier).orElse(null);
        EnhancementStoneDefinition targetStone = itemRegistry.findStone(targetTier).orElse(null);
        if (sourceStone == null || targetStone == null) {
            return CompletableFuture.completedFuture(new TransactionCoordinator.TxOutcome(
                    txId,
                    TransactionCoordinator.TxStatus.REJECTED_VALIDATION,
                    null,
                    null,
                    null,
                    "Missing stone definition for fusion " + sourceTier + " -> " + targetTier
            ));
        }

        return coordinator.executeAsync(txId, ownerUuid, ACTION_STONE_FUSION, sourceTier.name(), conn -> {
            if (!coordinator.walletRepository().debit(conn, ownerUuid, sourceStone.id(), rule.ratio())) {
                throw new TransactionCoordinator.InsufficientResourcesException(
                        "Insufficient " + sourceStone.id() + " (need " + rule.ratio() + ")");
            }
            long now = coordinator.clock().millis();
            Optional<Long> newGold = coordinator.characterRepository().debitGold(
                    conn, ownerUuid, rule.goldCost(), now);
            if (newGold.isEmpty()) {
                throw new TransactionCoordinator.InsufficientResourcesException(
                        "Insufficient Gold (need " + rule.goldCost() + ")");
            }
            coordinator.walletRepository().credit(conn, ownerUuid, targetStone.id(), 1L);

            String payload = "{\"sourceStone\":\"" + sourceStone.id()
                    + "\",\"targetStone\":\"" + targetStone.id()
                    + "\",\"ratio\":" + rule.ratio() + "}";
            return new TransactionCoordinator.WorkResult(payload, newGold.get(), null);
        }, null);
    }
}

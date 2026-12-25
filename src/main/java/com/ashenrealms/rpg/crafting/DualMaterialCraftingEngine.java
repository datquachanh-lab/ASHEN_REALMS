package com.ashenrealms.rpg.crafting;

import com.ashenrealms.rpg.database.ItemTransactionLedger.TxRecord;
import com.ashenrealms.rpg.items.ItemInstance;
import com.ashenrealms.rpg.items.ItemRegistry;
import com.ashenrealms.rpg.items.ItemTemplate;
import com.ashenrealms.rpg.items.Tier;

import java.util.Objects;
import java.util.Optional;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;

/**
 * Pure-Java Dual-Material T1 Crafting Engine (M3-Q04 Option B).
 *
 * <p>Crafts {@link Tier#T1} items ONLY using Material A + Material B + Gold.
 * Direct crafting of {@code T2..T7} is strictly rejected before any resource debit.
 */
public final class DualMaterialCraftingEngine {

    public static final String ACTION_CRAFT_T1 = "CRAFT_T1";

    private final TransactionCoordinator coordinator;
    private final ItemRegistry itemRegistry;
    private final CraftingRecipeRegistry recipeRegistry;

    public DualMaterialCraftingEngine(
            TransactionCoordinator coordinator,
            ItemRegistry itemRegistry,
            CraftingRecipeRegistry recipeRegistry
    ) {
        this.coordinator = Objects.requireNonNull(coordinator, "coordinator must not be null");
        this.itemRegistry = Objects.requireNonNull(itemRegistry, "itemRegistry must not be null");
        this.recipeRegistry = Objects.requireNonNull(recipeRegistry, "recipeRegistry must not be null");
    }

    public CompletableFuture<TransactionCoordinator.TxOutcome> craft(
            UUID txId,
            UUID ownerUuid,
            String recipeId,
            Tier requestedTier,
            TransactionCoordinator.DeliveryCallback deliveryCallback
    ) {
        Objects.requireNonNull(txId, "txId must not be null");
        Objects.requireNonNull(ownerUuid, "ownerUuid must not be null");
        Objects.requireNonNull(requestedTier, "requestedTier must not be null");

        if (requestedTier != Tier.T1) {
            return CompletableFuture.completedFuture(new TransactionCoordinator.TxOutcome(
                    txId,
                    TransactionCoordinator.TxStatus.REJECTED_VALIDATION,
                    null,
                    null,
                    null,
                    "Direct crafting is restricted to T1 only; upgrade T1->T7 via Enhancement Stones (got "
                            + requestedTier + ")"
            ));
        }

        CraftingRecipe recipe = recipeRegistry.findById(recipeId).orElse(null);
        if (recipe == null) {
            return CompletableFuture.completedFuture(new TransactionCoordinator.TxOutcome(
                    txId,
                    TransactionCoordinator.TxStatus.REJECTED_VALIDATION,
                    null,
                    null,
                    null,
                    "Unknown crafting recipe: " + recipeId
            ));
        }

        if (recipe.tier() != Tier.T1) {
            return CompletableFuture.completedFuture(new TransactionCoordinator.TxOutcome(
                    txId,
                    TransactionCoordinator.TxStatus.REJECTED_VALIDATION,
                    null,
                    null,
                    null,
                    "Recipe tier must be T1"
            ));
        }

        ItemTemplate template = itemRegistry.findTemplate(recipe.templateId()).orElse(null);
        if (template == null) {
            return CompletableFuture.completedFuture(new TransactionCoordinator.TxOutcome(
                    txId,
                    TransactionCoordinator.TxStatus.REJECTED_VALIDATION,
                    null,
                    null,
                    null,
                    "Unknown item template in recipe: " + recipe.templateId()
            ));
        }

        UUID newInstanceId = UUID.nameUUIDFromBytes(("craft:" + txId).getBytes(java.nio.charset.StandardCharsets.UTF_8));
        return coordinator.executeAsync(txId, ownerUuid, ACTION_CRAFT_T1, recipeId, conn -> {
            if (!coordinator.walletRepository().debit(conn, ownerUuid, recipe.materialAId(), recipe.materialAAmount())) {
                throw new TransactionCoordinator.InsufficientResourcesException(
                        "Insufficient material A: " + recipe.materialAId());
            }
            if (!coordinator.walletRepository().debit(conn, ownerUuid, recipe.materialBId(), recipe.materialBAmount())) {
                throw new TransactionCoordinator.InsufficientResourcesException(
                        "Insufficient material B: " + recipe.materialBId());
            }
            long now = coordinator.clock().millis();
            Optional<Long> newGold = coordinator.characterRepository().debitGold(
                    conn, ownerUuid, recipe.goldCost(), now);
            if (newGold.isEmpty()) {
                throw new TransactionCoordinator.InsufficientResourcesException(
                        "Insufficient Gold (need " + recipe.goldCost() + ")");
            }

            ItemInstance crafted = ItemInstance.createNew(newInstanceId, ownerUuid, template, recipe.rarity())
                    .issuedFor(com.ashenrealms.rpg.database.GenerationFence.expected(ownerUuid));
            coordinator.itemRepository().insert(conn, crafted);

            String payload = craftPayload(recipe.id(), crafted);
            return new TransactionCoordinator.WorkResult(payload, newGold.get(), crafted);
        }, deliveryCallback == null ? null : verifiedDelivery(deliveryCallback));
    }

    /**
     * The Paper recipient builds a pristine T1 stack from a committed receipt. Compare the complete
     * receipt and persisted instance, without re-pricing a past transaction using today's recipe.
     */
    public TransactionCoordinator.DeliveryCallback verifiedDelivery(TransactionCoordinator.DeliveryCallback recipient) {
        Objects.requireNonNull(recipient);
        return new TransactionCoordinator.DeliveryCallback() {
            @Override public boolean accepts(TxRecord tx, ItemInstance item) {
                var template = itemRegistry.findTemplate(item.templateId()).orElse(null);
                if (template == null || tx.requestKey() == null || tx.requestKey().isBlank()
                        || !tx.payloadJson().equals(craftPayload(tx.requestKey(), item))) return false;
                var expected = ItemInstance.createNew(item.instanceId(), tx.ownerUuid(), template, item.rarity())
                        .issuedFor(tx.generation());
                return expected.equals(item) && recipient.accepts(tx, item);
            }

            @Override public boolean tryDeliver(UUID owner, TxRecord tx) {
                return recipient.tryDeliver(owner, tx);
            }
        };
    }

    /** Canonical V4 issuance bytes, shared by the writer and the proof reader. */
    public static String craftPayload(String recipeId, ItemInstance crafted) {
        return "{\"recipeId\":\"" + recipeId
                    + "\",\"templateId\":\"" + crafted.templateId()
                    + "\",\"instanceId\":\"" + crafted.instanceId()
                    + "\",\"tier\":\"T1\",\"rarity\":\"" + crafted.rarity().name() + "\"}";
    }
}

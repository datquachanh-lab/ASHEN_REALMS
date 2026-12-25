package com.ashenrealms.rpg.items;

import java.util.Objects;
import java.util.UUID;

/**
 * Immutable runtime item instance persisted in SQLite {@code item_instances}.
 *
 * <p>Preserves legacy {@code enhancementLevel} for backward compatibility (M3-Q02 Option A)
 * while enforcing M3 invariants: {@code tier in T1..T7}, {@code maxDurability >= 1},
 * {@code 0 <= durability <= maxDurability}, and {@code revision >= 0}.
 */
public record ItemInstance(
        UUID instanceId,
        UUID ownerUuid,
        String templateId,
        Rarity rarity,
        Tier tier,
        DurabilityState durability,
        int revision,
        int enhancementLevel,
        SocketState sockets,
        long generation
) {
    public ItemInstance(UUID id,UUID owner,String template,Rarity rarity,Tier tier,DurabilityState durability,
                        int revision,int enhancement,SocketState sockets) {
        this(id,owner,template,rarity,tier,durability,revision,enhancement,sockets,0);
    }

    public ItemInstance issuedFor(long life) {
        if (life<0 || generation!=0 && generation!=life) throw new IllegalArgumentException("Invalid item generation");
        return new ItemInstance(instanceId,ownerUuid,templateId,rarity,tier,durability,revision,enhancementLevel,sockets,life);
    }
    public ItemInstance {
        Objects.requireNonNull(instanceId, "instanceId must not be null");
        Objects.requireNonNull(ownerUuid, "ownerUuid must not be null");
        if (templateId == null || templateId.isBlank()) {
            throw new IllegalArgumentException("templateId must not be blank");
        }
        templateId = templateId.trim();
        Objects.requireNonNull(rarity, "rarity must not be null");
        Objects.requireNonNull(tier, "tier must not be null");
        Objects.requireNonNull(durability, "durability must not be null");
        if (revision < 0) {
            throw new IllegalArgumentException("revision must be >= 0, got: " + revision);
        }
        if (enhancementLevel < 0) {
            throw new IllegalArgumentException("enhancementLevel must be >= 0, got: " + enhancementLevel);
        }
        Objects.requireNonNull(sockets, "sockets must not be null");
    }

    public static ItemInstance createNew(
            UUID instanceId,
            UUID ownerUuid,
            ItemTemplate template,
            Rarity rarity
    ) {
        Objects.requireNonNull(template, "template must not be null");
        return new ItemInstance(
                instanceId,
                ownerUuid,
                template.templateId(),
                rarity,
                Tier.T1,
                DurabilityState.full(template.baseMaxDurability()),
                0,
                0,
                SocketState.EMPTY
        );
    }

    public boolean isOwnedBy(UUID playerUuid) {
        return ownerUuid.equals(playerUuid);
    }

    public boolean isLegacyEnhanced() {
        return enhancementLevel > 0;
    }

    public boolean isBroken() {
        return durability.isBroken();
    }

    public ItemInstance withTier(Tier nextTier) {
        return new ItemInstance(
                instanceId, ownerUuid, templateId, rarity, nextTier, durability, revision, enhancementLevel, sockets,generation);
    }

    public ItemInstance withDurability(DurabilityState nextDurability) {
        return new ItemInstance(
                instanceId, ownerUuid, templateId, rarity, tier, nextDurability, revision, enhancementLevel, sockets,generation);
    }

    public ItemInstance withSockets(SocketState nextSockets) {
        return new ItemInstance(
                instanceId, ownerUuid, templateId, rarity, tier, durability, revision, enhancementLevel, nextSockets,generation);
    }

    public ItemInstance withOwner(UUID nextOwnerUuid) {
        return new ItemInstance(
                instanceId, nextOwnerUuid, templateId, rarity, tier, durability, revision, enhancementLevel, sockets,generation);
    }

    public ItemInstance withRevision(int nextRevision) {
        return new ItemInstance(
                instanceId, ownerUuid, templateId, rarity, tier, durability, nextRevision, enhancementLevel, sockets,generation);
    }

    public ItemInstance withNextRevision() {
        return withRevision(revision + 1);
    }
}

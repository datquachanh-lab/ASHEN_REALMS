package com.ashenrealms.rpg.items;

import java.util.Collection;
import java.util.Collections;
import java.util.EnumMap;
import java.util.Map;
import java.util.Objects;
import java.util.Optional;
import java.util.UUID;

/**
 * Immutable snapshot of a player's equipped items across all 7 {@link EquipmentSlot}s
 * with a monotonically increasing {@code revision}.
 */
public record EquipmentLoadout(
        UUID ownerUuid,
        long revision,
        Map<EquipmentSlot, ItemInstance> slots
) {
    public EquipmentLoadout {
        Objects.requireNonNull(ownerUuid, "ownerUuid must not be null");
        if (revision < 0) {
            throw new IllegalArgumentException("revision must be >= 0, got: " + revision);
        }
        Objects.requireNonNull(slots, "slots must not be null");
        EnumMap<EquipmentSlot, ItemInstance> copy = new EnumMap<>(EquipmentSlot.class);
        for (Map.Entry<EquipmentSlot, ItemInstance> entry : slots.entrySet()) {
            EquipmentSlot slot = Objects.requireNonNull(entry.getKey(), "slot key must not be null");
            ItemInstance item = Objects.requireNonNull(entry.getValue(), "equipped item must not be null");
            if (!item.isOwnedBy(ownerUuid)) {
                throw new IllegalArgumentException(
                        "Equipped item " + item.instanceId() + " is not owned by " + ownerUuid);
            }
            copy.put(slot, item);
        }
        slots = Collections.unmodifiableMap(copy);
    }

    public static EquipmentLoadout empty(UUID ownerUuid) {
        return new EquipmentLoadout(ownerUuid, 0L, Map.of());
    }

    public Optional<ItemInstance> get(EquipmentSlot slot) {
        Objects.requireNonNull(slot, "slot must not be null");
        return Optional.ofNullable(slots.get(slot));
    }

    public Optional<ItemInstance> weapon() {
        return get(EquipmentSlot.WEAPON);
    }

    public Collection<ItemInstance> equippedItems() {
        return slots.values();
    }

    public boolean isEmpty() {
        return slots.isEmpty();
    }

    public EquipmentLoadout withEquipped(EquipmentSlot slot, ItemInstance item) {
        Objects.requireNonNull(slot, "slot must not be null");
        Objects.requireNonNull(item, "item must not be null");
        EnumMap<EquipmentSlot, ItemInstance> next = new EnumMap<>(EquipmentSlot.class);
        next.putAll(slots);
        next.put(slot, item);
        return new EquipmentLoadout(ownerUuid, revision + 1L, next);
    }

    public EquipmentLoadout withUnequipped(EquipmentSlot slot) {
        Objects.requireNonNull(slot, "slot must not be null");
        if (!slots.containsKey(slot)) {
            return this;
        }
        EnumMap<EquipmentSlot, ItemInstance> next = new EnumMap<>(EquipmentSlot.class);
        next.putAll(slots);
        next.remove(slot);
        return new EquipmentLoadout(ownerUuid, revision + 1L, next);
    }
}

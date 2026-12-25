package com.ashenrealms.rpg.items;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.database.EquipmentRepository;
import com.ashenrealms.rpg.database.ItemInstanceRepository;
import com.ashenrealms.rpg.stats.CharacterStats;
import com.ashenrealms.rpg.stats.StatManager;

import java.sql.Connection;
import java.sql.SQLException;
import java.util.EnumMap;
import java.util.Map;
import java.util.Objects;
import java.util.Optional;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Pure-Java authority for equipping/unequipping items across all 7 {@link EquipmentSlot}s,
 * enforcing ownership, class restrictions, tier eligibility, non-mutating hypothetical previews,
 * and domain durability repair.
 */
public final class EquipmentManager {

    @FunctionalInterface
    public interface TierEligibilityPolicy {
        TierEligibilityPolicy ALL = (character, tier) -> true;
        TierEligibilityPolicy BY_FLOOR = (character, tier) ->
                character != null && tier != null && character.getCurrentFloor() >= tier.getValue();

        boolean isEligible(CharacterData character, Tier tier);
    }

    private final ItemRegistry registry;
    private final TierEligibilityPolicy tierEligibility;
    private java.util.function.ToLongFunction<UUID> currentGeneration;
    public void bindGeneration(java.util.function.ToLongFunction<UUID> source) {
        if (currentGeneration!=null) throw new IllegalStateException("Generation source already bound");
        currentGeneration=Objects.requireNonNull(source);
    }
    private boolean current(UUID owner,long life) {
        return currentGeneration==null || (life>0 && currentGeneration.applyAsLong(owner)==life);
    }

    @FunctionalInterface
    public interface WeaponGate {
        boolean valid(ItemInstance item, long actorEpoch);
    }
    private volatile WeaponGate weaponGate;

    public void bindWeaponGate(WeaponGate gate) {
        weaponGate = Objects.requireNonNull(gate);
    }

    private final Map<UUID, EquipmentLoadout> loadouts = new ConcurrentHashMap<>();
    private final ThreadLocal<Map<UUID, EquipmentLoadout>> previewOverrides = new ThreadLocal<>();

    public EquipmentManager(ItemRegistry registry) {
        this(registry, TierEligibilityPolicy.ALL);
    }

    public EquipmentManager(ItemRegistry registry, TierEligibilityPolicy tierEligibility) {
        this.registry = Objects.requireNonNull(registry, "registry must not be null");
        this.tierEligibility = Objects.requireNonNull(tierEligibility, "tierEligibility must not be null");
    }

    public ItemRegistry getRegistry() {
        return registry;
    }

    /**
     * Returns the current committed {@link EquipmentLoadout} for {@code ownerUuid},
     * or an empty loadout at revision 0 if none is loaded.
     */
    public EquipmentLoadout getLoadout(UUID ownerUuid) {
        Objects.requireNonNull(ownerUuid, "ownerUuid must not be null");
        var loadout=loadouts.get(ownerUuid);
        if (loadout==null || loadout.equippedItems().stream().anyMatch(i->!current(ownerUuid,i.generation())))
            return EquipmentLoadout.empty(ownerUuid);
        return loadout;
    }

    /**
     * Returns the thread-scoped hypothetical preview loadout if a preview is active,
     * otherwise the committed loadout.
     */
    public EquipmentLoadout getEffectiveLoadout(UUID ownerUuid) {
        Objects.requireNonNull(ownerUuid, "ownerUuid must not be null");
        Map<UUID, EquipmentLoadout> overrides = previewOverrides.get();
        if (overrides != null) {
            EquipmentLoadout preview = overrides.get(ownerUuid);
            if (preview != null) {
                return preview;
            }
        }
        return usableLoadout(ownerUuid, 0L);
    }

    /** Never use hypothetical preview state for attacks on a live Paper session. */
    public EquipmentLoadout forAttack(UUID owner, long actorEpoch) {
        return weaponGate == null ? getEffectiveLoadout(owner) : usableLoadout(owner, actorEpoch);
    }

    private EquipmentLoadout usableLoadout(UUID owner, long epoch) {
        var saved = getLoadout(owner);
        var check = weaponGate;
        var weapon = saved.weapon().orElse(null);
        if (weapon != null && check != null && !check.valid(weapon, epoch))
            return saved.withUnequipped(EquipmentSlot.WEAPON);
        return saved;
    }

    /**
     * Validates whether {@code item} can be equipped into {@code slot} by {@code character}.
     */
    public ItemTemplate validateEquip(CharacterData character, EquipmentSlot slot, ItemInstance item) {
        Objects.requireNonNull(character, "character must not be null");
        Objects.requireNonNull(slot, "slot must not be null");
        Objects.requireNonNull(item, "item must not be null");

        if (!current(character.getUuid(),character.generation()) || !item.isOwnedBy(character.getUuid()) || item.generation()!=character.generation()) {
            throw new IllegalArgumentException(
                    "Ownership mismatch: item " + item.instanceId() + " belongs to " + item.ownerUuid()
                            + ", not " + character.getUuid());
        }

        ItemTemplate template = registry.requireTemplate(item.templateId());
        if (template.slot() != slot) {
            throw new IllegalArgumentException(
                    "Slot mismatch: template " + template.templateId() + " requires " + template.slot()
                            + ", got " + slot);
        }

        if (template.category() != EquipmentCategory.UNIVERSAL) {
            String classId = character.hasPlayerClass() ? character.getPlayerClass().getId() : null;
            if (!template.isAllowedForClass(classId)) {
                throw new IllegalArgumentException(
                        "Class restriction: " + template.templateId() + " cannot be equipped by class " + classId);
            }
        }

        if (!tierEligibility.isEligible(character, item.tier())) {
            throw new IllegalArgumentException(
                    "Tier eligibility: " + item.tier() + " is not eligible for character " + character.getUuid());
        }

        return template;
    }

    /**
     * Equips {@code item} into {@code slot} in-memory after full domain validation.
     */
    public EquipmentLoadout equip(CharacterData character, EquipmentSlot slot, ItemInstance item) {
        validateEquip(character, slot, item);
        return loadouts.compute(character.getUuid(), (uuid, current) -> {
            EquipmentLoadout base = current != null ? current : EquipmentLoadout.empty(uuid);
            return base.withEquipped(slot, item);
        });
    }

    /**
     * Validates, persists to {@code player_equipment}, and updates the in-memory loadout.
     */
    public EquipmentLoadout equip(
            Connection connection,
            EquipmentRepository equipmentRepository,
            CharacterData character,
            EquipmentSlot slot,
            ItemInstance item
    ) throws SQLException {
        Objects.requireNonNull(connection, "connection must not be null");
        Objects.requireNonNull(equipmentRepository, "equipmentRepository must not be null");
        validateEquip(character, slot, item);
        equipmentRepository.equip(connection, character.getUuid(), slot, item.instanceId());
        return loadouts.compute(character.getUuid(), (uuid, current) -> {
            EquipmentLoadout base = current != null ? current : EquipmentLoadout.empty(uuid);
            return base.withEquipped(slot, item);
        });
    }

    public EquipmentLoadout unequip(UUID ownerUuid, EquipmentSlot slot) {
        Objects.requireNonNull(ownerUuid, "ownerUuid must not be null");
        Objects.requireNonNull(slot, "slot must not be null");
        return loadouts.compute(ownerUuid, (uuid, current) -> {
            EquipmentLoadout base = current != null ? current : EquipmentLoadout.empty(uuid);
            return base.withUnequipped(slot);
        });
    }

    public EquipmentLoadout unequip(
            Connection connection,
            EquipmentRepository equipmentRepository,
            UUID ownerUuid,
            EquipmentSlot slot
    ) throws SQLException {
        Objects.requireNonNull(connection, "connection must not be null");
        Objects.requireNonNull(equipmentRepository, "equipmentRepository must not be null");
        Objects.requireNonNull(ownerUuid, "ownerUuid must not be null");
        Objects.requireNonNull(slot, "slot must not be null");
        equipmentRepository.unequip(connection, ownerUuid, slot);
        return unequip(ownerUuid, slot);
    }

    /**
     * Hydrates a player's {@link EquipmentLoadout} from SQLite {@code player_equipment} and {@code item_instances}.
     */
    public EquipmentLoadout loadFromDatabase(
            Connection connection,
            EquipmentRepository equipmentRepository,
            ItemInstanceRepository itemRepository,
            UUID ownerUuid
    ) throws SQLException {
        Objects.requireNonNull(connection, "connection must not be null");
        Objects.requireNonNull(equipmentRepository, "equipmentRepository must not be null");
        Objects.requireNonNull(itemRepository, "itemRepository must not be null");
        Objects.requireNonNull(ownerUuid, "ownerUuid must not be null");

        Map<EquipmentSlot, UUID> equippedIds = equipmentRepository.findEquippedByOwner(connection, ownerUuid);
        EnumMap<EquipmentSlot, ItemInstance> resolved = new EnumMap<>(EquipmentSlot.class);
        for (Map.Entry<EquipmentSlot, UUID> entry : equippedIds.entrySet()) {
            Optional<ItemInstance> loaded = itemRepository.findById(connection, entry.getValue());
            loaded.ifPresent(item -> {
                if (item.isOwnedBy(ownerUuid)) {
                    resolved.put(entry.getKey(), item);
                }
            });
        }
        return loadouts.compute(ownerUuid, (uuid, current) -> {
            long nextRevision = current != null ? current.revision() + 1L : 0L;
            return new EquipmentLoadout(uuid, nextRevision, resolved);
        });
    }

    /**
     * Builds a hypothetical {@link EquipmentLoadout} with {@code candidate} in {@code slot}
     * without mutating committed loadouts or the database.
     */
    public EquipmentLoadout previewEquipLoadout(CharacterData character, EquipmentSlot slot, ItemInstance candidate) {
        validateEquip(character, slot, candidate);
        return getLoadout(character.getUuid()).withEquipped(slot, candidate);
    }

    /**
     * Computes a hypothetical {@link CharacterStats} snapshot via {@link StatManager#calculateSnapshotOnly(CharacterData)}
     * without mutating DB, inventory, {@code statsCache}, or firing {@code StatChangeListener}s.
     */
    public CharacterStats previewEquip(
            CharacterData character,
            EquipmentSlot slot,
            ItemInstance candidate,
            StatManager statManager
    ) {
        Objects.requireNonNull(statManager, "statManager must not be null");
        EquipmentLoadout hypothetical = previewEquipLoadout(character, slot, candidate);
        return previewWithLoadout(character, hypothetical, statManager);
    }

    /**
     * Computes a hypothetical {@link CharacterStats} snapshot with {@code slot} unequipped,
     * without mutating DB, inventory, {@code statsCache}, or firing listeners.
     */
    public CharacterStats previewUnequip(
            CharacterData character,
            EquipmentSlot slot,
            StatManager statManager
    ) {
        Objects.requireNonNull(character, "character must not be null");
        Objects.requireNonNull(slot, "slot must not be null");
        Objects.requireNonNull(statManager, "statManager must not be null");
        EquipmentLoadout hypothetical = getLoadout(character.getUuid()).withUnequipped(slot);
        return previewWithLoadout(character, hypothetical, statManager);
    }

    /**
     * Computes a hypothetical {@link CharacterStats} snapshot for an arbitrary {@link EquipmentLoadout}
     * without mutating any state.
     */
    public CharacterStats previewWithLoadout(
            CharacterData character,
            EquipmentLoadout hypothetical,
            StatManager statManager
    ) {
        Objects.requireNonNull(character, "character must not be null");
        Objects.requireNonNull(hypothetical, "hypothetical must not be null");
        Objects.requireNonNull(statManager, "statManager must not be null");
        if (!hypothetical.ownerUuid().equals(character.getUuid())) {
            throw new IllegalArgumentException("Hypothetical loadout owner mismatch");
        }
        Map<UUID, EquipmentLoadout> previous = previewOverrides.get();
        previewOverrides.set(Map.of(character.getUuid(), hypothetical));
        try {
            return statManager.calculateSnapshotOnly(character);
        } finally {
            if (previous == null) {
                previewOverrides.remove();
            } else {
                previewOverrides.set(previous);
            }
        }
    }

    /**
     * Domain repair restoration: restores durability to {@code maxDurability} and increments revision.
     */
    public ItemInstance repairItem(ItemInstance item) {
        Objects.requireNonNull(item, "item must not be null");
        if (item.durability().isFull()) {
            return item;
        }
        return item.withDurability(item.durability().repairedFull()).withNextRevision();
    }

    /**
     * Domain repair with SQLite optimistic-lock persistence and in-memory loadout synchronization.
     */
    public ItemInstance repairItem(
            Connection connection,
            ItemInstanceRepository itemRepository,
            UUID ownerUuid,
            UUID instanceId
    ) throws SQLException {
        Objects.requireNonNull(connection, "connection must not be null");
        Objects.requireNonNull(itemRepository, "itemRepository must not be null");
        Objects.requireNonNull(ownerUuid, "ownerUuid must not be null");
        Objects.requireNonNull(instanceId, "instanceId must not be null");

        if (weaponGate != null)
            throw new IllegalStateException("Live repairs require the reconciled blacksmith transaction");
        ItemInstance existing = itemRepository.findById(connection, instanceId)
                .orElseThrow(() -> new IllegalArgumentException("Item instance not found: " + instanceId));
        if (!existing.isOwnedBy(ownerUuid)) {
            throw new IllegalArgumentException("Ownership mismatch for repair of " + instanceId);
        }

        ItemInstance repaired = repairItem(existing);
        if (repaired != existing) {
            boolean updated = itemRepository.updateWithRevision(connection, repaired, existing.revision());
            if (!updated) {
                throw new IllegalStateException("Concurrent modification repairing item " + instanceId);
            }
            syncUpdatedItemInLoadout(ownerUuid, repaired);
        }
        return repaired;
    }

    /**
     * Updates an already-equipped item in the in-memory loadout (e.g., after durability loss or repair).
     */
    public void syncUpdatedItemInLoadout(UUID ownerUuid, ItemInstance updated) {
        Objects.requireNonNull(ownerUuid, "ownerUuid must not be null");
        Objects.requireNonNull(updated, "updated must not be null");
        if (!current(ownerUuid, updated.generation())) return;
        loadouts.computeIfPresent(ownerUuid, (uuid, current) -> {
            for (Map.Entry<EquipmentSlot, ItemInstance> entry : current.slots().entrySet()) {
                if (entry.getValue().instanceId().equals(updated.instanceId()) && updated.isOwnedBy(uuid)
                        && entry.getValue().generation()==updated.generation()
                        && (updated.generation()==0 || updated.revision()>entry.getValue().revision())) {
                    return current.withEquipped(entry.getKey(), updated);
                }
            }
            return current;
        });
    }

    public void invalidate(UUID ownerUuid) {
        if (ownerUuid != null) {
            loadouts.remove(ownerUuid);
        }
    }
}

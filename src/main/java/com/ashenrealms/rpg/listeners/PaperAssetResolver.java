package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.items.AssetDescriptor;
import com.ashenrealms.rpg.items.ItemRegistry;
import io.papermc.paper.datacomponent.DataComponentTypes;
import org.bukkit.Material;
import org.bukkit.NamespacedKey;
import org.bukkit.inventory.ItemStack;
import org.bukkit.entity.Player;
import com.ashenrealms.rpg.items.ItemInstance;
import com.ashenrealms.rpg.items.WeaponCustody;
import org.bukkit.persistence.PersistentDataContainer;
import org.bukkit.persistence.PersistentDataType;

import java.util.Locale;
import java.util.Objects;
import java.util.Optional;
import java.util.UUID;

/**
 * Paper adapter resolving Pure-Java {@link AssetDescriptor} keys into Bukkit {@link Material}
 * and {@link NamespacedKey} instances (M3-Q08 Option A).
 */
public final class PaperAssetResolver {

    private PaperAssetResolver() {
    }

    public static Material resolveMaterial(AssetDescriptor asset, Material fallback) {
        Objects.requireNonNull(fallback, "fallback must not be null");
        if (asset == null) {
            return fallback;
        }
        return resolveMaterial(asset.placeholderKey(), fallback);
    }

    public static Material resolveMaterial(String placeholderKey, Material fallback) {
        Objects.requireNonNull(fallback, "fallback must not be null");
        if (placeholderKey == null || placeholderKey.isBlank()) {
            return fallback;
        }
        String normalized = placeholderKey.trim().toUpperCase(Locale.ROOT);
        Material matched = Material.matchMaterial(normalized);
        if (matched == null || matched == Material.AIR || matched == Material.CAVE_AIR || matched == Material.VOID_AIR) {
            return fallback;
        }
        return matched;
    }

    public static Optional<NamespacedKey> resolveModelKey(AssetDescriptor asset) {
        if (asset == null || !asset.hasCustomModel()) {
            return Optional.empty();
        }
        return resolveModelKey(asset.modelKey());
    }

    public static Optional<NamespacedKey> resolveModelKey(String modelKey) {
        if (modelKey == null || modelKey.isBlank()) {
            return Optional.empty();
        }
        return Optional.ofNullable(NamespacedKey.fromString(modelKey.trim()));
    }

    // A saved stack can be seen by clients with different packs. The material's
    // default model is the shared baseline, even when the holder loaded a pack.
    private static final NamespacedKey OWNER = new NamespacedKey("ashenrpg", "item_owner");
    private static final NamespacedKey LIFE = new NamespacedKey("ashenrpg", "character_generation");
    private static final NamespacedKey INSTANCE = new NamespacedKey("ashenrpg", "item_instance_id");
    private static final NamespacedKey TEMPLATE = new NamespacedKey("ashenrpg", "item_template_id");
    private static final NamespacedKey REVISION = new NamespacedKey("ashenrpg", "item_revision");
    private static final NamespacedKey PROTECTED = new NamespacedKey("ashenrpg", "protected");

    // Identifies the physical item only. Never grants custody, stats or equip rights.
    // Wear belongs to the item even when the holder is not its owner.
    static boolean coreDurability(PersistentDataContainer tags, ItemRegistry registry, Material material) {
        if (!tags.has(INSTANCE, PersistentDataType.STRING) || tags.has(PROTECTED)
                || !tags.has(OWNER, PersistentDataType.STRING) || !tags.has(LIFE, PersistentDataType.LONG)
                || !tags.has(TEMPLATE, PersistentDataType.STRING) || !tags.has(REVISION, PersistentDataType.INTEGER)
                || tags.get(LIFE, PersistentDataType.LONG) <= 0 || tags.get(REVISION, PersistentDataType.INTEGER) < 0)
            return false;
        String id = tags.get(INSTANCE, PersistentDataType.STRING);
        String owner = tags.get(OWNER, PersistentDataType.STRING);
        try {
            if (!UUID.fromString(id).toString().equals(id) || !UUID.fromString(owner).toString().equals(owner))
                return false;
        } catch (IllegalArgumentException malformed) {
            return false;
        }
        return registry.findTemplate(tags.get(TEMPLATE, PersistentDataType.STRING))
                .filter(t -> resolveMaterial(t.asset(), Material.IRON_SWORD) == material).isPresent();
    }

    static boolean matchesLegacyModel(PersistentDataContainer tags, UUID owner, long generation,
                                      ItemRegistry registry, Material material, String model) {
        if (generation <= 0 || !model.startsWith("ashen:") || tags.has(PROTECTED)
                || !tags.has(OWNER, PersistentDataType.STRING)
                || !owner.toString().equals(tags.get(OWNER, PersistentDataType.STRING))
                || !tags.has(LIFE, PersistentDataType.LONG)
                || !Long.valueOf(generation).equals(tags.get(LIFE, PersistentDataType.LONG))
                || !tags.has(INSTANCE, PersistentDataType.STRING)
                || !tags.has(TEMPLATE, PersistentDataType.STRING)
                || !tags.has(REVISION, PersistentDataType.INTEGER)) return false;
        String id = tags.get(INSTANCE, PersistentDataType.STRING);
        Integer revision = tags.get(REVISION, PersistentDataType.INTEGER);
        if (id == null || revision == null || revision < 0) return false;
        try {
            if (!UUID.fromString(id).toString().equals(id)) return false;
        } catch (IllegalArgumentException malformed) {
            return false;
        }
        return registry.findTemplate(tags.get(TEMPLATE, PersistentDataType.STRING))
                .map(t -> t.asset())
                .filter(asset -> model.equals(asset.modelKey()))
                .filter(asset -> material == resolveMaterial(asset, Material.IRON_SWORD))
                .isPresent();
    }

    static boolean legacy(ItemStack stack) {
        if (stack == null || stack.getType().isAir() || stack.getAmount() != 1) return false;
        var key = stack.getData(DataComponentTypes.ITEM_MODEL);
        return key != null && "ashen".equals(key.namespace());
    }

    // matchesLegacyModel is a syntactic filter only. The caller holds the DB lock and
    // supplies the verified, delivered instance together with a unique live observation.
    static boolean restoreOne(ItemStack stack, WeaponCustody proof, ItemInstance row, ItemRegistry registry) {
        if (!legacy(stack)) return false;
        return restoreVerified(stack.getItemMeta().getPersistentDataContainer(), proof, row, registry,
                stack.getType(), stack.getData(DataComponentTypes.ITEM_MODEL).asString(),
                () -> stack.resetData(DataComponentTypes.ITEM_MODEL));
    }

    static boolean restoreVerified(PersistentDataContainer tags, WeaponCustody proof, ItemInstance row,
                                   ItemRegistry registry, Material material, String key, Runnable resetModel) {
        if (!proof.matches(row, proof.epoch(), 1) ||
                !matchesLegacyModel(tags, proof.owner(), proof.life(), registry, material, key) ||
                !proof.id().toString().equals(tags.get(INSTANCE, PersistentDataType.STRING)) ||
                !proof.template().equals(tags.get(TEMPLATE, PersistentDataType.STRING)) ||
                !Integer.valueOf(proof.revision()).equals(tags.get(REVISION, PersistentDataType.INTEGER))) return false;
        resetModel.run();
        return true;
    }

    static boolean isId(ItemStack stack, UUID id) {
        if (id == null || stack == null || stack.getType().isAir()) return false;
        var tags = stack.getPersistentDataContainer();
        return tags.has(INSTANCE, PersistentDataType.STRING) &&
                id.toString().equalsIgnoreCase(tags.get(INSTANCE, PersistentDataType.STRING));
    }

    private static boolean outsidePlayerInventory(Player p, UUID id) {
        if (isId(p.getItemOnCursor(), id)) return true;
        for (var stack : p.getEnderChest().getContents()) if (isId(stack, id)) return true;
        for (var stack : p.getOpenInventory().getTopInventory().getContents()) if (isId(stack, id)) return true;
        return false;
    }

    public enum DeliveryPresence { ABSENT, VERIFIED, AMBIGUOUS }

    /** Main thread, direct slots visible to this player only. No search of unloaded storage or drops. */
    public static DeliveryPresence deliveryPresence(Player player, UUID owner, long generation,
                                                     UUID instance, String template, Material material) {
        if (generation <= 0 || !player.getUniqueId().equals(owner) || outsidePlayerInventory(player, instance))
            return DeliveryPresence.AMBIGUOUS;
        boolean found = false;
        for (var stack : player.getInventory().getContents()) {
            if (!isId(stack, instance)) continue;
            if (found || stack.getAmount() != 1 || stack.getType() != material
                    || !deliveryTags(stack.getItemMeta().getPersistentDataContainer(),owner,generation,instance,template))
                return DeliveryPresence.AMBIGUOUS;
            found = true;
        }
        return found ? DeliveryPresence.VERIFIED : DeliveryPresence.ABSENT;
    }

    static boolean deliveryTags(PersistentDataContainer tags, UUID owner, long generation,
                                UUID instance, String template) {
        return generation > 0 && !tags.has(PROTECTED)
                && tags.has(INSTANCE, PersistentDataType.STRING)
                && instance.toString().equals(tags.get(INSTANCE, PersistentDataType.STRING))
                && tags.has(OWNER, PersistentDataType.STRING)
                && owner.toString().equals(tags.get(OWNER, PersistentDataType.STRING))
                && tags.has(LIFE, PersistentDataType.LONG)
                && Long.valueOf(generation).equals(tags.get(LIFE, PersistentDataType.LONG))
                && tags.has(TEMPLATE, PersistentDataType.STRING)
                && template.equals(tags.get(TEMPLATE, PersistentDataType.STRING))
                && tags.has(REVISION, PersistentDataType.INTEGER)
                && Integer.valueOf(0).equals(tags.get(REVISION, PersistentDataType.INTEGER));
    }

    static boolean absentFromView(Player p,UUID id) {
        if (id==null || outsidePlayerInventory(p,id)) return false;
        for (var stack:p.getInventory().getContents()) if (isId(stack,id)) return false;
        return true;
    }

    static int locate(Player p, UUID id) {
        if (id == null) return -1;
        if (isId(p.getInventory().getItem(0), id)) return 0;
        for (int i = 7; i < 36; i++) if (isId(p.getInventory().getItem(i), id)) return i;
        return -1;
    }

    static boolean foreign(Player p, long life) {
        var tags = p.getInventory().getItemInMainHand().getPersistentDataContainer();
        return !tags.has(PROTECTED) && tags.has(INSTANCE) &&
                (!tags.has(OWNER, PersistentDataType.STRING) || !tags.has(LIFE, PersistentDataType.LONG) ||
                !p.getUniqueId().toString().equals(tags.get(OWNER, PersistentDataType.STRING)) ||
                !Long.valueOf(life).equals(tags.get(LIFE, PersistentDataType.LONG)));
    }

    static boolean isSentinelArmor(ItemStack stack) {
        String template=switch(stack.getType()) {
            case IRON_HELMET -> "armor_ashen_helmet";
            case IRON_CHESTPLATE -> "armor_ashen_chestplate";
            case IRON_LEGGINGS -> "armor_ashen_leggings";
            case IRON_BOOTS -> "armor_ashen_boots";
            default -> null;
        };
        if (template==null) return false;
        var tags=stack.getPersistentDataContainer();
        return !tags.has(PROTECTED) && tags.has(INSTANCE,PersistentDataType.STRING)
                && template.equals(tags.get(TEMPLATE,PersistentDataType.STRING));
    }

    static WeaponCustody readUnique(Player p, int slot, long epoch, ItemRegistry registry) {
        return !WeaponCustody.weaponSlot(slot) ? null : readEquipment(p,slot,epoch,registry);
    }

    static WeaponCustody readEquipment(Player p,int slot,long epoch,ItemRegistry registry) {
        if (slot != 0) return slot < 7 ? null : readPhysical(p,slot,epoch,registry);
        var live = readPhysical(p,0,epoch,registry);
        return live != null && registry.requireTemplate(live.template()).slot().isWeapon() ? live : null;
    }

    // Pickup can precede skill hotbar installation. Only move a unique physical stack
    // to empty storage. This never authorizes equipment or advances a revision.
    static void stagePickup(Player p, UUID owner, long generation, long epoch,
                            ItemRegistry registry, java.util.Set<UUID> expected) {
        var bag=p.getInventory();
        for (int i=0;i<7;i++) {
            var stack=bag.getItem(i);
            if (stack==null || expected.stream().noneMatch(id -> isId(stack,id))) continue;
            var proof=readPhysical(p,i,epoch,registry);
            if (proof==null || !owner.equals(proof.owner()) || generation!=proof.life()
                    || !expected.contains(proof.id())) continue;
            // A saved physical weapon already occupies its permanent button on rejoin.
            // Leave it in place for the normal receipt and custody verification below.
            if (i==0 && registry.requireTemplate(proof.template()).slot().isWeapon()) continue;
            int dest=emptyStorage(slot -> bag.getItem(slot)==null);
            if (dest<0) return;
            bag.setItem(dest,stack);
            bag.clear(i);
        }
    }

    static int emptyStorage(java.util.function.IntPredicate empty) {
        for (int i=9;i<36;i++) if (empty.test(i)) return i;
        for (int i=7;i<9;i++) if (empty.test(i)) return i;
        return -1;
    }

    private static WeaponCustody readPhysical(Player p,int slot,long epoch,ItemRegistry registry) {
        if (slot < 0 || slot >= 40) return null;
        ItemStack s = p.getInventory().getItem(slot);
        if (s == null || s.getAmount() != 1 || s.getType().isAir()) return null;
        var tags = s.getPersistentDataContainer();
        if (tags.has(PROTECTED) || !tags.has(OWNER,PersistentDataType.STRING) ||
                !tags.has(LIFE,PersistentDataType.LONG) || !tags.has(INSTANCE,PersistentDataType.STRING) ||
                !tags.has(TEMPLATE,PersistentDataType.STRING) || !tags.has(REVISION,PersistentDataType.INTEGER))
            return null;
        UUID id = UUID.fromString(tags.get(INSTANCE,PersistentDataType.STRING));
        String template = tags.get(TEMPLATE,PersistentDataType.STRING);
        if (!id.toString().equals(tags.get(INSTANCE,PersistentDataType.STRING)) ||
                s.getType() != resolveMaterial(registry.requireTemplate(template).asset(), Material.IRON_SWORD))
            return null;
        for (int i = 0; i < p.getInventory().getSize(); i++)
            if (i != slot && isId(p.getInventory().getItem(i), id)) return null;
        if (outsidePlayerInventory(p, id)) return null;
        return new WeaponCustody(UUID.fromString(tags.get(OWNER,PersistentDataType.STRING)),
                tags.get(LIFE,PersistentDataType.LONG),epoch,slot,id,template,tags.get(REVISION,PersistentDataType.INTEGER));
    }

    static void advanceRevision(ItemStack stack, WeaponCustody old, int next) {
        if (!isId(stack, old.id()) || next <= 0 || next != old.revision() + 1 ||
                !stack.editPersistentDataContainer(tags -> compareAndSet(tags, old, next)))
            throw new IllegalStateException("Revision update refused");
    }

    static void compareAndSet(PersistentDataContainer tags, WeaponCustody old, int next) {
        if (next <= 0 || next != old.revision() + 1 || tags.has(PROTECTED) ||
                !old.id().toString().equals(tags.get(INSTANCE,PersistentDataType.STRING)) ||
                !old.owner().toString().equals(tags.get(OWNER,PersistentDataType.STRING)) ||
                !Long.valueOf(old.life()).equals(tags.get(LIFE,PersistentDataType.LONG)) ||
                !old.template().equals(tags.get(TEMPLATE,PersistentDataType.STRING)) ||
                !Integer.valueOf(old.revision()).equals(tags.get(REVISION,PersistentDataType.INTEGER)))
            throw new IllegalStateException("Stack changed");
        tags.set(REVISION, PersistentDataType.INTEGER, next);
    }
}

package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.database.CharacterRepository;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.database.DatabaseManager;
import com.ashenrealms.rpg.database.DurabilityDeathLedger;
import com.ashenrealms.rpg.database.EquipmentRepository;
import com.ashenrealms.rpg.database.ItemInstanceRepository;
import com.ashenrealms.rpg.items.AssetDescriptor;
import com.ashenrealms.rpg.items.EquipmentManager;
import com.ashenrealms.rpg.items.EquipmentSlot;
import com.ashenrealms.rpg.items.ItemConfigLoader;
import com.ashenrealms.rpg.items.ItemInstance;
import com.ashenrealms.rpg.items.ItemRegistry;
import com.ashenrealms.rpg.items.ItemTemplate;
import com.ashenrealms.rpg.items.Rarity;
import com.ashenrealms.rpg.items.WeaponType;
import com.ashenrealms.rpg.race.Race;
import org.bukkit.Material;
import org.bukkit.NamespacedKey;
import org.bukkit.persistence.PersistentDataContainer;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.io.File;
import java.lang.reflect.Proxy;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicLong;
import java.util.logging.Logger;

import static org.junit.jupiter.api.Assertions.*;

class PaperEquipmentAdapterTest {

    @TempDir
    Path tempDir;

    private File dbFile;
    private DatabaseManager db;
    private ItemRegistry registry;
    private EquipmentRepository equipmentRepo;
    private ItemInstanceRepository itemRepo;
    private CharacterRepository characterRepo;
    private DurabilityDeathLedger deathLedger;
    private final Logger logger = Logger.getLogger("PaperEquipmentAdapterTest");

    @BeforeEach
    void setUp() throws Exception {
        logger.setUseParentHandlers(false);
        dbFile = tempDir.resolve("s2_paper_test.db").toFile();
        db = new DatabaseManager(dbFile, DatabaseManager.m3Migrations(), logger);
        db.initialize();
        registry = ItemConfigLoader.loadFromPaths(
                Path.of("src/main/resources/config/items.yml"),
                Path.of("src/main/resources/config/runes.yml")
        );
        equipmentRepo = new EquipmentRepository();
        itemRepo = new ItemInstanceRepository();
        characterRepo = new CharacterRepository();
        deathLedger = new DurabilityDeathLedger();
    }

    @AfterEach
    void tearDown() {
        if (db != null) {
            db.shutdown();
        }
    }

    @Test
    void paperAssetResolverResolvesMaterialAndModelKeyWithSafeFallback() {
        AssetDescriptor valid = new AssetDescriptor("NETHERITE_SWORD", "ashen:weapons/greatsword_t1", null);
        assertEquals(Material.NETHERITE_SWORD, PaperAssetResolver.resolveMaterial(valid, Material.IRON_SWORD));
        assertEquals(
                new NamespacedKey("ashen", "weapons/greatsword_t1"),
                PaperAssetResolver.resolveModelKey(valid).orElseThrow()
        );

        AssetDescriptor invalidMat = new AssetDescriptor("NOT_A_REAL_MATERIAL", null, null);
        assertEquals(Material.IRON_SWORD, PaperAssetResolver.resolveMaterial(invalidMat, Material.IRON_SWORD));
        assertTrue(PaperAssetResolver.resolveModelKey(invalidMat).isEmpty());
        assertEquals(Material.WOODEN_SWORD, PaperAssetResolver.resolveMaterial((AssetDescriptor) null, Material.WOODEN_SWORD));
    }

    @Test
    void deliveryProofExcludesForeignStaleProtectedAndMalformedData() {
        UUID owner = UUID.randomUUID();
        UUID id = UUID.fromString("abcdef10-4321-4321-8321-432143214321");
        var values = new HashMap<String,Object>();
        values.put("item_owner",owner.toString());
        values.put("character_generation",1L);
        values.put("item_instance_id",id.toString());
        values.put("item_template_id","wpn_vanguard_greatsword");
        values.put("item_revision",0);
        var tags = (PersistentDataContainer)Proxy.newProxyInstance(getClass().getClassLoader(),
                new Class[]{PersistentDataContainer.class},(p,m,a) -> {
                    var k = (NamespacedKey)a[0];
                    assertEquals("ashenrpg",k.getNamespace());
                    var value = values.get(k.getKey());
                    return switch (m.getName()) {
                        case "has" -> value != null && (a.length == 1 ||
                                ((org.bukkit.persistence.PersistentDataType<?,?>)a[1]).getPrimitiveType().isInstance(value));
                        case "get" -> value;
                        default -> throw new AssertionError(m);
                    };
                });
        java.util.function.BooleanSupplier verified = () ->
                PaperAssetResolver.deliveryTags(tags,owner,1,id,"wpn_vanguard_greatsword");
        assertTrue(verified.getAsBoolean());
        for (String key : java.util.List.copyOf(values.keySet())) {
            var original = values.remove(key);
            assertFalse(verified.getAsBoolean(),key);
            values.put(key,(byte)1);
            assertFalse(verified.getAsBoolean(),key);
            values.put(key,original);
        }
        assertFalse(PaperAssetResolver.deliveryTags(tags,UUID.randomUUID(),1,id,"wpn_vanguard_greatsword"));
        assertFalse(PaperAssetResolver.deliveryTags(tags,owner,2,id,"wpn_vanguard_greatsword"));
        assertFalse(PaperAssetResolver.deliveryTags(tags,owner,1,id,"armor_ashen_helmet"));
        values.put("protected",(byte)1);
        assertFalse(verified.getAsBoolean());
        values.remove("protected");
        values.put("item_revision",1);
        assertFalse(verified.getAsBoolean());
        values.put("item_revision",0);
        values.put("item_instance_id",id.toString().toUpperCase(java.util.Locale.ROOT));
        assertFalse(verified.getAsBoolean());
    }

    @Test
    void legacyModelFallbackRequiresMatchingCharacterTemplateAndMaterial() {
        UUID owner = UUID.randomUUID();
        String model = "ashen:weapon/vanguard_greatsword";
        var values = new HashMap<String, Object>();
        values.put("item_owner", owner.toString());
        values.put("character_generation", 1L);
        values.put("item_template_id", "wpn_vanguard_greatsword");
        values.put("item_instance_id", UUID.randomUUID().toString());
        values.put("item_revision", 0);
        var tags = (PersistentDataContainer) Proxy.newProxyInstance(
                getClass().getClassLoader(), new Class[]{PersistentDataContainer.class},
                (proxy, method, args) -> {
                    var key = (NamespacedKey) args[0];
                    assertEquals("ashenrpg", key.getNamespace());
                    return switch (method.getName()) {
                        case "has" -> values.containsKey(key.getKey());
                        case "get" -> values.get(key.getKey());
                        default -> throw new AssertionError(method);
                    };
                });
        assertTrue(PaperAssetResolver.matchesLegacyModel(tags, owner, 1, registry, Material.IRON_SWORD, model));
        assertFalse(PaperAssetResolver.matchesLegacyModel(tags, UUID.randomUUID(), 1, registry, Material.IRON_SWORD, model));
        assertFalse(PaperAssetResolver.matchesLegacyModel(tags, owner, 2, registry, Material.IRON_SWORD, model));
        assertFalse(PaperAssetResolver.matchesLegacyModel(tags, owner, 1, registry, Material.BOW, model));
        assertFalse(PaperAssetResolver.matchesLegacyModel(tags, owner, 1, registry, Material.IRON_SWORD, "minecraft:iron_sword"));
        assertFalse(PaperAssetResolver.matchesLegacyModel(tags, owner, 1, registry, Material.IRON_SWORD, "ashen:weapon/other"));
        values.put("protected", (byte) 1);
        assertFalse(PaperAssetResolver.matchesLegacyModel(tags, owner, 1, registry, Material.IRON_SWORD, model));
        values.remove("protected");
        values.put("item_instance_id", "malformed");
        assertFalse(PaperAssetResolver.matchesLegacyModel(tags, owner, 1, registry, Material.IRON_SWORD, model));
        values.remove("item_owner");
        assertFalse(PaperAssetResolver.matchesLegacyModel(tags, owner, 1, registry, Material.IRON_SWORD, model));
    }

    @Test
    void paperHotbarPdcExtendsWeaponProjectionAndRejectsDuplicatesOrStaleRevisions() {
        var tags = new HashMap<Object, Object>();
        var data = (PersistentDataContainer) Proxy.newProxyInstance(
                getClass().getClassLoader(),
                new Class[]{PersistentDataContainer.class},
                (p, m, a) -> switch (m.getName()) {
                    case "set" -> tags.put(a[0], a[2]);
                    case "get" -> tags.get(a[0]);
                    case "has" -> tags.containsKey(a[0]);
                    default -> throw new AssertionError(m);
                }
        );

        PaperHotbar hotbar = new PaperHotbar("ashenrpg");
        UUID owner = UUID.randomUUID();
        UUID issuance = UUID.randomUUID();
        SkillHotbar.Binding weaponBinding = new SkillHotbar.Binding(owner, 0, "basic_vanguard", issuance);

        UUID instanceId = UUID.randomUUID();
        PaperHotbar.WeaponProjection projection = new PaperHotbar.WeaponProjection(
                instanceId, "vanguard_greatsword", 3,
                new AssetDescriptor("IRON_SWORD", "ashen:weapon/greatsword", null)
        );

        hotbar.stamp(data, weaponBinding, projection);
        assertTrue(hotbar.authentic(data, weaponBinding, projection));

        // Rejects stale revision
        var nextRevision = new PaperHotbar.WeaponProjection(
                instanceId, "vanguard_greatsword", 4,
                new AssetDescriptor("IRON_SWORD", "ashen:weapon/greatsword", null)
        );
        assertFalse(hotbar.authentic(data, weaponBinding, nextRevision));

        // Rejects duplicated/different instanceId
        var dupInstance = new PaperHotbar.WeaponProjection(
                UUID.randomUUID(), "vanguard_greatsword", 3,
                new AssetDescriptor("IRON_SWORD", "ashen:weapon/greatsword", null)
        );
        assertFalse(hotbar.authentic(data, weaponBinding, dupInstance));

        // Rejects unequipped check when weapon PDC tags are still present
        assertFalse(hotbar.authentic(data, weaponBinding));
    }

    @Test
    void durableDeathIdempotencyPreventsDoubleDecrementAcrossRestart() throws Exception {
        UUID playerUuid = UUID.randomUUID();
        CharacterData character = CharacterData.createNew(playerUuid, "survivor", Race.DWARF, 1, 1_000L);
        character.setPlayerClass(PlayerClass.VANGUARD);

        ItemTemplate swordTpl = registry.templatesByWeaponType(WeaponType.LONGSWORD).getFirst();
        ItemTemplate helmTpl = registry.templatesBySlot(EquipmentSlot.HELMET).getFirst();

        ItemInstance sword = ItemInstance.createNew(UUID.randomUUID(), playerUuid, swordTpl, Rarity.RARE);
        ItemInstance helm = ItemInstance.createNew(UUID.randomUUID(), playerUuid, helmTpl, Rarity.COMMON);
        int initialSwordDurability = sword.durability().current();
        int initialHelmDurability = helm.durability().current();

        EquipmentManager equipManager = new EquipmentManager(registry);
        db.executeSyncWithTimeout(conn -> {
            characterRepo.insert(conn, character);
            itemRepo.insert(conn, sword);
            itemRepo.insert(conn, helm);
            equipManager.equip(conn, equipmentRepo, character, EquipmentSlot.WEAPON, sword);
            equipManager.equip(conn, equipmentRepo, character, EquipmentSlot.HELMET, helm);
            return null;
        }, 1_000L);

        SessionKey sessionKey = new SessionKey(playerUuid, 1L);
        AtomicLong deathId = new AtomicLong(42L);
        PaperCombat.Contributions contributions = new PaperCombat.Contributions(k -> deathId.get(), k -> true);

        EquipmentDurabilityExtension ext1 = new EquipmentDurabilityExtension(
                db, equipManager, itemRepo, equipmentRepo, deathLedger, k -> deathId.get(), 10, logger);
        ext1.register(contributions);

        ext1.captureAtDeathClaim(sessionKey);
        contributions.durability(sessionKey);
        // Second call in same session with same deathId -> no-op
        contributions.durability(sessionKey);

        ItemInstance afterFirstDeath = db.executeSyncWithTimeout(
                conn -> itemRepo.findById(conn, sword.instanceId()).orElseThrow(), 1_000L);
        assertEquals(initialSwordDurability - 10, afterFirstDeath.durability().current());
        assertEquals(initialHelmDurability - 10, db.executeSyncWithTimeout(
                conn -> itemRepo.findById(conn, helm.instanceId()).orElseThrow(), 1_000L).durability().current());

        // Simulate full server restart: shutdown DB, reopen DB, new EquipmentManager & PaperCombat.Contributions
        db.shutdown();
        db = new DatabaseManager(dbFile, DatabaseManager.m3Migrations(), logger);
        db.initialize();

        EquipmentManager restartedEquipManager = new EquipmentManager(registry);
        db.executeSyncWithTimeout(conn -> {
            restartedEquipManager.loadFromDatabase(conn, equipmentRepo, itemRepo, playerUuid);
            return null;
        }, 1_000L);

        PaperCombat.Contributions restartedContributions = new PaperCombat.Contributions(k -> deathId.get(), k -> true);
        EquipmentDurabilityExtension ext2 = new EquipmentDurabilityExtension(
                db, restartedEquipManager, itemRepo, equipmentRepo, deathLedger, k -> deathId.get(), 10, logger);
        ext2.register(restartedContributions);

        // Replay the same deathId (42L) after restart -> DurabilityDeathLedger must block double decrement
        SessionKey restartedSession = new SessionKey(playerUuid, 2L);
        ext2.captureAtDeathClaim(restartedSession);
        restartedContributions.durability(restartedSession);

        ItemInstance afterRestartReplay = db.executeSyncWithTimeout(
                conn -> itemRepo.findById(conn, sword.instanceId()).orElseThrow(), 1_000L);
        assertEquals(initialSwordDurability - 10, afterRestartReplay.durability().current());

        // New deathId (43L) -> applies normally
        deathId.set(43L);
        ext2.captureAtDeathClaim(restartedSession);
        restartedContributions.durability(restartedSession);

        ItemInstance afterSecondDeath = db.executeSyncWithTimeout(
                conn -> itemRepo.findById(conn, sword.instanceId()).orElseThrow(), 1_000L);
        assertEquals(initialSwordDurability - 20, afterSecondDeath.durability().current());
    }
}

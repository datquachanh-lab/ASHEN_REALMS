package com.ashenrealms.rpg.items;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.combat.CombatClock;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.combat.TargetKind;
import com.ashenrealms.rpg.config.SkillConfigLoader;
import com.ashenrealms.rpg.database.CharacterRepository;
import com.ashenrealms.rpg.database.DatabaseManager;
import com.ashenrealms.rpg.database.EquipmentRepository;
import com.ashenrealms.rpg.database.ItemInstanceRepository;
import com.ashenrealms.rpg.database.ResourceRepository;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.resources.ResourceManager;
import com.ashenrealms.rpg.resources.ResourceMaxChangePolicy;
import com.ashenrealms.rpg.resources.ResourceRecoveryLog;
import com.ashenrealms.rpg.resources.ResourceType;
import com.ashenrealms.rpg.resources.RetryPolicy;
import com.ashenrealms.rpg.skills.BasicAttackRules;
import com.ashenrealms.rpg.skills.CastArbiter;
import com.ashenrealms.rpg.skills.HitReport;
import com.ashenrealms.rpg.skills.SkillCatalog;
import com.ashenrealms.rpg.skills.SkillDefinition;
import com.ashenrealms.rpg.skills.SkillPhase;
import com.ashenrealms.rpg.skills.SkillPorts;
import com.ashenrealms.rpg.skills.WeaponPowerBridge;
import org.bukkit.configuration.file.YamlConfiguration;
import com.ashenrealms.rpg.stats.CharacterStats;
import com.ashenrealms.rpg.stats.ClassModifierRegistry;
import com.ashenrealms.rpg.stats.RaceModifierRegistry;
import com.ashenrealms.rpg.stats.StatChangeListener;
import com.ashenrealms.rpg.stats.StatConfig;
import com.ashenrealms.rpg.stats.StatManager;
import com.ashenrealms.rpg.stats.StatModifier;
import com.ashenrealms.rpg.stats.StatModifierSource;
import com.ashenrealms.rpg.stats.StatType;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.nio.file.Path;
import java.sql.SQLException;
import java.time.Clock;
import java.time.Instant;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;
import java.util.OptionalLong;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.logging.Logger;

import static org.junit.jupiter.api.Assertions.*;

class EquipmentCombatIntegrationTest {

    @TempDir
    Path tempDir;

    private DatabaseManager db;
    private ItemRegistry registry;
    private EquipmentManager equipmentManager;
    private EquipmentStatProvider statProvider;
    private StatManager statManager;
    private EquipmentRepository equipmentRepo;
    private ItemInstanceRepository itemRepo;
    private CharacterRepository characterRepo;
    private final Logger logger = Logger.getLogger("EquipmentCombatIntegrationTest");

    @BeforeEach
    void setUp() throws Exception {
        logger.setUseParentHandlers(false);
        db = new DatabaseManager(tempDir.resolve("s2_test.db").toFile(), DatabaseManager.m3Migrations(), logger);
        db.initialize();
        registry = ItemConfigLoader.loadFromPaths(
                Path.of("src/main/resources/config/items.yml"),
                Path.of("src/main/resources/config/runes.yml")
        );
        equipmentManager = new EquipmentManager(registry);
        statProvider = new EquipmentStatProvider(equipmentManager);
        statManager = new StatManager(
                StatConfig.defaults(),
                RaceModifierRegistry.blueprintDefaults(),
                ClassModifierRegistry.blueprintDefaults()
        );
        statManager.registerProvider(statProvider);
        equipmentRepo = new EquipmentRepository();
        itemRepo = new ItemInstanceRepository();
        characterRepo = new CharacterRepository();
    }

    @AfterEach
    void tearDown() {
        if (db != null) {
            db.shutdown();
        }
    }

    @Test
    void all28RaceClassCombinationsAndAll12WeaponLinesScaleAcross7TiersAnd6Rarities() {
        assertEquals(7, Race.values().length);
        assertEquals(4, PlayerClass.values().length);
        assertEquals(12, WeaponType.values().length);

        for (PlayerClass playerClass : PlayerClass.values()) {
            List<WeaponType> classLines = WeaponType.forClassId(playerClass.getId());
            assertEquals(3, classLines.size(), "Each class must have 3 weapon lines: " + playerClass);

            for (WeaponType weaponType : classLines) {
                List<ItemTemplate> templates = registry.templatesByWeaponType(weaponType);
                assertFalse(templates.isEmpty(), "Missing template for weapon line " + weaponType);
                ItemTemplate template = templates.getFirst();

                for (Race race : Race.values()) {
                    UUID uuid = UUID.randomUUID();
                    CharacterData character = CharacterData.createNew(uuid, "hero", race, 1, 1_000L);
                    character.setPlayerClass(playerClass);

                    CharacterStats bare = statManager.calculateSnapshotOnly(character);
                    double prevTierPower = 0.0;

                    for (Tier tier : Tier.values()) {
                        double prevRarityPower = 0.0;
                        for (Rarity rarity : Rarity.values()) {
                            ItemInstance weapon = ItemInstance.createNew(UUID.randomUUID(), uuid, template, rarity)
                                    .withTier(tier);
                            EquipmentLoadout loadout = equipmentManager.equip(character, EquipmentSlot.WEAPON, weapon);
                            assertEquals(weapon, loadout.weapon().orElseThrow());

                            CharacterStats equipped = statManager.calculateSnapshotOnly(character);
                            double expectedScaledPower = template.baseWeaponPower() * tier.getMultiplier() * rarity.getMultiplier();
                            assertEquals(expectedScaledPower, template.scaledWeaponPower(tier, rarity), 1e-6);
                            assertTrue(expectedScaledPower > prevRarityPower, "Rarity multiplier must strictly increase weapon power");
                            prevRarityPower = expectedScaledPower;

                            // Verify non-weapon secondary stats on weapon contribute via EQUIPMENT without double-counting weapon power
                            Map<StatType, Double> emitted = new EnumMap<>(StatType.class);
                            for (StatModifier mod : statProvider.getStatModifiers(character)) {
                                assertEquals(StatModifierSource.EQUIPMENT, mod.source());
                                emitted.merge(mod.statType(), mod.value(), Double::sum);
                            }
                            for (Map.Entry<StatType, Double> baseStat : template.baseStats().entrySet()) {
                                double expectedDelta = baseStat.getValue() * tier.getMultiplier() * rarity.getMultiplier();
                                assertEquals(expectedDelta, emitted.getOrDefault(baseStat.getKey(), 0.0), 1e-6);
                                assertTrue(equipped.getFinal(baseStat.getKey()) > bare.getFinal(baseStat.getKey()));
                            }

                            if (rarity == Rarity.COMMON) {
                                assertTrue(expectedScaledPower > prevTierPower);
                                prevTierPower = expectedScaledPower;
                            }
                        }
                    }
                    equipmentManager.invalidate(uuid);
                }
            }
        }
    }

    @Test
    void runesAndSetBonus246AndBrokenZeroingWorkAcrossAll7Slots() {
        UUID uuid = UUID.randomUUID();
        CharacterData character = CharacterData.createNew(uuid, "sentinel", Race.HUMAN, 1, 1_000L);
        character.setPlayerClass(PlayerClass.VANGUARD);

        CharacterStats bare = statManager.calculateSnapshotOnly(character);

        List<ItemTemplate> setTemplates = registry.getTemplates().values().stream()
                .filter(t -> "ashen_sentinel_set".equals(t.setId()))
                .toList();
        assertTrue(setTemplates.size() >= 6, "ashen_sentinel_set must have >= 6 pieces");

        SetDefinition setDef = registry.findSet("ashen_sentinel_set").orElseThrow();
        RuneDefinition ruby = registry.findRune("rune_ruby").orElseThrow();

        // Equip 2 pieces (with 1 socketed rune_ruby:2 on piece 0)
        ItemInstance first = ItemInstance.createNew(UUID.randomUUID(), uuid, setTemplates.get(0), Rarity.RARE)
                .withSockets(new SocketState(1, 0, List.of("rune_ruby:2")));
        ItemInstance second = ItemInstance.createNew(UUID.randomUUID(), uuid, setTemplates.get(1), Rarity.COMMON);

        equipmentManager.equip(character, setTemplates.get(0).slot(), first);
        equipmentManager.equip(character, setTemplates.get(1).slot(), second);

        CharacterStats stats2 = statManager.calculateSnapshotOnly(character);
        double expectedRubyStr = ruby.statBonuses().get(StatType.STR) * 2.0 * Rarity.RARE.getMultiplier();
        double expectedSet2Vit = setDef.activeBonuses(2).getOrDefault(StatType.VIT, 0.0);
        double expectedPieceVit = setTemplates.get(0).scaledStats(Tier.T1, Rarity.RARE).getOrDefault(StatType.VIT, 0.0)
                + setTemplates.get(1).scaledStats(Tier.T1, Rarity.COMMON).getOrDefault(StatType.VIT, 0.0);

        assertEquals(
                bare.getFinal(StatType.STR)
                        + setTemplates.get(0).scaledStats(Tier.T1, Rarity.RARE).getOrDefault(StatType.STR, 0.0)
                        + setTemplates.get(1).scaledStats(Tier.T1, Rarity.COMMON).getOrDefault(StatType.STR, 0.0)
                        + expectedRubyStr
                        + setDef.activeBonuses(2).getOrDefault(StatType.STR, 0.0),
                stats2.getFinal(StatType.STR),
                1e-6
        );
        assertEquals(bare.getFinal(StatType.VIT) + expectedPieceVit + expectedSet2Vit, stats2.getFinal(StatType.VIT), 1e-6);

        // Equip pieces 3..4 -> 4-piece bonus
        for (int i = 2; i < 4; i++) {
            ItemTemplate tpl = setTemplates.get(i);
            equipmentManager.equip(character, tpl.slot(), ItemInstance.createNew(UUID.randomUUID(), uuid, tpl, Rarity.COMMON));
        }
        CharacterStats stats4 = statManager.calculateSnapshotOnly(character);
        assertTrue(stats4.getFinal(StatType.DEF) > stats2.getFinal(StatType.DEF));

        // Equip pieces 5..6 -> 6-piece bonus (adds VIT + CRIT)
        for (int i = 4; i < 6; i++) {
            ItemTemplate tpl = setTemplates.get(i);
            equipmentManager.equip(character, tpl.slot(), ItemInstance.createNew(UUID.randomUUID(), uuid, tpl, Rarity.COMMON));
        }
        CharacterStats stats6 = statManager.calculateSnapshotOnly(character);
        assertTrue(stats6.getFinal(StatType.VIT) > stats4.getFinal(StatType.VIT));
        assertTrue(stats6.getFinal(StatType.CRIT) > stats4.getFinal(StatType.CRIT));

        // Break piece 0 -> contributes 0 base stats, 0 rune stats, and drops set count from 6 to 5 (losing 6-piece bonus)
        ItemInstance brokenFirst = first.withDurability(first.durability().withDamage(first.durability().max()));
        assertTrue(brokenFirst.isBroken());
        equipmentManager.syncUpdatedItemInLoadout(uuid, brokenFirst);
        CharacterStats statsBroken = statManager.calculateSnapshotOnly(character);
        assertTrue(statsBroken.getFinal(StatType.VIT) < stats6.getFinal(StatType.VIT));
        assertTrue(statsBroken.getFinal(StatType.STR) < stats6.getFinal(StatType.STR));
    }

    @Test
    void hypotheticalPreviewNeverMutatesDbLoadoutCacheOrListeners() throws SQLException {
        UUID uuid = UUID.randomUUID();
        CharacterData character = CharacterData.createNew(uuid, "previewer", Race.HIGH_ELF, 1, 1_000L);
        character.setPlayerClass(PlayerClass.ARCANIST);

        ItemTemplate staffTpl = registry.templatesByWeaponType(WeaponType.STAFF).getFirst();
        ItemInstance mythicStaff = ItemInstance.createNew(UUID.randomUUID(), uuid, staffTpl, Rarity.MYTHIC).withTier(Tier.T7);

        db.executeSyncWithTimeout(conn -> {
            characterRepo.insert(conn, character);
            itemRepo.insert(conn, mythicStaff);
            return null;
        }, 1_000L);

        AtomicInteger listenerCalls = new AtomicInteger();
        StatChangeListener listener = (id, prev, curr) -> listenerCalls.incrementAndGet();
        statManager.registerListener(listener);

        CharacterStats cachedBefore = statManager.recalculate(character);
        int callsBefore = listenerCalls.get();
        EquipmentLoadout loadoutBefore = equipmentManager.getLoadout(uuid);
        assertTrue(loadoutBefore.isEmpty());

        CharacterStats previewStats = equipmentManager.previewEquip(character, EquipmentSlot.WEAPON, mythicStaff, statManager);

        // Preview reflects mythic T7 staff stats
        assertTrue(previewStats.getFinal(StatType.INT) > cachedBefore.getFinal(StatType.INT));
        // Zero mutations: listener not fired, cache unchanged, loadout unchanged, DB player_equipment empty
        assertEquals(callsBefore, listenerCalls.get());
        assertSame(cachedBefore, statManager.getStats(uuid).orElseThrow());
        assertEquals(0L, equipmentManager.getLoadout(uuid).revision());
        assertTrue(equipmentManager.getLoadout(uuid).isEmpty());
        Map<EquipmentSlot, UUID> dbEquipped = db.executeSyncWithTimeout(
                conn -> equipmentRepo.findEquippedByOwner(conn, uuid), 1_000L);
        assertTrue(dbEquipped.isEmpty());
    }

    @Test
    void clampCurrentPreservesRatioWithoutOverfillWhenEquippingAndUnequipping() {
        StatConfig hpScalingConfig = new StatConfig(
                StatConfig.defaults().getBaseStats(),
                StatConfig.defaults().getBaseResources(),
                StatConfig.defaults().getPerLevelStatGrowth(),
                10.0, 5.0, 5.0, 2.0,
                ResourceMaxChangePolicy.CLAMP_CURRENT
        );
        StatManager hpStatManager = new StatManager(
                hpScalingConfig,
                RaceModifierRegistry.blueprintDefaults(),
                ClassModifierRegistry.blueprintDefaults()
        );
        hpStatManager.registerProvider(statProvider);

        UUID uuid = UUID.randomUUID();
        CharacterData character = CharacterData.createNew(uuid, "clamper", Race.DWARF, 1, 1_000L);
        character.setPlayerClass(PlayerClass.VANGUARD);

        ResourceManager resources = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT,
                db,
                new ResourceRepository(),
                logger,
                Clock.fixed(Instant.ofEpochMilli(10_000L), ZoneOffset.UTC),
                RetryPolicy.defaults(),
                new ResourceRecoveryLog(tempDir.resolve("res_recovery.log"), logger)
        );
        hpStatManager.registerListener((id, prev, next) -> resources.syncMaxResources(id, next));

        CharacterStats baseStats = hpStatManager.recalculate(character);
        resources.initializeOrSync(uuid, baseStats);
        double baseMaxHp = baseStats.getMaxResource(ResourceType.HP);
        double halfHp = baseMaxHp * 0.5;
        resources.applyLossUpToCurrent(uuid, ResourceType.HP, baseMaxHp - halfHp);
        assertEquals(halfHp, resources.getCurrent(uuid, ResourceType.HP), 1e-6);

        // Equip high-VIT chestplate -> maxHp increases, current HP stays at halfHp (not refilled!)
        ItemTemplate chestTpl = registry.templatesBySlot(EquipmentSlot.CHESTPLATE).getFirst();
        ItemInstance mythicChest = ItemInstance.createNew(UUID.randomUUID(), uuid, chestTpl, Rarity.MYTHIC).withTier(Tier.T7);
        equipmentManager.equip(character, EquipmentSlot.CHESTPLATE, mythicChest);
        CharacterStats boostedStats = hpStatManager.recalculate(character);
        assertTrue(boostedStats.getMaxResource(ResourceType.HP) > baseMaxHp);
        assertEquals(halfHp, resources.getCurrent(uuid, ResourceType.HP), 1e-6);

        // Refill to new max, then unequip -> current HP clamps down to baseMaxHp
        resources.restore(uuid, ResourceType.HP, boostedStats.getMaxResource(ResourceType.HP));
        assertEquals(boostedStats.getMaxResource(ResourceType.HP), resources.getCurrent(uuid, ResourceType.HP), 1e-6);

        equipmentManager.unequip(uuid, EquipmentSlot.CHESTPLATE);
        hpStatManager.recalculate(character);
        assertEquals(baseMaxHp, resources.getCurrent(uuid, ResourceType.HP), 1e-6);
    }

    @Test
    void weaponPowerBridgeCoversAll6StatesDeniesInvalidBeforeSideEffectsAndRepairsDomain() throws SQLException {
        UUID playerUuid = UUID.randomUUID();
        CharacterData vanguard = CharacterData.createNew(playerUuid, "knight", Race.HUMAN, 1, 1_000L);
        vanguard.setPlayerClass(PlayerClass.VANGUARD);
        vanguard.setLevel(10);

        ItemTemplate greatswordTpl = registry.templatesByWeaponType(WeaponType.GREATSWORD).getFirst();
        ItemTemplate staffTpl = registry.templatesByWeaponType(WeaponType.STAFF).getFirst();

        WeaponPowerBridge bridge = new WeaponPowerBridge(equipmentManager, registry);
        SkillCatalog testCatalog = SkillConfigLoader.load(
                YamlConfiguration.loadConfiguration(Path.of("src/main/resources/config/skills.yml").toFile()));
        SkillDefinition basicVanguard = testCatalog.get("basic_vanguard");
        SkillDefinition basicArcanist = testCatalog.get("basic_arcanist");
        SkillDefinition tutorialBlade = new SkillDefinition(
                "tutorial_blade", SkillDefinition.OwnerType.CLASS, "", 1, basicVanguard.behavior(),
                SkillDefinition.Resource.NONE, 0, basicVanguard.cooldownSec(), 0, 0, 0, 1, 1,
                "STR", "PHYSICAL", 8, 1, basicVanguard.range(), 0, 0,
                false, false, false, false, false, basicVanguard.phases(), Map.of());

        SkillPorts.Life life = new SkillPorts.Life(new SessionKey(playerUuid, 1L), 1L, UUID.randomUUID());
        SkillPorts.Actor actor = new SkillPorts.Actor(life, "vanguard", "human", 10, 100, 200, 0, Map.of("STR", 20.0));
        double unequippedPower = BasicAttackRules.weaponPower(10);

        // 1. LEGACY
        assertEquals(WeaponPowerBridge.WeaponState.LEGACY, WeaponPowerBridge.legacy().resolve(actor, basicVanguard).state());
        assertEquals(unequippedPower, WeaponPowerBridge.legacy().resolve(actor, basicVanguard).weaponPower(), 1e-6);

        // 2. TUTORIAL
        var tutorialRes = bridge.resolve(actor, tutorialBlade);
        assertEquals(WeaponPowerBridge.WeaponState.TUTORIAL, tutorialRes.state());
        assertEquals(unequippedPower, tutorialRes.weaponPower(), 1e-6);
        assertTrue(tutorialRes.allowed());

        // 3. UNEQUIPPED
        var unequippedRes = bridge.resolve(actor, basicVanguard);
        assertEquals(WeaponPowerBridge.WeaponState.UNEQUIPPED, unequippedRes.state());
        assertEquals(unequippedPower, unequippedRes.weaponPower(), 1e-6);
        assertTrue(unequippedRes.allowed());

        // 4. EQUIPPED_VALID
        ItemInstance sword = ItemInstance.createNew(UUID.randomUUID(), playerUuid, greatswordTpl, Rarity.EPIC).withTier(Tier.T4);
        db.executeSyncWithTimeout(conn -> {
            characterRepo.insert(conn, vanguard);
            itemRepo.insert(conn, sword);
            return null;
        }, 1_000L);
        equipmentManager.equip(vanguard, EquipmentSlot.WEAPON, sword);
        var validRes = bridge.resolve(actor, basicVanguard);
        assertEquals(WeaponPowerBridge.WeaponState.EQUIPPED_VALID, validRes.state());
        assertEquals(greatswordTpl.scaledWeaponPower(Tier.T4, Rarity.EPIC), validRes.weaponPower(), 1e-6);
        assertTrue(validRes.allowed());

        // Verify EquipmentStatProvider does NOT double-count Weapon Power into EQUIPMENT modifiers
        for (StatModifier mod : statProvider.getStatModifiers(vanguard)) {
            assertEquals(StatModifierSource.EQUIPMENT, mod.source());
            assertFalse(mod.id().contains("weapon_power"));
        }

        // 5. BROKEN (durability == 0) -> strictly <= UNEQUIPPED
        ItemInstance brokenSword = sword.withDurability(sword.durability().withDamage(sword.durability().max()));
        db.executeSyncWithTimeout(conn -> itemRepo.updateWithRevision(conn, brokenSword, sword.revision()), 1_000L);
        equipmentManager.syncUpdatedItemInLoadout(playerUuid, brokenSword);
        var brokenRes = bridge.resolve(actor, basicVanguard);
        assertEquals(WeaponPowerBridge.WeaponState.BROKEN, brokenRes.state());
        assertTrue(brokenRes.weaponPower() <= unequippedRes.weaponPower());
        assertEquals(0.0, brokenRes.weaponPower(), 1e-6);

        // Domain repair restoration -> restores durability to max, bumps revision, restores EQUIPPED_VALID power
        ItemInstance repairedSword = db.executeSyncWithTimeout(
                conn -> equipmentManager.repairItem(conn, itemRepo, playerUuid, brokenSword.instanceId()),
                1_000L
        );
        assertFalse(repairedSword.isBroken());
        assertEquals(repairedSword.durability().max(), repairedSword.durability().current());
        assertEquals(brokenSword.revision() + 1, repairedSword.revision());
        var repairedRes = bridge.resolve(actor, basicVanguard);
        assertEquals(WeaponPowerBridge.WeaponState.EQUIPPED_VALID, repairedRes.state());
        assertEquals(greatswordTpl.scaledWeaponPower(Tier.T4, Rarity.EPIC), repairedRes.weaponPower(), 1e-6);

        // 6. INVALID (e.g. class mismatch via mismatched actor profession or unowned item) -> denied before side effects
        ItemInstance arcanistStaff = ItemInstance.createNew(UUID.randomUUID(), playerUuid, staffTpl, Rarity.COMMON);
        assertThrows(IllegalArgumentException.class, () -> equipmentManager.equip(vanguard, EquipmentSlot.WEAPON, arcanistStaff));
        // Simulate actor with wrong profession vs equipped sword
        SkillPorts.Actor wrongClassActor = new SkillPorts.Actor(life, "arcanist", "human", 10, 100, 200, 0, Map.of("STR", 20.0));
        var invalidRes = bridge.resolve(wrongClassActor, basicArcanist);
        assertEquals(WeaponPowerBridge.WeaponState.INVALID, invalidRes.state());
        assertFalse(invalidRes.allowed());
        assertEquals(0.0, invalidRes.weaponPower(), 1e-6);

        // Verify CastArbiter denies INVALID before reserving resources or starting cooldowns
        AtomicInteger reserveCalls = new AtomicInteger();
        AtomicInteger hitCalls = new AtomicInteger();
        SkillPorts.WorldPort worldPort = new SkillPorts.WorldPort() {
            public boolean current(SkillPorts.Life l) { return true; }
            public SkillPorts.Life lifeOf(UUID target) { return life; }
            public OptionalLong lastSuccessfulDodge(SkillPorts.Life l) { return OptionalLong.empty(); }
            public SkillPorts.Blink blinkDestination(SkillPorts.Life l, double range) { return new SkillPorts.Blink(true, true, true, 0); }
            public List<SkillPorts.Target> enemies(SkillPorts.Cast cast, SkillPhase.Kind phase, int ordinal, double range, double radius, double angle) { return List.of(); }
            public SkillPorts.Target self(SkillPorts.Actor a) { return new SkillPorts.Target(playerUuid, TargetKind.PLAYER, "human", 0, 0, 200, 1, 0); }
            public boolean partyAvailable(SkillPorts.Life owner) { return false; }
            public List<SkillPorts.Target> partyMembers(SkillPorts.Life owner) { return List.of(); }
            public double distance(UUID first, UUID second) { return 0; }
            public double hpFraction(UUID id) { return 1; }
            public double critRoll() { return 1; }
            public boolean stunned(UUID id) { return false; }
            public boolean inGroundZone(SkillPorts.Cast cast, UUID recipient, int pulse) { return false; }
            public boolean liveTarget(UUID id, UUID world) { return true; }
        };
        SkillPorts.Ledger ledger = new SkillPorts.Ledger() {
            public boolean reserve(SkillPorts.Life l, UUID token, SkillDefinition.Resource type, long quote) {
                reserveCalls.incrementAndGet();
                return true;
            }
            public void settle(UUID token, double charge) {}
            public void restore(UUID target, SkillDefinition.Resource resource, double amount) {}
        };
        SkillPorts.Sink sink = new SkillPorts.Sink() {
            public HitReport hit(SkillPorts.Impact impact) {
                hitCalls.incrementAndGet();
                return new HitReport(impact.id(), impact.cast().skill().id(), true, impact.cast().life().id(),
                        TargetKind.MOB, impact.element(), false, false, false, impact.crit(),
                        impact.damage(), impact.poise(), null, false);
            }
            public double control(SkillPorts.Cast cast, SkillPorts.Target target, SkillPorts.Effect control, double amount, double requestedSeconds) { return 0; }
            public void bossControl(SkillPorts.Cast cast, SkillPorts.Target target, SkillPorts.Effect control, double skillPoise) {}
            public void cleanse(SkillPorts.Cast cast, UUID target, List<String> oldestFirst) {}
            public void effect(SkillPorts.Cast cast, UUID target, SkillPorts.Effect kind, double magnitude, double seconds) {}
            public void shield(SkillPorts.Cast cast, UUID target, UUID grantId, double amount, double seconds) {}
        };

        try (CastArbiter arbiter = new CastArbiter(CombatClock.system(), testCatalog, worldPort, ledger, sink)) {
            arbiter.setWeaponPowerBridge(bridge);
            assertTrue(arbiter.start(wrongClassActor, 1, "basic_arcanist").isEmpty());
            assertEquals(0, reserveCalls.get(), "INVALID weapon must be denied before ledger.reserve");
            assertEquals(0, hitCalls.get(), "INVALID weapon must be denied before sink.hit");
            assertEquals(0L, arbiter.remaining(playerUuid, "basic_arcanist"), "INVALID weapon must not trigger cooldown");
        }
    }

    @Test
    void tierEligibilityRejectsIneligibleTierAndAcceptsEligibleTier() {
        EquipmentManager floorGated = new EquipmentManager(registry, EquipmentManager.TierEligibilityPolicy.BY_FLOOR);
        UUID uuid = UUID.randomUUID();
        CharacterData character = CharacterData.createNew(uuid, "climber", Race.SERAPHIM, 2, 1_000L);
        character.setPlayerClass(PlayerClass.WARDEN);

        ItemTemplate maceTpl = registry.templatesByWeaponType(WeaponType.TOWER_MACE).getFirst();
        ItemInstance tier2 = ItemInstance.createNew(UUID.randomUUID(), uuid, maceTpl, Rarity.COMMON).withTier(Tier.T2);
        ItemInstance tier4 = ItemInstance.createNew(UUID.randomUUID(), uuid, maceTpl, Rarity.COMMON).withTier(Tier.T4);

        assertDoesNotThrow(() -> floorGated.equip(character, EquipmentSlot.WEAPON, tier2));
        assertThrows(IllegalArgumentException.class, () -> floorGated.equip(character, EquipmentSlot.WEAPON, tier4));
    }
}

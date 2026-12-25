package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.character.CharacterManager;
import com.ashenrealms.rpg.character.ProgressionRuleConfig;
import com.ashenrealms.rpg.character.SelectionResult;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.combat.CombatClock;
import com.ashenrealms.rpg.combat.CombatLife;
import com.ashenrealms.rpg.combat.DodgeMovement;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.config.SkillConfigLoader;
import com.ashenrealms.rpg.database.CharacterRepository;
import com.ashenrealms.rpg.database.DatabaseManager;
import com.ashenrealms.rpg.database.EquipmentRepository;
import com.ashenrealms.rpg.database.ItemInstanceRepository;
import com.ashenrealms.rpg.gui.GuiManager;
import com.ashenrealms.rpg.items.EquipmentManager;
import com.ashenrealms.rpg.items.EquipmentSlot;
import com.ashenrealms.rpg.items.EquipmentStatProvider;
import com.ashenrealms.rpg.items.ItemConfigLoader;
import com.ashenrealms.rpg.items.ItemInstance;
import com.ashenrealms.rpg.items.ItemRegistry;
import com.ashenrealms.rpg.items.Rarity;
import com.ashenrealms.rpg.items.Tier;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.resources.ResourceManager;
import com.ashenrealms.rpg.resources.ResourceMaxChangePolicy;
import com.ashenrealms.rpg.resources.ResourceType;
import com.ashenrealms.rpg.skills.SkillCatalog;
import com.ashenrealms.rpg.skills.SkillPorts;
import com.ashenrealms.rpg.skills.WeaponPowerBridge;
import com.ashenrealms.rpg.stats.CharacterStats;
import com.ashenrealms.rpg.stats.ClassModifierRegistry;
import com.ashenrealms.rpg.stats.RaceModifierRegistry;
import com.ashenrealms.rpg.stats.StatConfig;
import com.ashenrealms.rpg.stats.StatManager;
import com.ashenrealms.rpg.stats.StatType;
import org.bukkit.configuration.file.YamlConfiguration;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.time.Clock;
import java.time.Instant;
import java.time.ZoneOffset;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicLong;
import java.util.logging.Logger;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * Phase 7 Integration Regression for M3-RUNTIME-003 (Dash) and M3-RUNTIME-004 (Skills & Equipment Join Hydration).
 */
class M3RuntimeIntegrationHardeningTest {

    private static final Clock FIXED_CLOCK = Clock.fixed(Instant.parse("2026-12-06T08:45:00Z"), ZoneOffset.UTC);

    @TempDir
    Path tempDir;

    private DatabaseManager db;
    private CharacterManager charManager;
    private StatManager statManager;
    private ResourceManager resourceManager;
    private ItemRegistry itemRegistry;
    private EquipmentManager equipmentManager;
    private EquipmentRepository equipmentRepo;
    private ItemInstanceRepository itemRepo;
    private SkillCatalog skillCatalog;

    @BeforeEach
    void setUp() throws Exception {
        Logger logger = Logger.getLogger("m3-runtime-int");
        logger.setUseParentHandlers(false);
        db = new DatabaseManager(tempDir.resolve("runtime_int.db").toFile(), DatabaseManager.m3Migrations(), logger);
        db.initialize();

        CharacterRepository charRepo = new CharacterRepository(FIXED_CLOCK);
        charManager = CharacterManager.open(db, charRepo, ProgressionRuleConfig.defaults(), logger, tempDir.resolve("char_rec"));
        try (InputStream items = getClass().getClassLoader().getResourceAsStream("config/items.yml");
             InputStream runes = getClass().getClassLoader().getResourceAsStream("config/runes.yml");
             InputStream skills = getClass().getClassLoader().getResourceAsStream("config/skills.yml")) {
            itemRegistry = ItemConfigLoader.loadFromStreams(items, runes);
            skillCatalog = SkillConfigLoader.load(
                    YamlConfiguration.loadConfiguration(new InputStreamReader(skills, StandardCharsets.UTF_8)));
        }

        equipmentManager = new EquipmentManager(itemRegistry);
        equipmentRepo = new EquipmentRepository(FIXED_CLOCK);
        itemRepo = new ItemInstanceRepository();
        statManager = new StatManager(
                StatConfig.defaults(),
                RaceModifierRegistry.blueprintDefaults(),
                ClassModifierRegistry.blueprintDefaults()
        );
        statManager.registerProvider(new EquipmentStatProvider(equipmentManager));
        resourceManager = new ResourceManager(ResourceMaxChangePolicy.CLAMP_CURRENT);
    }

    @AfterEach
    void tearDown() {
        if (db != null) {
            db.shutdown();
        }
    }

    @Test
    void combatWorldsConfigEnablesDefaultWorldWhilePreservingEmptyFallbackContract() {
        assertFalse(PaperCombat.managedWorld("world", List.of()));
        assertTrue(PaperCombat.managedWorld("floor_01_valthera", List.of()));
        assertTrue(PaperCombat.managedWorld("world", List.of("world", "floor_01_valthera")));
    }

    @Test
    void dashSwapAndDoubleShiftConsumeStaminaAndRespectWorldEligibility() {
        AtomicLong nanos = new AtomicLong(1_000_000_000L);
        CombatClock clock = new CombatClock(nanos::get);
        UUID player = UUID.nameUUIDFromBytes("DashTester".getBytes(StandardCharsets.UTF_8));
        long epoch = charManager.sessions().beginSession(player).sessionEpoch();
        SessionKey key = new SessionKey(player, epoch);
        CharacterData data = new CharacterData(player, "DashTester", Race.DRAKARI, PlayerClass.VANGUARD, 50, 0, 7, 0, null, true, 1L, 1L);
        CharacterStats stats = statManager.recalculate(data, epoch);
        resourceManager.initializeOrSync(player, stats);

        CombatLife life = new CombatLife(charManager.sessions(), resourceManager, clock);
        assertTrue(life.enter(key));

        // 1. Unmanaged world -> SkillHotbar.swap does NOT run dodge
        AtomicBoolean dodged = new AtomicBoolean(false);
        assertTrue(SkillHotbar.swap(false, 0, false, true, () -> dodged.set(true)));
        assertFalse(dodged.get());

        // 2. Managed world -> F-swap triggers DodgeMovement & consumes 25 STA
        double staBefore = resourceManager.getCurrent(player, ResourceType.STA);
        assertTrue(SkillHotbar.swap(false, 0, true, true, () -> DodgeMovement.apply(
                life, key, false, stats.getFinal(StatType.AGI), new DodgeMovement.Body() {
                    public double yaw() { return 0; }
                    public double vertical() { return 0; }
                    public boolean grounded() { return true; }
                    public float fallDistance() { return 0; }
                    public void setVelocity(CombatLife.Motion m) {}
                    public void setFallDistance(float v) {}
                })));
        assertEquals(staBefore - 25.0, resourceManager.getCurrent(player, ResourceType.STA), 0.01);
        assertTrue(life.immuneFrame(key));

        // 3. Double-tap Shift after cooldown triggers dodge
        nanos.addAndGet(2_000_000_000L);
        assertFalse(life.pressShift(key));
        nanos.addAndGet(100_000_000L);
        assertTrue(life.pressShift(key));
    }

    @Test
    void playerConnectionJoinHydratesEquippedItemsAndUnlocksWeaponPowerAndSevenHotbarSkills() throws Exception {
        UUID player = UUID.nameUUIDFromBytes("SkillEquipTester".getBytes(StandardCharsets.UTF_8));
        assertTrue(charManager.loadPlayer(player, "AshenTester1").get(5, TimeUnit.SECONDS).isEmpty());
        assertEquals(SelectionResult.SUCCESS, charManager.selectRace(player, "AshenTester1", Race.DRAKARI).get(5, TimeUnit.SECONDS));
        assertTrue(charManager.setTutorialCompleted(player, true).get(5, TimeUnit.SECONDS));
        assertEquals(SelectionResult.SUCCESS, charManager.selectClass(player, PlayerClass.VANGUARD).get(5, TimeUnit.SECONDS));

        ItemInstance t7Warhammer = ItemInstance.createNew(
                UUID.randomUUID(), player, itemRegistry.requireTemplate("wpn_vanguard_warhammer"), Rarity.MYTHIC)
                .withTier(Tier.T7);
        db.executeSyncWithTimeout(conn -> {
            itemRepo.insert(conn, t7Warhammer);
            equipmentRepo.equip(conn, player, EquipmentSlot.WEAPON, t7Warhammer.instanceId());
            return null;
        }, 2000L);

        // Simulate fresh login via PlayerConnectionListener.completeJoinAsync
        equipmentManager.invalidate(player);
        statManager.invalidate(player);
        long epoch = charManager.sessions().beginSession(player).sessionEpoch();

        PlayerConnectionListener listener = new PlayerConnectionListener(
                null, charManager, null,
                statManager, resourceManager, db, equipmentManager, equipmentRepo, itemRepo);
        var joinResult = listener.completeJoinAsync(
                player, "AshenTester1", epoch, () -> true
        ).get(5, TimeUnit.SECONDS);

        assertEquals(PlayerConnectionListener.JoinOutcome.LOADED, joinResult.outcome());
        assertEquals(t7Warhammer.instanceId(),
                equipmentManager.getLoadout(player).weapon().orElseThrow().instanceId(),
                "Join must hydrate persisted equipment from SQLite V3 into EquipmentManager");

        // WeaponPowerBridge resolves EQUIPPED_VALID T7 Mythic Warhammer
        WeaponPowerBridge bridge = new WeaponPowerBridge(equipmentManager, itemRegistry);
        SkillPorts.Actor actor = new SkillPorts.Actor(
                new SkillPorts.Life(new SessionKey(player, epoch), 1L, UUID.randomUUID()),
                "vanguard", "drakari", 50, 100.0, 100.0, 100.0, Map.of());
        var res = bridge.resolve(actor, skillCatalog.get("basic_vanguard"));
        assertEquals(WeaponPowerBridge.WeaponState.EQUIPPED_VALID, res.state());
        assertTrue(res.allowed());
        assertTrue(res.weaponPower() > 80.0);

        // Verify all 7 Hotbar bindings & Left/Right click admission rules
        SkillHotbar hotbar = new SkillHotbar(skillCatalog);
        SkillHotbar.Input input = new SkillHotbar.Input();
        UUID issuance = UUID.randomUUID();
        for (int slot = 0; slot < 7; slot++) {
            SkillHotbar.Binding b = hotbar.binding(player, issuance, "drakari", "vanguard", slot);
            assertNotNull(b, "Missing skill binding for slot " + (slot + 1));
            boolean isLeftRequired = (slot == 0);
            assertTrue(input.admit(100 + slot, player, slot, isLeftRequired, true, b, true));
            assertFalse(input.admit(200 + slot, player, slot, !isLeftRequired, true, b, true));
        }
    }
}

package com.ashenrealms.rpg.items;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.crafting.CraftingRecipe;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.resources.ResourceType;
import com.ashenrealms.rpg.skills.BasicAttackRules;
import com.ashenrealms.rpg.skills.SkillBehaviorId;
import com.ashenrealms.rpg.skills.SkillCatalog;
import com.ashenrealms.rpg.skills.SkillDefinition;
import com.ashenrealms.rpg.skills.SkillPhase;
import com.ashenrealms.rpg.skills.SkillPorts;
import com.ashenrealms.rpg.skills.WeaponPowerBridge;
import com.ashenrealms.rpg.stats.CharacterStats;
import com.ashenrealms.rpg.stats.ClassModifierRegistry;
import com.ashenrealms.rpg.stats.DamageCalculator;
import com.ashenrealms.rpg.stats.DamageInput;
import com.ashenrealms.rpg.stats.DamageType;
import com.ashenrealms.rpg.stats.RaceModifierRegistry;
import com.ashenrealms.rpg.stats.StatConfig;
import com.ashenrealms.rpg.stats.StatManager;
import com.ashenrealms.rpg.stats.StatType;
import org.junit.jupiter.api.Test;
import org.yaml.snakeyaml.Yaml;

import java.io.InputStream;
import java.util.ArrayList;
import java.util.EnumMap;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.UUID;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * Task 2: Comprehensive M3 Combat Balance Revalidation across all 28 Race x Class combinations,
 * all 12 weapon lines, Early/Mid/Late stages, Basic Attack vs Full Skill Rotation ST/AoE DPS,
 * EHP, TTK, Healing, Shield, Poise, and Resource Economy.
 */
class M3BalanceRevalidationTest {

    private record StageProfile(String label, int level, Tier tier, Rarity rarity, double dummyHp, int sockets, boolean fullSet) {}

    @Test
    void validateFull28CombinationsAnd12WeaponLines() throws Exception {
        ItemRegistry registry;
        try (InputStream items = getClass().getClassLoader().getResourceAsStream("config/items.yml");
             InputStream runes = getClass().getClassLoader().getResourceAsStream("config/runes.yml")) {
            registry = ItemConfigLoader.loadFromStreams(items, runes);
        }
        SkillCatalog catalog = loadSkillsPureJava();

        List<StageProfile> stages = List.of(
                new StageProfile("EARLY", 5, Tier.T1, Rarity.COMMON, 400.0, 0, false),
                new StageProfile("MID", 25, Tier.T4, Rarity.RARE, 2000.0, 1, false),
                new StageProfile("LATE", 50, Tier.T7, Rarity.MYTHIC, 6000.0, 2, true)
        );

        EquipmentManager eqMgr = new EquipmentManager(registry);
        StatManager statMgr = new StatManager(
                StatConfig.defaults(),
                RaceModifierRegistry.blueprintDefaults(),
                ClassModifierRegistry.blueprintDefaults()
        );
        statMgr.registerProvider(new EquipmentStatProvider(eqMgr));
        WeaponPowerBridge bridge = new WeaponPowerBridge(eqMgr, registry);
        DamageCalculator calc = new DamageCalculator();

        // 1. Validate all 12 weapon lines at T1 Common / T4 Rare / T7 Mythic
        int weaponCount = 0;
        for (PlayerClass pc : PlayerClass.values()) {
            List<ItemTemplate> weapons = registry.getTemplates().values().stream()
                    .filter(t -> t.slot() == EquipmentSlot.WEAPON && t.allowedClasses().contains(pc.getId()))
                    .toList();
            assertEquals(3, weapons.size(), "Expected 3 weapon lines for " + pc);
            for (ItemTemplate wpn : weapons) {
                weaponCount++;
                double p1 = wpn.baseWeaponPower() * Tier.T1.getMultiplier() * Rarity.COMMON.getMultiplier();
                double p4 = wpn.baseWeaponPower() * Tier.T4.getMultiplier() * Rarity.RARE.getMultiplier();
                double p7 = wpn.baseWeaponPower() * Tier.T7.getMultiplier() * Rarity.MYTHIC.getMultiplier();
                assertTrue(p1 > 0 && p4 > p1 && p7 > p4);
                System.out.printf(Locale.US, "[M3-WEAPON-12] class=%s line=%s id=%s t1_common=%.2f t4_rare=%.2f t7_mythic=%.2f%n",
                        pc.getId(), wpn.weaponType(), wpn.templateId(), p1, p4, p7);
            }
        }
        assertEquals(12, weaponCount);

        Map<PlayerClass, String> weaponByClass = Map.of(
                PlayerClass.VANGUARD, "wpn_vanguard_greatsword",
                PlayerClass.ARCANIST, "wpn_arcanist_staff",
                PlayerClass.RANGER, "wpn_ranger_longbow",
                PlayerClass.WARDEN, "wpn_warden_tower_mace"
        );
        List<String> armorAndAccIds = List.of(
                "armor_ashen_helmet", "armor_ashen_chestplate", "armor_ashen_leggings",
                "armor_ashen_boots", "acc_ashen_ring", "acc_ashen_amulet"
        );

        Map<PlayerClass, List<Double>> lateBasicDps = new EnumMap<>(PlayerClass.class);
        Map<PlayerClass, List<Double>> lateRotStDps = new EnumMap<>(PlayerClass.class);
        Map<PlayerClass, List<Double>> lateRotAoeDps = new EnumMap<>(PlayerClass.class);
        Map<PlayerClass, List<Double>> lateEhp = new EnumMap<>(PlayerClass.class);
        for (PlayerClass pc : PlayerClass.values()) {
            lateBasicDps.put(pc, new ArrayList<>());
            lateRotStDps.put(pc, new ArrayList<>());
            lateRotAoeDps.put(pc, new ArrayList<>());
            lateEhp.put(pc, new ArrayList<>());
        }

        int combos = 0;
        for (Race race : Race.values()) {
            for (PlayerClass pc : PlayerClass.values()) {
                combos++;
                UUID uuid = UUID.nameUUIDFromBytes(("bal-full-" + race + "-" + pc).getBytes());
                String wpnId = weaponByClass.get(pc);
                String offRune = (pc == PlayerClass.ARCANIST) ? "rune_sapphire" : "rune_ruby";
                String defRune = (pc == PlayerClass.WARDEN) ? "rune_diamond" : "rune_emerald";

                for (StageProfile st : stages) {
                    eqMgr.invalidate(uuid);
                    CharacterData data = new CharacterData(uuid, "Bal", race, pc, st.level(), 0L, 1, 0L, null, true, 1L, 1L);

                    ItemTemplate wpnTpl = registry.requireTemplate(wpnId);
                    eqMgr.equip(data, EquipmentSlot.WEAPON, mkItem(uuid, wpnTpl, st.rarity(), st.tier(), st.sockets(), offRune));
                    if (st.fullSet()) {
                        for (int idx = 0; idx < armorAndAccIds.size(); idx++) {
                            ItemTemplate pieceTpl = registry.requireTemplate(armorAndAccIds.get(idx));
                            String rune = idx < 2 ? defRune : (idx == 2 ? "rune_topaz" : (idx == 3 ? "rune_amethyst" : offRune));
                            eqMgr.equip(data, pieceTpl.slot(), mkItem(uuid, pieceTpl, st.rarity(), st.tier(), st.sockets(), rune));
                        }
                    }

                    CharacterStats stats = statMgr.calculateSnapshotOnly(data);
                    Map<String, Double> statMap = toStatMap(stats);
                    SkillPorts.Life life = new SkillPorts.Life(new SessionKey(uuid, 1L), 1L, UUID.randomUUID());
                    SkillPorts.Actor actor = new SkillPorts.Actor(
                            life, pc.getId(), race.getId(), st.level(),
                            stats.getMaxResource(ResourceType.HP),
                            stats.getMaxResource(ResourceType.MP),
                            stats.getMaxResource(ResourceType.STA),
                            statMap
                    );

                    String primaryStat = (pc == PlayerClass.ARCANIST) ? "INT" : (pc == PlayerClass.RANGER ? "DEX" : "STR");
                    double statVal = stats.getFinal(StatType.valueOf(primaryStat));
                    double critPct = Math.clamp(stats.getFinal(StatType.CRIT) / 100.0, 0.0, 1.0);
                    double critMult = 1.50;

                    // Basic Attack ST DPS
                    SkillDefinition basic = catalog.get("basic_" + pc.getId());
                    double wp = bridge.resolve(actor, basic).weaponPower();
                    double basicAvgHit = avgDamage(calc, DamageType.PHYSICAL, wp, statVal, 1.0, critPct, critMult);
                    double basicDps = basicAvgHit / BasicAttackRules.cadence(basic, stats.getFinal(StatType.AGI));

                    // Full Class Skill Rotation (slots 2..5 active + ultimate)
                    double rotStDps = basicDps;
                    double rotAoeDps = basicDps;
                    double rotHps = 0.0;
                    double rotShieldPerSec = 0.0;
                    double poisePerSec = BasicAttackRules.poise(basic, st.level()) / BasicAttackRules.cadence(basic, stats.getFinal(StatType.AGI));
                    double mpCostPerSec = 0.0;
                    double staCostPerSec = 0.0;

                    for (int slot = 2; slot <= 5; slot++) {
                        int sIdx = slot;
                        SkillDefinition sk = catalog.definitions().stream()
                                .filter(d -> d.ownerId().equals(pc.getId()) && d.slot() == sIdx)
                                .findFirst().orElse(null);
                        if (sk == null) continue;
                        double cd = Math.max(1.0, sk.cooldownSec());
                        if (sk.resource() == SkillDefinition.Resource.MP) mpCostPerSec += sk.baseCost() / cd;
                        if (sk.resource() == SkillDefinition.Resource.STA) staCostPerSec += sk.baseCost() / cd;

                        double scaleStat = "NONE".equalsIgnoreCase(sk.scalingStat())
                                ? 0.0
                                : stats.getFinal(StatType.valueOf(sk.scalingStat()));
                        double baseP = sk.primaryPowerAtLevel(st.level());
                        if (sk.heal()) {
                            rotHps += (baseP * (1.0 + scaleStat * 0.025) * sk.multiplier()) / cd;
                        } else if (sk.shield()) {
                            rotShieldPerSec += (baseP * (1.0 + scaleStat * 0.025) * sk.multiplier()) / cd;
                        } else {
                            DamageType dt = "MAGIC".equals(sk.element()) || "FIRE".equals(sk.element()) || "ARCANE".equals(sk.element())
                                    ? DamageType.MAGICAL : DamageType.PHYSICAL;
                            double skDmg = avgDamage(calc, dt, baseP, scaleStat, sk.multiplier(), critPct, critMult) * Math.max(1, sk.hits());
                            double skDps = skDmg / cd;
                            rotStDps += skDps;
                            rotAoeDps += skDps * Math.max(1, sk.aoeTargets());
                            poisePerSec += (sk.poisePerHit(st.level()) * Math.max(1, sk.hits())) / cd;
                        }
                    }

                    double hp = stats.getMaxResource(ResourceType.HP);
                    double avgMit = Math.max(0.12, 150.0 / (150.0 + (stats.getFinal(StatType.DEF) + stats.getFinal(StatType.RES)) * 0.5));
                    double ehp = hp / avgMit;
                    double ttkRot = st.dummyHp() / rotStDps;

                    assertTrue(Double.isFinite(rotStDps) && rotStDps >= basicDps);
                    assertTrue(Double.isFinite(rotAoeDps) && rotAoeDps >= rotStDps);
                    assertTrue(Double.isFinite(ehp) && ehp > 0);
                    assertTrue(Double.isFinite(ttkRot) && ttkRot > 0);

                    if ("LATE".equals(st.label())) {
                        lateBasicDps.get(pc).add(basicDps);
                        lateRotStDps.get(pc).add(rotStDps);
                        lateRotAoeDps.get(pc).add(rotAoeDps);
                        lateEhp.get(pc).add(ehp);
                    }

                    System.out.printf(Locale.US,
                            "[M3-BALANCE-FULL] race=%s class=%s stage=%s basicDps=%.2f rotStDps=%.2f rotAoeDps=%.2f ehp=%.2f ttkRot=%.2fs hps=%.2f shieldPs=%.2f poisePs=%.2f mpPerSec=%.2f staPerSec=%.2f%n",
                            race.getId(), pc.getId(), st.label(), basicDps, rotStDps, rotAoeDps, ehp, ttkRot,
                            rotHps, rotShieldPerSec, poisePerSec, mpCostPerSec, staCostPerSec);
                }
                eqMgr.invalidate(uuid);
            }
        }
        assertEquals(28, combos);

        for (PlayerClass pc : PlayerClass.values()) {
            double avgBasic = lateBasicDps.get(pc).stream().mapToDouble(Double::doubleValue).average().orElse(0);
            double avgRotSt = lateRotStDps.get(pc).stream().mapToDouble(Double::doubleValue).average().orElse(0);
            double avgRotAoe = lateRotAoeDps.get(pc).stream().mapToDouble(Double::doubleValue).average().orElse(0);
            double avgEhp = lateEhp.get(pc).stream().mapToDouble(Double::doubleValue).average().orElse(0);
            System.out.printf(Locale.US,
                    "[M3-CLASS-SUMMARY] class=%s lateBasicDps=%.2f lateRotStDps=%.2f lateRotAoeDps=%.2f lateEhp=%.2f%n",
                    pc.getId(), avgBasic, avgRotSt, avgRotAoe, avgEhp);
        }
    }

    private static double avgDamage(DamageCalculator calc, DamageType type, double base, double stat, double mult, double critChance, double critMult) {
        DamageInput nonCrit = new DamageInput(type, new DamageInput.Power(base, stat, mult),
                new DamageInput.Armor(50.0, 50.0, 0.0, 0.0), new DamageInput.Element(0.0, 0.0),
                new DamageInput.Critical(false, 0.0, critMult, 0.0), List.of(), List.of(), false, false, false);
        DamageInput crit = new DamageInput(type, new DamageInput.Power(base, stat, mult),
                new DamageInput.Armor(50.0, 50.0, 0.0, 0.0), new DamageInput.Element(0.0, 0.0),
                new DamageInput.Critical(true, 100.0, critMult, 0.0), List.of(), List.of(), false, false, false);
        return calc.calculate(nonCrit, 0.5).finalDamage() * (1.0 - critChance)
                + calc.calculate(crit, 0.0).finalDamage() * critChance;
    }

    private static ItemInstance mkItem(UUID owner, ItemTemplate tpl, Rarity r, Tier t, int sockets, String rune) {
        List<String> runes = new ArrayList<>();
        for (int i = 0; i < sockets; i++) runes.add(rune);
        return ItemInstance.createNew(UUID.randomUUID(), owner, tpl, r)
                .withTier(t)
                .withSockets(new SocketState(sockets, 0, runes));
    }

    private static Map<String, Double> toStatMap(CharacterStats stats) {
        Map<String, Double> map = new HashMap<>();
        for (StatType type : StatType.values()) {
            map.put(type.name(), stats.getFinal(type));
        }
        return map;
    }

    @SuppressWarnings("unchecked")
    private SkillCatalog loadSkillsPureJava() throws Exception {
        Yaml yaml = new Yaml();
        try (InputStream in = getClass().getClassLoader().getResourceAsStream("config/skills.yml")) {
            Map<String, Object> root = yaml.load(in);
            int version = ((Number) root.get("schema-version")).intValue();
            List<Map<String, Object>> rawSkills = (List<Map<String, Object>>) root.get("skills");
            List<SkillDefinition> defs = new ArrayList<>(rawSkills.size());
            for (Map<String, Object> row : rawSkills) {
                List<Map<String, Object>> rawPhases = (List<Map<String, Object>>) row.get("phases");
                List<SkillPhase> phases = new ArrayList<>(rawPhases.size());
                for (Map<String, Object> p : rawPhases) {
                    phases.add(new SkillPhase(
                            SkillPhase.Kind.valueOf(String.valueOf(p.get("kind")).toUpperCase(Locale.ROOT)),
                            Boolean.TRUE.equals(p.get("can-dodge")),
                            Boolean.TRUE.equals(p.get("can-crit")),
                            Boolean.TRUE.equals(p.get("applies-poise")),
                            Boolean.TRUE.equals(p.get("can-parry"))
                    ));
                }
                Map<String, Object> rawParams = (Map<String, Object>) row.get("parameters");
                Map<String, Double> params = new HashMap<>();
                if (rawParams != null) {
                    for (Map.Entry<String, Object> e : rawParams.entrySet()) {
                        params.put(e.getKey(), ((Number) e.getValue()).doubleValue());
                    }
                }
                defs.add(new SkillDefinition(
                        String.valueOf(row.get("id")),
                        SkillDefinition.OwnerType.valueOf(String.valueOf(row.get("owner-type")).toUpperCase(Locale.ROOT)),
                        String.valueOf(row.get("owner-id")),
                        ((Number) row.get("slot")).intValue(),
                        SkillBehaviorId.valueOf(String.valueOf(row.get("behavior-id")).toUpperCase(Locale.ROOT)),
                        SkillDefinition.Resource.valueOf(String.valueOf(row.get("resource-type")).toUpperCase(Locale.ROOT)),
                        ((Number) row.get("base-cost")).doubleValue(),
                        ((Number) row.get("cooldown-sec")).doubleValue(),
                        ((Number) row.get("cast-time-sec")).doubleValue(),
                        ((Number) row.get("duration-sec")).doubleValue(),
                        ((Number) row.get("base-power")).doubleValue(),
                        ((Number) row.get("multiplier")).doubleValue(),
                        ((Number) row.get("hits")).intValue(),
                        String.valueOf(row.get("scaling-stat")),
                        String.valueOf(row.get("element")),
                        ((Number) row.get("base-poise")).doubleValue(),
                        ((Number) row.get("aoe-targets")).intValue(),
                        ((Number) row.get("range")).doubleValue(),
                        ((Number) row.get("radius")).doubleValue(),
                        ((Number) row.get("angle-deg")).doubleValue(),
                        Boolean.TRUE.equals(row.get("is-ultimate")),
                        Boolean.TRUE.equals(row.get("is-heal")),
                        Boolean.TRUE.equals(row.get("is-shield")),
                        Boolean.TRUE.equals(row.get("party-scale")),
                        Boolean.TRUE.equals(row.get("micro-gcd")),
                        phases,
                        params
                ));
            }
            return SkillCatalog.build(version, defs);
        }
    }

    @Test
    void sevenWorldMaterialContractAndClassIdentityLoadouts() throws Exception {
        ItemRegistry registry;
        try (InputStream items = getClass().getClassLoader().getResourceAsStream("config/items.yml");
             InputStream runes = getClass().getClassLoader().getResourceAsStream("config/runes.yml")) {
            registry = ItemConfigLoader.loadFromStreams(items, runes);
        }
        Map<String, CraftingRecipe> recipes = loadRecipesByTemplatePureJava();
        SkillCatalog catalog = loadSkillsPureJava();

        // 1. Verify Seven-World Material Contract (7 worlds x 2 materials = 14)
        assertEquals(7, MaterialDefinition.MAX_FLOOR);
        Map<Integer, Long> perWorldCount = new HashMap<>();
        for (MaterialDefinition mat : registry.getMaterials().values()) {
            assertTrue(mat.floor() >= 1 && mat.floor() <= 7, "Material world must be in [1..7]: " + mat.id());
            perWorldCount.merge(mat.floor(), 1L, Long::sum);
        }
        assertEquals(7, perWorldCount.size());
        for (int w = 1; w <= 7; w++) {
            assertEquals(2L, perWorldCount.get(w), "World " + w + " must have exactly 2 materials");
        }

        // Verify starter T1 weapons and starter T1 armor use World 1 (Valthera) materials only
        for (String starterTemplate : List.of(
                "wpn_vanguard_greatsword", "wpn_arcanist_staff", "wpn_ranger_longbow", "wpn_warden_tower_mace",
                "armor_ashen_helmet", "armor_ashen_chestplate", "armor_ashen_leggings", "armor_ashen_boots"
        )) {
            CraftingRecipe rec = recipes.get(starterTemplate);
            assertNotNull(rec, "Missing recipe for " + starterTemplate);
            assertEquals(1, registry.getMaterials().get(rec.materialAId()).floor(), starterTemplate + " matA must be World 1");
            assertEquals(1, registry.getMaterials().get(rec.materialBId()).floor(), starterTemplate + " matB must be World 1");
        }

        // 2. Evaluate class-appropriate Late (T7 Mythic, Lv 50) rune loadouts
        EquipmentManager eqMgr = new EquipmentManager(registry);
        StatManager statMgr = new StatManager(
                StatConfig.defaults(),
                RaceModifierRegistry.blueprintDefaults(),
                ClassModifierRegistry.blueprintDefaults()
        );
        statMgr.registerProvider(new EquipmentStatProvider(eqMgr));
        WeaponPowerBridge bridge = new WeaponPowerBridge(eqMgr, registry);
        DamageCalculator calc = new DamageCalculator();

        Map<PlayerClass, String> weaponByClass = Map.of(
                PlayerClass.VANGUARD, "wpn_vanguard_greatsword",
                PlayerClass.ARCANIST, "wpn_arcanist_staff",
                PlayerClass.RANGER, "wpn_ranger_longbow",
                PlayerClass.WARDEN, "wpn_warden_tower_mace"
        );
        Map<PlayerClass, String> classRune = Map.of(
                PlayerClass.VANGUARD, "rune_ruby",
                PlayerClass.ARCANIST, "rune_sapphire",
                PlayerClass.RANGER, "rune_topaz",
                PlayerClass.WARDEN, "rune_amethyst"
        );
        List<String> armorAndAccIds = List.of(
                "armor_ashen_helmet", "armor_ashen_chestplate", "armor_ashen_leggings",
                "armor_ashen_boots", "acc_ashen_ring", "acc_ashen_amulet"
        );

        for (PlayerClass pc : PlayerClass.values()) {
            UUID uuid = UUID.nameUUIDFromBytes(("identity-" + pc).getBytes());
            CharacterData data = new CharacterData(uuid, "Identity", Race.HUMAN, pc, 50, 0L, 1, 0L, null, true, 1L, 1L);
            String offRune = classRune.get(pc);
            String defRune = (pc == PlayerClass.WARDEN) ? "rune_diamond" : (pc == PlayerClass.RANGER ? "rune_topaz" : "rune_emerald");

            eqMgr.equip(data, EquipmentSlot.WEAPON, mkItem(uuid, registry.requireTemplate(weaponByClass.get(pc)), Rarity.MYTHIC, Tier.T7, 3, offRune));
            for (int i = 0; i < armorAndAccIds.size(); i++) {
                ItemTemplate tpl = registry.requireTemplate(armorAndAccIds.get(i));
                eqMgr.equip(data, tpl.slot(), mkItem(uuid, tpl, Rarity.MYTHIC, Tier.T7, tpl.maxSockets(), i < 4 ? defRune : offRune));
            }
            CharacterStats stats = statMgr.calculateSnapshotOnly(data);
            SkillPorts.Actor actor = new SkillPorts.Actor(
                    new SkillPorts.Life(new SessionKey(uuid, 1L), 1L, UUID.randomUUID()),
                    pc.getId(), Race.HUMAN.getId(), 50,
                    stats.getMaxResource(ResourceType.HP),
                    stats.getMaxResource(ResourceType.MP),
                    stats.getMaxResource(ResourceType.STA),
                    toStatMap(stats)
            );
            String primaryStat = (pc == PlayerClass.ARCANIST) ? "INT" : (pc == PlayerClass.RANGER ? "DEX" : "STR");
            double critPct = Math.clamp(stats.getFinal(StatType.CRIT) / 100.0, 0.0, 1.0);
            SkillDefinition basic = catalog.get("basic_" + pc.getId());
            double wp = bridge.resolve(actor, basic).weaponPower();
            double basicDps = avgDamage(calc, DamageType.PHYSICAL, wp, stats.getFinal(StatType.valueOf(primaryStat)), 1.0, critPct, 1.50)
                    / BasicAttackRules.cadence(basic, stats.getFinal(StatType.AGI));

            double rotStDps = basicDps, rotAoeDps = basicDps, rotHps = 0.0, rotShieldPs = 0.0;
            for (int slot = 2; slot <= 5; slot++) {
                int sIdx = slot;
                SkillDefinition sk = catalog.definitions().stream()
                        .filter(d -> d.ownerId().equals(pc.getId()) && d.slot() == sIdx).findFirst().orElse(null);
                if (sk == null) continue;
                double cd = Math.max(1.0, sk.cooldownSec());
                double scaleStat = "NONE".equalsIgnoreCase(sk.scalingStat()) ? 0.0 : stats.getFinal(StatType.valueOf(sk.scalingStat()));
                double baseP = sk.primaryPowerAtLevel(50);
                if (sk.heal()) {
                    rotHps += (baseP * (1.0 + scaleStat * 0.025) * sk.multiplier()) / cd;
                } else if (sk.shield()) {
                    rotShieldPs += (baseP * (1.0 + scaleStat * 0.025) * sk.multiplier()) / cd;
                } else {
                    DamageType dt = "MAGIC".equals(sk.element()) || "FIRE".equals(sk.element()) || "ARCANE".equals(sk.element())
                            ? DamageType.MAGICAL : DamageType.PHYSICAL;
                    double skDps = avgDamage(calc, dt, baseP, scaleStat, sk.multiplier(), critPct, 1.50) * Math.max(1, sk.hits()) / cd;
                    rotStDps += skDps;
                    rotAoeDps += skDps * Math.max(1, sk.aoeTargets());
                }
            }
            double ehp = stats.getMaxResource(ResourceType.HP)
                    / Math.max(0.12, 150.0 / (150.0 + (stats.getFinal(StatType.DEF) + stats.getFinal(StatType.RES)) * 0.5));
            System.out.printf(Locale.US,
                    "[M3-CLASS-IDENTITY] class=%s basicDps=%.2f rotStDps=%.2f rotAoeDps=%.2f ehp=%.2f hps=%.2f shieldPs=%.2f%n",
                    pc.getId(), basicDps, rotStDps, rotAoeDps, ehp, rotHps, rotShieldPs);
            assertTrue(rotStDps > 0 && ehp > 0);
            eqMgr.invalidate(uuid);
        }
    }

    private static Map<String, CraftingRecipe> loadRecipesByTemplatePureJava() throws Exception {
        org.yaml.snakeyaml.Yaml yaml = new org.yaml.snakeyaml.Yaml();
        try (InputStream is = M3BalanceRevalidationTest.class.getClassLoader().getResourceAsStream("config/recipes.yml")) {
            Map<String, Object> root = yaml.load(is);
            @SuppressWarnings("unchecked")
            List<Map<String, Object>> rows = (List<Map<String, Object>>) root.get("recipes");
            Map<String, CraftingRecipe> map = new HashMap<>();
            for (Map<String, Object> row : rows) {
                @SuppressWarnings("unchecked") Map<String, Object> matA = (Map<String, Object>) row.get("material-a");
                @SuppressWarnings("unchecked") Map<String, Object> matB = (Map<String, Object>) row.get("material-b");
                CraftingRecipe r = new CraftingRecipe(
                        String.valueOf(row.get("id")),
                        String.valueOf(row.get("template-id")),
                        Tier.fromKey(String.valueOf(row.get("tier"))).orElseThrow(),
                        Rarity.fromKey(String.valueOf(row.get("rarity"))).orElseThrow(),
                        String.valueOf(matA.get("id")),
                        ((Number) matA.get("amount")).longValue(),
                        String.valueOf(matB.get("id")),
                        ((Number) matB.get("amount")).longValue(),
                        ((Number) row.get("gold-cost")).longValue()
                );
                map.put(r.templateId(), r);
            }
            return map;
        }
    }
}

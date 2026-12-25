package com.ashenrealms.rpg.crafting;

import com.ashenrealms.rpg.items.Rarity;
import com.ashenrealms.rpg.items.Tier;
import org.yaml.snakeyaml.Yaml;

import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;

/**
 * Pure-Java YAML loader for {@code config/recipes.yml} and {@code config/enhancement.yml}.
 */
public final class CraftingConfigLoader {

    public static final int SUPPORTED_SCHEMA_VERSION = 1;

    private CraftingConfigLoader() {
    }

    public static CraftingRecipeRegistry loadRecipes(Path path) throws IOException {
        Objects.requireNonNull(path, "path must not be null");
        try (Reader reader = Files.newBufferedReader(path, StandardCharsets.UTF_8)) {
            return loadRecipes(reader);
        }
    }

    public static CraftingRecipeRegistry loadRecipes(InputStream stream) throws IOException {
        Objects.requireNonNull(stream, "stream must not be null");
        try (Reader reader = new InputStreamReader(stream, StandardCharsets.UTF_8)) {
            return loadRecipes(reader);
        }
    }

    public static CraftingRecipeRegistry loadRecipes(Reader reader) {
        Objects.requireNonNull(reader, "reader must not be null");
        Yaml yaml = new Yaml();
        Map<String, Object> root = asMap(yaml.load(reader), "recipes.yml");
        int version = integer(root, "schema-version", "recipes.yml");
        if (version != SUPPORTED_SCHEMA_VERSION) {
            throw new IllegalArgumentException("recipes.yml unsupported schema-version: " + version);
        }
        List<CraftingRecipe> recipes = new ArrayList<>();
        for (Object raw : list(root, "recipes", "recipes.yml")) {
            Map<String, Object> row = asMap(raw, "recipes[" + recipes.size() + "]");
            String id = string(row, "id", "recipes");
            String templateId = string(row, "template-id", id);
            Tier tier = Tier.fromKey(string(row, "tier", id))
                    .orElseThrow(() -> new IllegalArgumentException("Unknown tier in recipe " + id));
            Rarity rarity = Rarity.fromKey(optionalString(row, "rarity", "COMMON"))
                    .orElseThrow(() -> new IllegalArgumentException("Unknown rarity in recipe " + id));
            Map<String, Object> matA = asMap(row.get("material-a"), id + ".material-a");
            Map<String, Object> matB = asMap(row.get("material-b"), id + ".material-b");
            recipes.add(new CraftingRecipe(
                    id,
                    templateId,
                    tier,
                    rarity,
                    string(matA, "id", id + ".material-a"),
                    longVal(matA, "amount", id + ".material-a"),
                    string(matB, "id", id + ".material-b"),
                    longVal(matB, "amount", id + ".material-b"),
                    longVal(row, "gold-cost", id)
            ));
        }
        return new CraftingRecipeRegistry(recipes);
    }

    public static EnhancementConfig loadEnhancement(Path path) throws IOException {
        Objects.requireNonNull(path, "path must not be null");
        try (Reader reader = Files.newBufferedReader(path, StandardCharsets.UTF_8)) {
            return loadEnhancement(reader);
        }
    }

    public static EnhancementConfig loadEnhancement(InputStream stream) throws IOException {
        Objects.requireNonNull(stream, "stream must not be null");
        try (Reader reader = new InputStreamReader(stream, StandardCharsets.UTF_8)) {
            return loadEnhancement(reader);
        }
    }

    public static EnhancementConfig loadEnhancement(Reader reader) {
        Objects.requireNonNull(reader, "reader must not be null");
        Yaml yaml = new Yaml();
        Map<String, Object> root = asMap(yaml.load(reader), "enhancement.yml");
        int version = integer(root, "schema-version", "enhancement.yml");
        if (version != SUPPORTED_SCHEMA_VERSION) {
            throw new IllegalArgumentException("enhancement.yml unsupported schema-version: " + version);
        }

        Map<Tier, EnhancementConfig.TierUpgradeRule> upgradeRules = new EnumMap<>(Tier.class);
        for (Object raw : list(root, "tier-upgrades", "enhancement.yml")) {
            Map<String, Object> row = asMap(raw, "tier-upgrades");
            Tier from = Tier.fromKey(string(row, "from", "tier-upgrades"))
                    .orElseThrow(() -> new IllegalArgumentException("Unknown 'from' tier"));
            Tier to = Tier.fromKey(string(row, "to", "tier-upgrades"))
                    .orElseThrow(() -> new IllegalArgumentException("Unknown 'to' tier"));
            Tier stoneTier = Tier.fromKey(string(row, "stone-tier", "tier-upgrades"))
                    .orElseThrow(() -> new IllegalArgumentException("Unknown 'stone-tier'"));
            EnhancementConfig.TierUpgradeRule rule = new EnhancementConfig.TierUpgradeRule(
                    from,
                    to,
                    stoneTier,
                    longVal(row, "stone-cost", "tier-upgrades"),
                    longVal(row, "gold-cost", "tier-upgrades"),
                    doubleVal(row, "success-rate", "tier-upgrades"),
                    integer(row, "pity-threshold", "tier-upgrades")
            );
            if (upgradeRules.put(from, rule) != null) {
                throw new IllegalArgumentException("Duplicate tier-upgrade rule for from=" + from);
            }
        }

        Map<String, Object> fusionMap = asMap(root.get("stone-fusion"), "stone-fusion");
        Tier maxTier = Tier.fromKey(optionalString(fusionMap, "max-tier", "T7"))
                .orElseThrow(() -> new IllegalArgumentException("Unknown stone-fusion.max-tier"));
        EnhancementConfig.StoneFusionRule fusionRule = new EnhancementConfig.StoneFusionRule(
                integer(fusionMap, "ratio", "stone-fusion"),
                longVal(fusionMap, "gold-cost", "stone-fusion"),
                maxTier
        );

        Map<String, Object> repairMap = asMap(root.get("repair"), "repair");
        EnhancementConfig.RepairRule repairRule = new EnhancementConfig.RepairRule(
                longVal(repairMap, "base-gold-cost", "repair"),
                longVal(repairMap, "gold-per-durability", "repair")
        );

        Map<String, Object> runeMap = asMap(root.get("rune-infusion"), "rune-infusion");
        EnhancementConfig.RuneInfusionRule runeRule = new EnhancementConfig.RuneInfusionRule(
                longVal(runeMap, "unlock-socket-gold-cost", "rune-infusion"),
                longVal(runeMap, "infusion-gold-cost", "rune-infusion"),
                doubleVal(runeMap, "infusion-success-rate", "rune-infusion"),
                longVal(runeMap, "repair-broken-socket-gold-cost", "rune-infusion"),
                boolVal(runeMap, "broken-socket-on-fail", true)
        );

        return new EnhancementConfig(upgradeRules, fusionRule, repairRule, runeRule);
    }

    @SuppressWarnings("unchecked")
    private static Map<String, Object> asMap(Object obj, String ctx) {
        if (!(obj instanceof Map<?, ?> map)) {
            throw new IllegalArgumentException(ctx + " must be a YAML map");
        }
        return (Map<String, Object>) map;
    }

    private static List<?> list(Map<String, Object> map, String key, String ctx) {
        Object val = map.get(key);
        if (!(val instanceof List<?> l)) {
            throw new IllegalArgumentException(ctx + "." + key + " must be a list");
        }
        return l;
    }

    private static String string(Map<String, Object> map, String key, String ctx) {
        Object val = map.get(key);
        if (val == null || val.toString().isBlank()) {
            throw new IllegalArgumentException(ctx + "." + key + " must not be blank");
        }
        return val.toString().trim();
    }

    private static String optionalString(Map<String, Object> map, String key, String def) {
        Object val = map.get(key);
        return (val == null || val.toString().isBlank()) ? def : val.toString().trim();
    }

    private static int integer(Map<String, Object> map, String key, String ctx) {
        Object val = map.get(key);
        if (!(val instanceof Number n)) {
            throw new IllegalArgumentException(ctx + "." + key + " must be an integer");
        }
        return n.intValue();
    }

    private static long longVal(Map<String, Object> map, String key, String ctx) {
        Object val = map.get(key);
        if (!(val instanceof Number n)) {
            throw new IllegalArgumentException(ctx + "." + key + " must be a number");
        }
        return n.longValue();
    }

    private static double doubleVal(Map<String, Object> map, String key, String ctx) {
        Object val = map.get(key);
        if (!(val instanceof Number n)) {
            throw new IllegalArgumentException(ctx + "." + key + " must be a number");
        }
        return n.doubleValue();
    }

    private static boolean boolVal(Map<String, Object> map, String key, boolean def) {
        Object val = map.get(key);
        if (val == null) {
            return def;
        }
        if (val instanceof Boolean b) {
            return b;
        }
        return Boolean.parseBoolean(val.toString());
    }
}

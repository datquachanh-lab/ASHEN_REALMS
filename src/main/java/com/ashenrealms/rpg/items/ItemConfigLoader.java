package com.ashenrealms.rpg.items;

import com.ashenrealms.rpg.stats.StatType;
import org.yaml.snakeyaml.Yaml;

import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.EnumMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Objects;
import java.util.Set;

/**
 * Pure-Java YAML configuration loader for {@code config/items.yml} and {@code config/runes.yml}.
 */
public final class ItemConfigLoader {

    public static final int SUPPORTED_SCHEMA_VERSION = 1;

    private ItemConfigLoader() {
    }

    public static ItemRegistry loadFromPaths(Path itemsPath, Path runesPath) throws IOException {
        Objects.requireNonNull(itemsPath, "itemsPath must not be null");
        Objects.requireNonNull(runesPath, "runesPath must not be null");
        try (Reader itemsReader = Files.newBufferedReader(itemsPath, StandardCharsets.UTF_8);
             Reader runesReader = Files.newBufferedReader(runesPath, StandardCharsets.UTF_8)) {
            return load(itemsReader, runesReader);
        }
    }

    public static ItemRegistry loadFromStreams(InputStream itemsStream, InputStream runesStream) throws IOException {
        Objects.requireNonNull(itemsStream, "itemsStream must not be null");
        Objects.requireNonNull(runesStream, "runesStream must not be null");
        try (Reader itemsReader = new InputStreamReader(itemsStream, StandardCharsets.UTF_8);
             Reader runesReader = new InputStreamReader(runesStream, StandardCharsets.UTF_8)) {
            return load(itemsReader, runesReader);
        }
    }

    public static ItemRegistry load(Reader itemsReader, Reader runesReader) {
        Objects.requireNonNull(itemsReader, "itemsReader must not be null");
        Objects.requireNonNull(runesReader, "runesReader must not be null");
        Yaml yaml = new Yaml();
        Map<String, Object> itemsRoot = asRootMap(yaml.load(itemsReader), "items.yml");
        Map<String, Object> runesRoot = asRootMap(yaml.load(runesReader), "runes.yml");
        return loadFromMaps(itemsRoot, runesRoot);
    }

    public static ItemRegistry loadFromMaps(Map<String, Object> itemsRoot, Map<String, Object> runesRoot) {
        Objects.requireNonNull(itemsRoot, "itemsRoot must not be null");
        Objects.requireNonNull(runesRoot, "runesRoot must not be null");

        Row items = new Row("items.", itemsRoot);
        int itemsVersion = items.integer("schema-version");
        if (itemsVersion != SUPPORTED_SCHEMA_VERSION) {
            throw new IllegalArgumentException("items.yml unsupported schema-version: " + itemsVersion);
        }

        Row runes = new Row("runes.", runesRoot);
        int runesVersion = runes.integer("schema-version");
        if (runesVersion != SUPPORTED_SCHEMA_VERSION) {
            throw new IllegalArgumentException("runes.yml unsupported schema-version: " + runesVersion);
        }

        List<MaterialDefinition> materials = parseMaterials(items);
        List<EnhancementStoneDefinition> stones = parseStones(items);
        List<SetDefinition> sets = parseSets(items);
        List<ItemTemplate> templates = parseTemplates(items);
        List<RuneDefinition> runeDefs = parseRunes(runes);

        return new ItemRegistry(templates, materials, stones, runeDefs, sets);
    }

    private static List<MaterialDefinition> parseMaterials(Row items) {
        List<MaterialDefinition> result = new ArrayList<>();
        for (Object raw : items.list("materials")) {
            Row row = Row.of("items.materials[" + result.size() + "]", raw);
            result.add(new MaterialDefinition(
                    row.string("id"),
                    row.string("display-name"),
                    row.integer("floor"),
                    parseAsset(row)
            ));
        }
        return result;
    }

    private static List<EnhancementStoneDefinition> parseStones(Row items) {
        List<EnhancementStoneDefinition> result = new ArrayList<>();
        for (Object raw : items.list("stones")) {
            Row row = Row.of("items.stones[" + result.size() + "]", raw);
            Tier tier = Tier.fromKey(row.string("tier"))
                    .orElseThrow(() -> new IllegalArgumentException(row.path + "tier: unknown tier"));
            result.add(new EnhancementStoneDefinition(
                    row.string("id"),
                    tier,
                    row.string("display-name"),
                    parseAsset(row)
            ));
        }
        return result;
    }

    private static List<SetDefinition> parseSets(Row items) {
        List<SetDefinition> result = new ArrayList<>();
        for (Object raw : items.optionalList("sets")) {
            Row row = Row.of("items.sets[" + result.size() + "]", raw);
            Set<String> pieceIds = new LinkedHashSet<>();
            for (Object p : row.optionalList("pieces")) {
                pieceIds.add(String.valueOf(p));
            }
            Row bonuses = row.optionalRow("bonuses");
            result.add(new SetDefinition(
                    row.string("id"),
                    row.string("display-name"),
                    pieceIds,
                    bonuses == null ? Map.of() : parseStatMap(bonuses.optionalRow("2")),
                    bonuses == null ? Map.of() : parseStatMap(bonuses.optionalRow("4")),
                    bonuses == null ? Map.of() : parseStatMap(bonuses.optionalRow("6"))
            ));
        }
        return result;
    }

    private static List<ItemTemplate> parseTemplates(Row items) {
        List<ItemTemplate> result = new ArrayList<>();
        for (Object raw : items.list("items")) {
            Row row = Row.of("items.items[" + result.size() + "]", raw);
            EquipmentSlot slot = row.enumValue("slot", EquipmentSlot.class);
            EquipmentCategory category = row.enumValue("category", EquipmentCategory.class);

            Set<String> allowedClasses = new LinkedHashSet<>();
            for (Object c : row.optionalList("allowed-classes")) {
                allowedClasses.add(String.valueOf(c));
            }

            String weaponTypeRaw = row.optionalString("weapon-type");
            WeaponType weaponType = weaponTypeRaw == null ? null : WeaponType.fromKey(weaponTypeRaw)
                    .orElseThrow(() -> new IllegalArgumentException(row.path + "weapon-type: unknown " + weaponTypeRaw));

            String accessoryRaw = row.optionalString("accessory-type");
            AccessoryType accessoryType = accessoryRaw == null ? null : row.enumValue("accessory-type", AccessoryType.class);

            result.add(new ItemTemplate(
                    row.string("id"),
                    row.string("display-name"),
                    slot,
                    category,
                    allowedClasses,
                    weaponType,
                    accessoryType,
                    row.optionalString("set-id"),
                    row.optionalNumber("base-weapon-power", 0.0),
                    parseStatMap(row.optionalRow("base-stats")),
                    row.integer("base-max-durability"),
                    row.optionalInteger("max-sockets", 0),
                    row.optionalString("craft-material-a"),
                    row.optionalString("craft-material-b"),
                    parseAsset(row)
            ));
        }
        return result;
    }

    private static List<RuneDefinition> parseRunes(Row runes) {
        List<RuneDefinition> result = new ArrayList<>();
        for (Object raw : runes.list("runes")) {
            Row row = Row.of("runes.runes[" + result.size() + "]", raw);
            RuneType runeType = RuneType.fromKey(row.string("type"))
                    .orElseThrow(() -> new IllegalArgumentException(row.path + "type: unknown rune type"));
            result.add(new RuneDefinition(
                    row.string("id"),
                    runeType,
                    row.string("display-name"),
                    parseStatMap(row.optionalRow("stat-bonuses")),
                    parseAsset(row)
            ));
        }
        return result;
    }

    private static AssetDescriptor parseAsset(Row row) {
        Row assetRow = Row.of(row.path + "asset", row.values.get("asset"));
        return new AssetDescriptor(
                assetRow.string("placeholder-key"),
                assetRow.optionalString("model-key"),
                assetRow.optionalString("armor-layer-key")
        );
    }

    private static Map<StatType, Double> parseStatMap(Row row) {
        if (row == null || row.values.isEmpty()) {
            return Map.of();
        }
        EnumMap<StatType, Double> map = new EnumMap<>(StatType.class);
        for (Object keyObj : row.values.keySet()) {
            String key = String.valueOf(keyObj);
            StatType stat = StatType.fromKey(key)
                    .orElseThrow(() -> new IllegalArgumentException(row.path + key + ": unknown StatType"));
            map.put(stat, row.number(key));
        }
        return Collections.unmodifiableMap(map);
    }

    @SuppressWarnings("unchecked")
    private static Map<String, Object> asRootMap(Object loaded, String name) {
        if (loaded instanceof Map<?, ?> map) {
            return (Map<String, Object>) map;
        }
        throw new IllegalArgumentException(name + ": expected root YAML mapping");
    }

    private record Row(String path, Map<?, ?> values) {
        static Row of(String path, Object raw) {
            if (raw instanceof Map<?, ?> map) {
                return new Row(path + ".", map);
            }
            throw new IllegalArgumentException(path + ": expected mapping");
        }

        Row optionalRow(String key) {
            Object raw = values.get(key);
            if (raw == null) {
                try {
                    raw = values.get(Integer.valueOf(key));
                } catch (NumberFormatException ignored) {
                    // Key is not an integer
                }
            }
            if (raw == null) {
                return null;
            }
            return of(path + key, raw);
        }

        <T> T field(String key, Class<T> type) {
            Object value = values.get(key);
            if (type.isInstance(value)) {
                return type.cast(value);
            }
            throw new IllegalArgumentException(path + key + ": expected " + type.getSimpleName());
        }

        String string(String key) {
            return field(key, String.class);
        }

        String optionalString(String key) {
            Object value = values.get(key);
            if (value == null) {
                return null;
            }
            if (value instanceof String str) {
                return str;
            }
            throw new IllegalArgumentException(path + key + ": expected String");
        }

        List<?> list(String key) {
            return field(key, List.class);
        }

        List<?> optionalList(String key) {
            Object value = values.get(key);
            if (value == null) {
                return List.of();
            }
            if (value instanceof List<?> list) {
                return list;
            }
            throw new IllegalArgumentException(path + key + ": expected List");
        }

        double number(String key) {
            return field(key, Number.class).doubleValue();
        }

        double optionalNumber(String key, double defaultVal) {
            Object value = values.get(key);
            if (value == null) {
                return defaultVal;
            }
            if (value instanceof Number num) {
                return num.doubleValue();
            }
            throw new IllegalArgumentException(path + key + ": expected Number");
        }

        int integer(String key) {
            double value = number(key);
            if (value != (int) value) {
                throw new IllegalArgumentException(path + key + ": expected integer");
            }
            return (int) value;
        }

        int optionalInteger(String key, int defaultVal) {
            Object value = values.get(key);
            if (value == null) {
                return defaultVal;
            }
            if (value instanceof Number num) {
                double d = num.doubleValue();
                if (d != (int) d) {
                    throw new IllegalArgumentException(path + key + ": expected integer");
                }
                return (int) d;
            }
            throw new IllegalArgumentException(path + key + ": expected integer");
        }

        <E extends Enum<E>> E enumValue(String key, Class<E> type) {
            String value = string(key);
            try {
                return Enum.valueOf(type, value.trim().toUpperCase(Locale.ROOT));
            } catch (IllegalArgumentException ex) {
                throw new IllegalArgumentException(path + key + ": unknown " + value, ex);
            }
        }
    }
}

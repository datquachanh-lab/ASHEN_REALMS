package com.ashenrealms.rpg.config;

import com.ashenrealms.rpg.skills.*;
import org.bukkit.configuration.file.FileConfiguration;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

public final class SkillConfigLoader {
    private SkillConfigLoader() {}

    public static SkillCatalog load(FileConfiguration config) {
        Row root = new Row("", config.getValues(false));
        int version = root.integer("schema-version");
        if (version != 1) throw new IllegalArgumentException("schema-version: unsupported " + version);
        List<SkillDefinition> definitions = new ArrayList<>();
        for (Object item : root.list("skills")) {
            Row row = Row.of("skills[" + definitions.size() + "]", item);
            String id = row.string("id");
            definitions.add(definition(id, new Row("skills." + id + ".", row.values)));
        }
        return SkillCatalog.build(version, definitions);
    }

    private static SkillDefinition definition(String id, Row r) {
        List<SkillPhase> phases = new ArrayList<>();
        for (Object item : r.list("phases")) {
            Row phase = Row.of(r.path + "phases[" + phases.size() + "]", item);
            phases.add(new SkillPhase(phase.symbol("kind", SkillPhase.Kind.class), phase.flag("can-dodge"),
                    phase.flag("can-crit"), phase.flag("applies-poise"), phase.flag("can-parry")));
        }
        Row params = Row.of(r.path + "parameters", r.values.get("parameters"));
        Map<String, Double> parameters = new HashMap<>();
        for (Object key : params.values.keySet()) {
            if (!(key instanceof String name)) throw new IllegalArgumentException(params.path + "expected string key");
            parameters.put(name, params.number(name));
        }
        return new SkillDefinition(id, r.symbol("owner-type", SkillDefinition.OwnerType.class), r.string("owner-id"),
                r.integer("slot"), r.symbol("behavior-id", SkillBehaviorId.class),
                r.symbol("resource-type", SkillDefinition.Resource.class), r.number("base-cost"),
                r.number("cooldown-sec"), r.number("cast-time-sec"), r.number("duration-sec"), r.number("base-power"),
                r.number("multiplier"), r.integer("hits"), r.string("scaling-stat"), r.string("element"),
                r.number("base-poise"), r.integer("aoe-targets"), r.number("range"), r.number("radius"),
                r.number("angle-deg"), r.flag("is-ultimate"), r.flag("is-heal"), r.flag("is-shield"),
                r.flag("party-scale"), r.flag("micro-gcd"), phases, parameters);
    }

    private record Row(String path, Map<?, ?> values) {
        static Row of(String path, Object raw) {
            if (raw instanceof Map<?, ?> map) return new Row(path + ".", map);
            throw new IllegalArgumentException(path + ": expected mapping");
        }

        <T> T field(String key, Class<T> type) {
            Object value = values.get(key);
            if (type.isInstance(value)) return type.cast(value);
            throw new IllegalArgumentException(path + key + ": expected " + type.getSimpleName());
        }

        String string(String key) { return field(key, String.class); }
        boolean flag(String key) { return field(key, Boolean.class); }
        List<?> list(String key) { return field(key, List.class); }
        double number(String key) { return field(key, Number.class).doubleValue(); }

        int integer(String key) {
            double value = number(key);
            if (value != (int) value) throw new IllegalArgumentException(path + key + ": expected integer");
            return (int) value;
        }

        <E extends Enum<E>> E symbol(String key, Class<E> type) {
            String value = string(key);
            try {
                return Enum.valueOf(type, value.toUpperCase(Locale.ROOT));
            } catch (IllegalArgumentException ex) {
                throw new IllegalArgumentException(path + key + ": unknown " + value, ex);
            }
        }
    }
}

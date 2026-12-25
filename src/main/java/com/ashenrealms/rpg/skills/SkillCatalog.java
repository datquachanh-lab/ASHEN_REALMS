package com.ashenrealms.rpg.skills;

import java.util.Collection;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

public final class SkillCatalog {
    private final Map<String, SkillDefinition> byId;

    private SkillCatalog(Map<String, SkillDefinition> definitions) {
        byId = Map.copyOf(definitions);
    }

    public static SkillCatalog build(int schemaVersion, List<SkillDefinition> definitions) {
        if (schemaVersion != 1) throw new IllegalArgumentException("schema-version: expected 1");
        Map<String, SkillDefinition> entries = new HashMap<>();
        for (SkillDefinition definition : definitions) {
            SkillCatalogValidator.validate(definition);
            if (entries.putIfAbsent(definition.id(), definition) != null) {
                throw new IllegalArgumentException("skills." + definition.id() + ".id: duplicate");
            }
        }
        for (SkillBehaviorId expected : SkillBehaviorId.values()) {
            if (!entries.containsKey(expected.id())) {
                throw new IllegalArgumentException("skills." + expected.id() + ".id: missing");
            }
        }
        return new SkillCatalog(entries);
    }

    public SkillDefinition get(String id) {
        SkillDefinition definition = byId.get(id);
        if (definition == null) throw new IllegalArgumentException("skills." + id + ": unknown");
        return definition;
    }

    public Collection<SkillDefinition> definitions() {
        return byId.values();
    }
}

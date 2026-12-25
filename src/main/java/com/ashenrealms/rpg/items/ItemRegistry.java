package com.ashenrealms.rpg.items;

import java.util.Collection;
import java.util.Collections;
import java.util.EnumMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Optional;

/**
 * Immutable registry of M3 item templates, materials, enhancement stones, runes, and sets.
 */
public final class ItemRegistry {

    private final Map<String, ItemTemplate> templates;
    private final Map<String, MaterialDefinition> materials;
    private final Map<Tier, EnhancementStoneDefinition> stonesByTier;
    private final Map<String, EnhancementStoneDefinition> stonesById;
    private final Map<String, RuneDefinition> runes;
    private final Map<String, SetDefinition> sets;

    public ItemRegistry(
            Collection<ItemTemplate> templates,
            Collection<MaterialDefinition> materials,
            Collection<EnhancementStoneDefinition> stones,
            Collection<RuneDefinition> runes,
            Collection<SetDefinition> sets
    ) {
        Objects.requireNonNull(templates, "templates must not be null");
        Objects.requireNonNull(materials, "materials must not be null");
        Objects.requireNonNull(stones, "stones must not be null");
        Objects.requireNonNull(runes, "runes must not be null");
        Objects.requireNonNull(sets, "sets must not be null");

        Map<String, ItemTemplate> tplMap = new LinkedHashMap<>();
        for (ItemTemplate template : templates) {
            if (tplMap.put(template.templateId(), template) != null) {
                throw new IllegalArgumentException("Duplicate templateId: " + template.templateId());
            }
        }

        Map<String, MaterialDefinition> matMap = new LinkedHashMap<>();
        for (MaterialDefinition material : materials) {
            if (matMap.put(material.id(), material) != null) {
                throw new IllegalArgumentException("Duplicate material id: " + material.id());
            }
        }

        Map<Tier, EnhancementStoneDefinition> stoneTierMap = new EnumMap<>(Tier.class);
        Map<String, EnhancementStoneDefinition> stoneIdMap = new LinkedHashMap<>();
        for (EnhancementStoneDefinition stone : stones) {
            if (stoneTierMap.put(stone.tier(), stone) != null) {
                throw new IllegalArgumentException("Duplicate stone tier: " + stone.tier());
            }
            if (stoneIdMap.put(stone.id(), stone) != null) {
                throw new IllegalArgumentException("Duplicate stone id: " + stone.id());
            }
        }

        Map<String, RuneDefinition> runeMap = new LinkedHashMap<>();
        for (RuneDefinition rune : runes) {
            if (runeMap.put(rune.id(), rune) != null) {
                throw new IllegalArgumentException("Duplicate rune id: " + rune.id());
            }
        }

        Map<String, SetDefinition> setMap = new LinkedHashMap<>();
        for (SetDefinition setDef : sets) {
            if (setMap.put(setDef.id(), setDef) != null) {
                throw new IllegalArgumentException("Duplicate set id: " + setDef.id());
            }
        }

        this.templates = Collections.unmodifiableMap(tplMap);
        this.materials = Collections.unmodifiableMap(matMap);
        this.stonesByTier = Collections.unmodifiableMap(stoneTierMap);
        this.stonesById = Collections.unmodifiableMap(stoneIdMap);
        this.runes = Collections.unmodifiableMap(runeMap);
        this.sets = Collections.unmodifiableMap(setMap);
    }

    public Optional<ItemTemplate> findTemplate(String templateId) {
        return templateId == null ? Optional.empty() : Optional.ofNullable(templates.get(templateId));
    }

    public ItemTemplate requireTemplate(String templateId) {
        return findTemplate(templateId)
                .orElseThrow(() -> new IllegalArgumentException("Unknown item template: " + templateId));
    }

    public Map<String, ItemTemplate> getTemplates() {
        return templates;
    }

    public List<ItemTemplate> templatesBySlot(EquipmentSlot slot) {
        Objects.requireNonNull(slot, "slot must not be null");
        return templates.values().stream()
                .filter(t -> t.slot() == slot)
                .toList();
    }

    public List<ItemTemplate> templatesByWeaponType(WeaponType weaponType) {
        Objects.requireNonNull(weaponType, "weaponType must not be null");
        return templates.values().stream()
                .filter(t -> t.weaponType() == weaponType)
                .toList();
    }

    public Optional<MaterialDefinition> findMaterial(String materialId) {
        return materialId == null ? Optional.empty() : Optional.ofNullable(materials.get(materialId));
    }

    public Map<String, MaterialDefinition> getMaterials() {
        return materials;
    }

    public Optional<EnhancementStoneDefinition> findStone(Tier tier) {
        return tier == null ? Optional.empty() : Optional.ofNullable(stonesByTier.get(tier));
    }

    public Optional<EnhancementStoneDefinition> findStoneById(String stoneId) {
        return stoneId == null ? Optional.empty() : Optional.ofNullable(stonesById.get(stoneId));
    }

    public Map<Tier, EnhancementStoneDefinition> getStonesByTier() {
        return stonesByTier;
    }

    public Optional<RuneDefinition> findRune(String runeId) {
        return runeId == null ? Optional.empty() : Optional.ofNullable(runes.get(runeId));
    }

    public Map<String, RuneDefinition> getRunes() {
        return runes;
    }

    public Optional<SetDefinition> findSet(String setId) {
        return setId == null ? Optional.empty() : Optional.ofNullable(sets.get(setId));
    }

    public Map<String, SetDefinition> getSets() {
        return sets;
    }
}

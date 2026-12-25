package com.ashenrealms.rpg.items;

import com.ashenrealms.rpg.stats.StatType;

import java.util.Collections;
import java.util.EnumMap;
import java.util.Locale;
import java.util.Map;
import java.util.Objects;
import java.util.Set;
import java.util.stream.Collectors;

/**
 * Immutable equipment template loaded from {@code config/items.yml}.
 */
public record ItemTemplate(
        String templateId,
        String displayName,
        EquipmentSlot slot,
        EquipmentCategory category,
        Set<String> allowedClasses,
        WeaponType weaponType,
        AccessoryType accessoryType,
        String setId,
        double baseWeaponPower,
        Map<StatType, Double> baseStats,
        int baseMaxDurability,
        int maxSockets,
        String craftMaterialA,
        String craftMaterialB,
        AssetDescriptor asset
) {
    public ItemTemplate {
        if (templateId == null || templateId.isBlank()) {
            throw new IllegalArgumentException("templateId must not be blank");
        }
        if (displayName == null || displayName.isBlank()) {
            throw new IllegalArgumentException("displayName must not be blank");
        }
        Objects.requireNonNull(slot, "slot must not be null");
        Objects.requireNonNull(category, "category must not be null");
        Objects.requireNonNull(allowedClasses, "allowedClasses must not be null");
        Objects.requireNonNull(baseStats, "baseStats must not be null");
        Objects.requireNonNull(asset, "asset must not be null");

        if (baseMaxDurability < 1) {
            throw new IllegalArgumentException("baseMaxDurability must be >= 1, got: " + baseMaxDurability);
        }
        if (maxSockets < 0) {
            throw new IllegalArgumentException("maxSockets must be >= 0, got: " + maxSockets);
        }
        if (!Double.isFinite(baseWeaponPower) || baseWeaponPower < 0.0) {
            throw new IllegalArgumentException("baseWeaponPower must be finite and >= 0, got: " + baseWeaponPower);
        }

        if (slot == EquipmentSlot.WEAPON && weaponType == null) {
            throw new IllegalArgumentException("WEAPON template must specify weaponType: " + templateId);
        }
        if (slot != EquipmentSlot.WEAPON && weaponType != null) {
            throw new IllegalArgumentException("Non-WEAPON template must not specify weaponType: " + templateId);
        }
        if (slot.isAccessory() && (accessoryType == null || accessoryType.getSlot() != slot)) {
            throw new IllegalArgumentException("Accessory template must match accessoryType: " + templateId);
        }
        if (!slot.isAccessory() && accessoryType != null) {
            throw new IllegalArgumentException("Non-accessory template must not specify accessoryType: " + templateId);
        }

        allowedClasses = allowedClasses.stream()
                .filter(c -> c != null && !c.isBlank())
                .map(c -> c.trim().toLowerCase(Locale.ROOT))
                .collect(Collectors.toUnmodifiableSet());

        if (category == EquipmentCategory.CLASS_BOUND && allowedClasses.isEmpty()) {
            throw new IllegalArgumentException("CLASS_BOUND template must declare allowedClasses: " + templateId);
        }

        setId = (setId == null || setId.isBlank()) ? null : setId.trim();
        craftMaterialA = (craftMaterialA == null || craftMaterialA.isBlank()) ? null : craftMaterialA.trim();
        craftMaterialB = (craftMaterialB == null || craftMaterialB.isBlank()) ? null : craftMaterialB.trim();

        EnumMap<StatType, Double> statsCopy = new EnumMap<>(StatType.class);
        for (Map.Entry<StatType, Double> entry : baseStats.entrySet()) {
            Objects.requireNonNull(entry.getKey(), "stat key must not be null");
            double val = Objects.requireNonNull(entry.getValue(), "stat value must not be null");
            if (!Double.isFinite(val)) {
                throw new IllegalArgumentException("baseStat must be finite: " + entry.getKey());
            }
            statsCopy.put(entry.getKey(), val);
        }
        baseStats = Collections.unmodifiableMap(statsCopy);
    }

    public boolean isAllowedForClass(String classId) {
        if (category == EquipmentCategory.UNIVERSAL) {
            return true;
        }
        if (classId == null || classId.isBlank()) {
            return false;
        }
        return allowedClasses.contains(classId.trim().toLowerCase(Locale.ROOT));
    }

    public double scaledWeaponPower(Tier tier, Rarity rarity) {
        Objects.requireNonNull(tier, "tier must not be null");
        Objects.requireNonNull(rarity, "rarity must not be null");
        return baseWeaponPower * tier.getMultiplier() * rarity.getMultiplier();
    }

    public Map<StatType, Double> scaledStats(Tier tier, Rarity rarity) {
        Objects.requireNonNull(tier, "tier must not be null");
        Objects.requireNonNull(rarity, "rarity must not be null");
        if (baseStats.isEmpty()) {
            return Map.of();
        }
        double factor = tier.getMultiplier() * rarity.getMultiplier();
        EnumMap<StatType, Double> scaled = new EnumMap<>(StatType.class);
        for (Map.Entry<StatType, Double> entry : baseStats.entrySet()) {
            scaled.put(entry.getKey(), entry.getValue() * factor);
        }
        return Collections.unmodifiableMap(scaled);
    }
}

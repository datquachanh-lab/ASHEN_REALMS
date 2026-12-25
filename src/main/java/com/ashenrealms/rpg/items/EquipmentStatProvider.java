package com.ashenrealms.rpg.items;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.stats.ModifierOperation;
import com.ashenrealms.rpg.stats.StatModifier;
import com.ashenrealms.rpg.stats.StatModifierProvider;
import com.ashenrealms.rpg.stats.StatModifierSource;
import com.ashenrealms.rpg.stats.StatType;

import java.util.ArrayList;
import java.util.Collection;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;

/**
 * Pure-Java {@link StatModifierProvider} contributing {@link StatModifierSource#EQUIPMENT}
 * modifiers from equipped Weapon/Armor/Accessories, socketed Runes, and 2/4/6 Set Bonuses.
 *
 * <p>Never emits Weapon Power into {@code StatModifierSource.EQUIPMENT} (handled solely by
 * {@code WeaponPowerBridge} at {@code DamageInput.Power.base()} per M3-Q05 Option A).
 * Broken items ({@code durability == 0}) contribute 0 stats, 0 rune bonuses, and 0 set pieces.
 */
public final class EquipmentStatProvider implements StatModifierProvider {

    private final EquipmentManager equipmentManager;
    private final ItemRegistry registry;

    public EquipmentStatProvider(EquipmentManager equipmentManager) {
        this.equipmentManager = Objects.requireNonNull(equipmentManager, "equipmentManager must not be null");
        this.registry = equipmentManager.getRegistry();
    }

    @Override
    public Collection<StatModifier> getStatModifiers(CharacterData data) {
        Objects.requireNonNull(data, "data must not be null");
        EquipmentLoadout loadout = equipmentManager.getEffectiveLoadout(data.getUuid());
        if (loadout.isEmpty()) {
            return List.of();
        }

        List<StatModifier> modifiers = new ArrayList<>();
        Map<String, Integer> setCounts = new HashMap<>();

        for (Map.Entry<EquipmentSlot, ItemInstance> entry : loadout.slots().entrySet()) {
            EquipmentSlot slot = entry.getKey();
            ItemInstance item = entry.getValue();
            if (item.isBroken() || item.generation() != data.generation()) {
                continue;
            }

            ItemTemplate template = registry.findTemplate(item.templateId()).orElse(null);
            if (template == null) {
                continue;
            }

            // 1. Item base stats scaled by Tier x Rarity (weapon power is excluded per M3-Q05=A)
            Map<StatType, Double> scaledStats = template.scaledStats(item.tier(), item.rarity());
            for (Map.Entry<StatType, Double> statEntry : scaledStats.entrySet()) {
                double value = statEntry.getValue();
                if (value != 0.0) {
                    modifiers.add(new StatModifier(
                            "equip:slot:" + slot.name() + ":" + item.instanceId() + ":" + statEntry.getKey().getKey(),
                            StatModifierSource.EQUIPMENT,
                            statEntry.getKey(),
                            ModifierOperation.FLAT,
                            value
                    ));
                }
            }

            // 2. Socketed runes scaled by Base x RuneLevel x Rarity
            List<String> runes = item.sockets().socketedRunes();
            for (int i = 0; i < runes.size(); i++) {
                var bonus = resolveRune(registry, runes.get(i), item.rarity());
                if (bonus.isEmpty()) continue;
                var resolved = bonus.get();
                for (Map.Entry<StatType, Double> runeStat : resolved.definition().statBonuses().entrySet()) {
                    double value = resolved.value(runeStat.getKey());
                    if (value != 0.0) {
                        modifiers.add(new StatModifier(
                                "equip:rune:" + slot.name() + ":" + item.instanceId() + ":" + i + ":" + runeStat.getKey().getKey(),
                                StatModifierSource.EQUIPMENT,
                                runeStat.getKey(),
                                ModifierOperation.FLAT,
                                value
                        ));
                    }
                }
            }

            // 3. Track non-broken set piece counts
            if (template.setId() != null) {
                setCounts.merge(template.setId(), 1, Integer::sum);
            }
        }

        // 4. Set bonuses for 2/4/6 piece thresholds
        for (Map.Entry<String, Integer> setEntry : setCounts.entrySet()) {
            int count = setEntry.getValue();
            if (count < 2) {
                continue;
            }
            SetDefinition setDef = registry.findSet(setEntry.getKey()).orElse(null);
            if (setDef == null) {
                continue;
            }
            Map<StatType, Double> bonuses = setDef.activeBonuses(count);
            for (Map.Entry<StatType, Double> bonusEntry : bonuses.entrySet()) {
                double value = bonusEntry.getValue();
                if (value != 0.0) {
                    modifiers.add(new StatModifier(
                            "equip:set:" + setDef.id() + ":" + bonusEntry.getKey().getKey(),
                            StatModifierSource.EQUIPMENT,
                            bonusEntry.getKey(),
                            ModifierOperation.FLAT,
                            value
                    ));
                }
            }
        }

        return List.copyOf(modifiers);
    }

    /** Potential per-socket values. Effective equipment and durability gates stay with the caller. */
    public record RuneBonus(RuneDefinition definition, int level, Rarity rarity) {
        public double value(StatType type) {
            return definition.statBonuses().getOrDefault(type, 0.0) * (level * rarity.getMultiplier());
        }
    }

    public static java.util.Optional<RuneBonus> resolveRune(ItemRegistry registry, String raw, Rarity rarity) {
        var spec = parseRuneSpec(raw);
        return registry.findRune(spec.runeId()).map(rune -> new RuneBonus(rune, spec.level(), rarity));
    }

    private record RuneSpec(String runeId, int level) {}

    /**
     * Parses optional {@code rune_id:level} syntax, defaulting {@code level} to {@code 1}.
     */
    static RuneSpec parseRuneSpec(String raw) {
        int colon = raw.lastIndexOf(':');
        if (colon > 0 && colon < raw.length() - 1) {
            String suffix = raw.substring(colon + 1).trim();
            try {
                int level = Integer.parseInt(suffix);
                if (level >= 1) {
                    return new RuneSpec(raw.substring(0, colon).trim(), level);
                }
            } catch (NumberFormatException ignored) {
                // Treat the entire string as the rune id
            }
        }
        return new RuneSpec(raw.trim(), 1);
    }
}

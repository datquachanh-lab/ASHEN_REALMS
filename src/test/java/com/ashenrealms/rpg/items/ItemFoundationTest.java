package com.ashenrealms.rpg.items;

import com.ashenrealms.rpg.stats.StatType;
import org.junit.jupiter.api.Test;

import java.io.IOException;
import java.io.InputStream;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

import static org.junit.jupiter.api.Assertions.*;

class ItemFoundationTest {

    @Test
    void tierBoundsAndMultipliers() {
        assertEquals(1, Tier.T1.getValue());
        assertEquals(7, Tier.T7.getValue());
        assertEquals(1.00, Tier.T1.getMultiplier(), 1e-9);
        assertEquals(2.35, Tier.T7.getMultiplier(), 1e-9);
        assertTrue(Tier.T7.isMax());
        assertTrue(Tier.T7.next().isEmpty());
        assertEquals(Tier.T2, Tier.T1.next().orElseThrow());

        assertThrows(IllegalArgumentException.class, () -> Tier.fromValue(0));
        assertThrows(IllegalArgumentException.class, () -> Tier.fromValue(8));
    }

    @Test
    void rarityExactMasterBlueprintMultipliers() {
        assertEquals(1.00, Rarity.COMMON.getMultiplier(), 1e-9);
        assertEquals(1.08, Rarity.UNCOMMON.getMultiplier(), 1e-9);
        assertEquals(1.18, Rarity.RARE.getMultiplier(), 1e-9);
        assertEquals(1.32, Rarity.EPIC.getMultiplier(), 1e-9);
        assertEquals(1.50, Rarity.LEGENDARY.getMultiplier(), 1e-9);
        assertEquals(1.75, Rarity.MYTHIC.getMultiplier(), 1e-9);
    }

    @Test
    void weaponTypesCoverTwelveLinesThreePerClass() {
        assertEquals(12, WeaponType.values().length);
        assertEquals(3, WeaponType.forClassId("vanguard").size());
        assertEquals(3, WeaponType.forClassId("arcanist").size());
        assertEquals(3, WeaponType.forClassId("ranger").size());
        assertEquals(3, WeaponType.forClassId("warden").size());
    }

    @Test
    void durabilityStateEnforcesDomainBounds() {
        DurabilityState full = DurabilityState.full(100);
        assertFalse(full.isBroken());
        assertEquals(1.0, full.ratio(), 1e-9);

        DurabilityState damaged = full.withDamage(120);
        assertTrue(damaged.isBroken());
        assertEquals(0, damaged.current());

        DurabilityState repaired = damaged.repairedBy(40);
        assertEquals(40, repaired.current());
        assertEquals(100, repaired.repairedFull().current());

        assertThrows(IllegalArgumentException.class, () -> new DurabilityState(-1, 100));
        assertThrows(IllegalArgumentException.class, () -> new DurabilityState(101, 100));
        assertThrows(IllegalArgumentException.class, () -> new DurabilityState(0, 0));
    }

    @Test
    void socketStateAndSetBonusBehavior() {
        SocketState state = SocketState.EMPTY
                .withUnlockedSocket()
                .withBrokenSocket()
                .withSocketedRune("rune_ruby");
        assertEquals(1, state.unlockedSockets());
        assertEquals(1, state.brokenSockets());
        assertEquals(0, state.freeSockets());
        assertThrows(IllegalStateException.class, () -> state.withSocketedRune("rune_sapphire"));

        SocketState repaired = state.withRepairedBrokenSocket();
        assertEquals(2, repaired.unlockedSockets());
        assertEquals(0, repaired.brokenSockets());
        assertEquals(1, repaired.freeSockets());

        SetDefinition setDef = new SetDefinition(
                "test_set",
                "Test Set",
                Set.of("a", "b", "c", "d", "e", "f"),
                Map.of(StatType.DEF, 5.0),
                Map.of(StatType.STR, 4.0),
                Map.of(StatType.CRIT, 3.0)
        );
        assertTrue(setDef.activeBonuses(1).isEmpty());
        assertEquals(Map.of(StatType.DEF, 5.0), setDef.activeBonuses(2));
        assertEquals(Map.of(StatType.DEF, 5.0, StatType.STR, 4.0), setDef.activeBonuses(4));
        assertEquals(Map.of(StatType.DEF, 5.0, StatType.STR, 4.0, StatType.CRIT, 3.0), setDef.activeBonuses(6));
    }

    @Test
    void itemInstanceIsImmutableAndTracksLegacyEnhancement() {
        ItemTemplate template = new ItemTemplate(
                "wpn_test",
                "Test Blade",
                EquipmentSlot.WEAPON,
                EquipmentCategory.CLASS_BOUND,
                Set.of("vanguard"),
                WeaponType.GREATSWORD,
                null,
                null,
                20.0,
                Map.of(StatType.STR, 10.0),
                120,
                3,
                "mat_floor_01",
                "mat_floor_02",
                new AssetDescriptor("IRON_SWORD", "ashen:weapon/test", null)
        );

        UUID id = UUID.randomUUID();
        UUID owner = UUID.randomUUID();
        ItemInstance base = ItemInstance.createNew(id, owner, template, Rarity.EPIC);
        assertEquals(Tier.T1, base.tier());
        assertEquals(120, base.durability().current());
        assertEquals(0, base.revision());
        assertFalse(base.isLegacyEnhanced());

        ItemInstance upgraded = base.withTier(Tier.T3).withNextRevision();
        assertEquals(Tier.T1, base.tier());
        assertEquals(Tier.T3, upgraded.tier());
        assertEquals(1, upgraded.revision());

        ItemInstance legacy = new ItemInstance(
                id, owner, "wpn_test", Rarity.RARE, Tier.T1,
                DurabilityState.full(100), 0, 5, SocketState.EMPTY);
        assertTrue(legacy.isLegacyEnhanced());
        assertEquals(5, legacy.enhancementLevel());
    }

    @Test
    void loadsItemsAndRunesConfigsFromResources() throws IOException {
        try (InputStream itemsStream = getClass().getResourceAsStream("/config/items.yml");
             InputStream runesStream = getClass().getResourceAsStream("/config/runes.yml")) {
            assertNotNull(itemsStream, "config/items.yml must exist on classpath");
            assertNotNull(runesStream, "config/runes.yml must exist on classpath");

            ItemRegistry registry = ItemConfigLoader.loadFromStreams(itemsStream, runesStream);

            assertEquals(14, registry.getMaterials().size());
            assertEquals(7, registry.getStonesByTier().size());
            assertEquals(6, registry.getRunes().size());
            assertFalse(registry.getSets().isEmpty());

            List<ItemTemplate> weapons = registry.templatesBySlot(EquipmentSlot.WEAPON);
            assertEquals(12, weapons.size());
            for (WeaponType wt : WeaponType.values()) {
                assertEquals(1, registry.templatesByWeaponType(wt).size(), "Missing weapon line: " + wt);
            }

            assertFalse(registry.templatesBySlot(EquipmentSlot.HELMET).isEmpty());
            assertFalse(registry.templatesBySlot(EquipmentSlot.CHESTPLATE).isEmpty());
            assertFalse(registry.templatesBySlot(EquipmentSlot.LEGGINGS).isEmpty());
            assertFalse(registry.templatesBySlot(EquipmentSlot.BOOTS).isEmpty());
            assertFalse(registry.templatesBySlot(EquipmentSlot.RING).isEmpty());
            assertFalse(registry.templatesBySlot(EquipmentSlot.AMULET).isEmpty());

            ItemTemplate greatsword = registry.requireTemplate("wpn_vanguard_greatsword");
            assertEquals(
                    greatsword.baseWeaponPower() * Tier.T4.getMultiplier() * Rarity.MYTHIC.getMultiplier(),
                    greatsword.scaledWeaponPower(Tier.T4, Rarity.MYTHIC),
                    1e-9
            );
        }
    }
}

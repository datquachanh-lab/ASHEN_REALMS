package com.ashenrealms.rpg;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.resources.CharacterResources;
import com.ashenrealms.rpg.resources.ResourceChangeListener;
import com.ashenrealms.rpg.resources.ResourceManager;
import com.ashenrealms.rpg.resources.ResourceMaxChangePolicy;
import com.ashenrealms.rpg.resources.ResourceOperationResult;
import com.ashenrealms.rpg.resources.ResourceType;
import com.ashenrealms.rpg.stats.CharacterStats;
import com.ashenrealms.rpg.stats.ClassModifierRegistry;
import com.ashenrealms.rpg.stats.RaceModifierRegistry;
import com.ashenrealms.rpg.stats.StatConfig;
import com.ashenrealms.rpg.stats.StatManager;
import org.junit.jupiter.api.Test;

import java.util.EnumMap;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicInteger;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

/**
 * Covers Scope G Resource tests: creation, consume, restore, bounds, max change policies,
 * boundary/invalid inputs, non-refill guarantee on login/reload/recalc, and observer hooks.
 */
class ResourceFoundationTest {

    @Test
    void createsValidResourcesAndConsumesRestoresWithinBounds() {
        UUID uuid = UUID.randomUUID();
        ResourceManager manager = new ResourceManager(ResourceMaxChangePolicy.CLAMP_CURRENT);
        StatManager statManager = new StatManager(
                StatConfig.defaults(),
                RaceModifierRegistry.blueprintDefaults(),
                ClassModifierRegistry.blueprintDefaults()
        );

        CharacterData data = CharacterData.createNew(uuid, "Elf", Race.HIGH_ELF, 1, 1L);
        CharacterStats stats = statManager.recalculate(data);
        manager.initializeOrSync(uuid, stats);

        // High Elf: HP 98.0, MP 52.5, STA 100.0, POISE 50.0
        assertEquals(98.0, manager.getCurrent(uuid, ResourceType.HP), 1e-6);
        assertEquals(52.5, manager.getCurrent(uuid, ResourceType.MP), 1e-6);
        assertEquals(100.0, manager.getCurrent(uuid, ResourceType.STA), 1e-6);
        assertEquals(50.0, manager.getCurrent(uuid, ResourceType.POISE), 1e-6);

        // Consume MP
        assertEquals(ResourceOperationResult.SUCCESS, manager.consume(uuid, ResourceType.MP, 20.0));
        assertEquals(32.5, manager.getCurrent(uuid, ResourceType.MP), 1e-6);

        // Reject consume exceeding current (must NOT go negative!)
        assertEquals(ResourceOperationResult.INSUFFICIENT_RESOURCE, manager.consume(uuid, ResourceType.MP, 40.0));
        assertEquals(32.5, manager.getCurrent(uuid, ResourceType.MP), 1e-6);

        // Restore capped at max
        assertEquals(ResourceOperationResult.SUCCESS, manager.restore(uuid, ResourceType.MP, 100.0));
        assertEquals(52.5, manager.getCurrent(uuid, ResourceType.MP), 1e-6);
        assertEquals(ResourceOperationResult.ALREADY_FULL, manager.restore(uuid, ResourceType.MP, 5.0));
    }

    @Test
    void maxResourceChangesApplyClampPolicyAndNeverAutoRefillOnReloginOrRecalc() {
        UUID uuid = UUID.randomUUID();
        ResourceManager manager = new ResourceManager(ResourceMaxChangePolicy.CLAMP_CURRENT);
        StatManager statManager = new StatManager(
                StatConfig.defaults(),
                RaceModifierRegistry.blueprintDefaults(),
                ClassModifierRegistry.blueprintDefaults()
        );

        CharacterData data = CharacterData.createNew(uuid, "Warrior", Race.HUMAN, 1, 1L);
        CharacterStats stats = statManager.recalculate(data);
        manager.initializeOrSync(uuid, stats);

        // Deplete HP to 40/100 and STA to 30/100
        assertEquals(ResourceOperationResult.SUCCESS, manager.consume(uuid, ResourceType.HP, 60.0));
        assertEquals(ResourceOperationResult.SUCCESS, manager.consume(uuid, ResourceType.STA, 70.0));

        // Increase Max HP to 150 -> current MUST remain 40 (no auto-refill!)
        assertEquals(ResourceOperationResult.SUCCESS, manager.setMax(uuid, ResourceType.HP, 150.0));
        assertEquals(150.0, manager.getMax(uuid, ResourceType.HP), 1e-6);
        assertEquals(40.0, manager.getCurrent(uuid, ResourceType.HP), 1e-6);

        // Decrease Max STA to 20 -> current clamps from 30 down to 20
        assertEquals(ResourceOperationResult.SUCCESS, manager.setMax(uuid, ResourceType.STA, 20.0));
        assertEquals(20.0, manager.getMax(uuid, ResourceType.STA), 1e-6);
        assertEquals(20.0, manager.getCurrent(uuid, ResourceType.STA), 1e-6);

        // Simulate re-login / reload / stat recalculation -> initializeOrSync MUST NOT auto-refill HP!
        CharacterStats recalculated = statManager.recalculate(data);
        manager.initializeOrSync(uuid, recalculated);
        assertEquals(40.0, manager.getCurrent(uuid, ResourceType.HP), 1e-6);
        assertEquals(100.0, manager.getMax(uuid, ResourceType.HP), 1e-6);
    }

    @Test
    void preserveRatioPolicyScalesCurrentProportionally() {
        UUID uuid = UUID.randomUUID();
        ResourceManager manager = new ResourceManager(ResourceMaxChangePolicy.PRESERVE_RATIO);
        Map<ResourceType, Double> initial = new EnumMap<>(ResourceType.class);
        initial.put(ResourceType.HP, 100.0);
        initial.put(ResourceType.MP, 100.0);
        initial.put(ResourceType.STA, 100.0);
        initial.put(ResourceType.POISE, 100.0);

        CharacterResources res = new CharacterResources(uuid, initial);
        assertEquals(ResourceOperationResult.SUCCESS, res.consume(ResourceType.MP, 50.0)); // 50/100 = 50%
        assertEquals(ResourceOperationResult.SUCCESS, res.updateMax(ResourceType.MP, 200.0, ResourceMaxChangePolicy.PRESERVE_RATIO));
        assertEquals(100.0, res.getCurrent(ResourceType.MP), 1e-6); // 50% of 200
    }

    @Test
    void rejectsInvalidAmountsBoundaryCasesAndFiresObserverListeners() {
        UUID uuid = UUID.randomUUID();
        ResourceManager manager = new ResourceManager(ResourceMaxChangePolicy.CLAMP_CURRENT);
        AtomicInteger consumeEvents = new AtomicInteger();
        AtomicInteger restoreEvents = new AtomicInteger();
        AtomicInteger maxEvents = new AtomicInteger();

        manager.registerListener(new ResourceChangeListener() {
            @Override
            public void onResourceConsumed(UUID ownerUuid, ResourceType type, double amount, double newCurrent) {
                consumeEvents.incrementAndGet();
            }

            @Override
            public void onResourceRestored(UUID ownerUuid, ResourceType type, double amount, double newCurrent) {
                restoreEvents.incrementAndGet();
            }

            @Override
            public void onResourceMaxUpdated(UUID ownerUuid, ResourceType type, double newMax, double newCurrent) {
                maxEvents.incrementAndGet();
            }
        });

        // Uninitialized player returns RESOURCE_NOT_FOUND
        assertEquals(ResourceOperationResult.RESOURCE_NOT_FOUND, manager.consume(uuid, ResourceType.HP, 10.0));

        Map<ResourceType, Double> initMax = new EnumMap<>(ResourceType.class);
        initMax.put(ResourceType.HP, 100.0);
        initMax.put(ResourceType.MP, 50.0);
        initMax.put(ResourceType.STA, 100.0);
        initMax.put(ResourceType.POISE, 50.0);

        assertThrows(IllegalArgumentException.class, () -> {
            Map<ResourceType, Double> bad = new EnumMap<>(initMax);
            bad.put(ResourceType.HP, 0.0); // HP minMaximum is 1.0
            new CharacterResources(uuid, bad);
        });

        CharacterStats stats = new StatManager(null, null, null).recalculateUnassigned(uuid);
        manager.initializeOrSync(uuid, stats);

        // Invalid amounts rejected
        assertEquals(ResourceOperationResult.INVALID_AMOUNT, manager.consume(uuid, ResourceType.HP, 0.0));
        assertEquals(ResourceOperationResult.INVALID_AMOUNT, manager.consume(uuid, ResourceType.HP, -5.0));
        assertEquals(ResourceOperationResult.INVALID_AMOUNT, manager.consume(uuid, ResourceType.HP, Double.NaN));
        assertEquals(ResourceOperationResult.INVALID_AMOUNT, manager.restore(uuid, ResourceType.HP, Double.POSITIVE_INFINITY));
        assertEquals(ResourceOperationResult.INVALID_AMOUNT, manager.setMax(uuid, ResourceType.HP, 0.0));
        assertEquals(ResourceOperationResult.INVALID_AMOUNT, manager.setMax(uuid, ResourceType.MP, -1.0));

        // Exact boundary consume (100.0 -> 0.0) & overflow-safe restore
        assertEquals(ResourceOperationResult.SUCCESS, manager.consume(uuid, ResourceType.HP, 100.0));
        assertEquals(0.0, manager.getCurrent(uuid, ResourceType.HP), 1e-6);
        assertEquals(ResourceOperationResult.SUCCESS, manager.restore(uuid, ResourceType.HP, Double.MAX_VALUE));
        assertEquals(100.0, manager.getCurrent(uuid, ResourceType.HP), 1e-6);
        assertEquals(ResourceOperationResult.SUCCESS, manager.setMax(uuid, ResourceType.HP, 120.0));

        assertEquals(1, consumeEvents.get());
        assertEquals(1, restoreEvents.get());
        assertEquals(1, maxEvents.get());
    }
}

package com.ashenrealms.rpg.combat;

import com.ashenrealms.rpg.combat.CombatTarget.NonPlayerTarget;
import org.junit.jupiter.api.Test;
import java.util.Map;
import java.util.UUID;
import static org.junit.jupiter.api.Assertions.*;

class MobGenerationRetentionTest {
    private final CombatClock clock = new CombatClock(() -> 0L);
    private final NonPlayerCombatRegistry registry = NonPlayerCombatRegistry.forGlobalSpawnSequence(clock);

    private NonPlayerTarget mob(long id, long generation) {
        return new NonPlayerTarget(new UUID(42, id), "qa", generation, TargetKind.MOB);
    }

    private void add(NonPlayerTarget mob) {
        registry.spawn(mob, 100, 80, 0, 0);
    }

    @Test void globalSequenceRetainsNoRetiredKeys() throws ReflectiveOperationException {
        for (int i = 1; i <= 50_000; i++) {
            var t = mob(i, i);
            add(t);
            registry.despawn(t);
        }
        for (var field : NonPlayerCombatRegistry.class.getDeclaredFields()) {
            if (!Map.class.isAssignableFrom(field.getType())) continue;
            field.setAccessible(true);
            assertTrue(((Map<?, ?>) field.get(registry)).isEmpty(), field.getName());
        }
        assertThrows(IllegalArgumentException.class, () -> add(mob(1, 1)));
        assertThrows(IllegalArgumentException.class, () -> add(mob(60_000, 50_000)));
        add(mob(1, 50_001));
    }

    @Test void olderLiveTargetRemainsUsableAfterNewerSpawns() {
        var a = mob(1, 1);
        var b = mob(2, 3);
        add(a);
        add(b);
        assertEquals(5, new MobCombatSink(registry, clock).apply(a, 5, 0, false).hp());
        assertEquals(95, registry.snapshot(a).orElseThrow().hp());
        assertEquals(100, registry.snapshot(b).orElseThrow().hp());
    }

    @Test void retiredHitsAndDespawnCannotReachReplacement() {
        var a = mob(1, 1);
        add(a);
        registry.despawn(a);
        add(mob(2, 2));
        var fresh = mob(1, 3);
        add(fresh);
        assertThrows(IllegalArgumentException.class, () -> add(a));
        registry.casting(a, true);
        registry.despawn(a);
        var sink = new MobCombatSink(registry, clock);
        assertEquals(0, sink.apply(a, 10, 30, true).hp());
        assertFalse(sink.apply(fresh, 0, 0, true).interrupted());
        assertEquals(100, registry.snapshot(fresh).orElseThrow().hp());
        assertEquals(80, registry.snapshot(fresh).orElseThrow().poise());
    }

    @Test void defaultRegistryStillAllowsIndependentCounters() {
        var local = new NonPlayerCombatRegistry(clock);
        var first = mob(1, 7);
        local.spawn(first, 100, 80, 0, 0);
        local.despawn(first);
        local.spawn(mob(2, 0), 100, 80, 0, 0);
        assertThrows(IllegalArgumentException.class, () -> local.spawn(first, 100, 80, 0, 0));
    }

    @Test void noOverflowOrInvalidStatAdvance() {
        var last = mob(1, Long.MAX_VALUE);
        assertThrows(IllegalArgumentException.class, () -> registry.spawn(last, Double.NaN, 80, 0, 0));
        add(mob(2, 0));
        add(last);
        registry.despawn(last);
        assertThrows(IllegalArgumentException.class, () -> add(mob(2, 1)));
        assertThrows(IllegalArgumentException.class, () -> add(last));
    }
}

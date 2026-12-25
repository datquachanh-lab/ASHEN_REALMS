package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.character.SessionRegistry;
import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.resources.*;
import com.ashenrealms.rpg.stats.StatManager;
import org.bukkit.Location;
import org.junit.jupiter.api.Test;
import java.util.*;
import static org.junit.jupiter.api.Assertions.*;

class Wp04PaperAdapterTest {
    @Test void towerWorldSelectionAndCancelledEventsRespectVanillaOwnership() {
        assertTrue(PaperCombat.managedWorld("floor_03_khaz_drumm", List.of()));
        assertTrue(PaperCombat.managedWorld("world_nexus", List.of()));
        assertFalse(PaperCombat.managedWorld("world", List.of()));
        assertTrue(PaperCombat.managedWorld("test_arena", List.of("test_arena")));
        List<String> order = new ArrayList<>();
        Runnable cancel = () -> order.add("cancel");
        Runnable hit = () -> order.add("filter");
        CombatDamageListener.intercept(true, true, cancel, hit);
        CombatDamageListener.intercept(false, false, cancel, hit);
        assertTrue(order.isEmpty());
        CombatDamageListener.intercept(false, true, cancel, hit);
        assertEquals(List.of("cancel", "filter"), order);
    }

    @Test void missingFloorCoordinatesAndMissingWorldBothAllowSanctuaryFallback() {
        var floor = new org.bukkit.configuration.MemoryConfiguration();
        floor.set("world", "floor_04_drakthar");
        floor.set("x", 10); floor.set("y", 80);
        assertNull(PaperCombat.floorSpawn(floor, w -> { throw new AssertionError("incomplete coordinates"); }));
        floor.set("z", Double.NaN);
        assertNull(PaperCombat.floorSpawn(floor, w -> { throw new AssertionError("invalid coordinates"); }));
        floor.set("z", 15);
        assertNull(PaperCombat.floorSpawn(floor, w -> { assertEquals("floor_04_drakthar", w); return null; }));
    }

    @Test void verticalBukkitPitchUsesHorizontalYawForBothInputDirections() {
        var sessions = new SessionRegistry();
        var resources = new ResourceManager(ResourceMaxChangePolicy.CLAMP_CURRENT);
        var life = new CombatLife(sessions, resources, new CombatClock(() -> 0));
        for (float pitch : new float[]{90, -90}) {
            var loc = new Location(null, 0, 0, 0, 135, pitch);
            var key = sessions.beginSession(UUID.randomUUID());
            life.enter(key);
            resources.initializeOrSync(key.uuid(), new StatManager(null,null,null).recalculateUnassigned(key.uuid()));
            assertTrue(life.dodge(key, false, 0));
            var motion = life.motion(key, loc.getYaw(), -0.2, false);
            assertEquals(1.1, Math.hypot(motion.x(), motion.z()), 1e-12);
            assertEquals(-0.2, motion.y());
        }
    }
}

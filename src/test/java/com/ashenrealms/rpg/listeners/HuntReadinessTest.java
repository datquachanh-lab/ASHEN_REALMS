package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.HuntingAtlas;
import com.ashenrealms.rpg.world.valthera.Valthera;
import com.ashenrealms.rpg.world.valthera.Valthera.Point;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;
import java.nio.file.*;
import static org.junit.jupiter.api.Assertions.*;

class HuntReadinessTest {
    private HuntingAtlas.Floor floor;
    private final Point clearing=new Point(35.5,-35.5), center=new Point(20.5,-49.5);
    @BeforeEach void load(@TempDir Path dir)throws Exception {
        var layout=dir.resolve("valthera-layout.yml");
        Files.writeString(layout,"world: floor_01_valthera\nterrain: v4\n");
        floor=Valthera.load(layout).atlas();
    }

    @Test void qa57RoadAndTownAreNotShareZones() {
        for(boolean active:new boolean[]{false,true}) {
            for(var p:new Point[]{new Point(46.13,54.232),new Point(50.847,57.342),
                    new Point(60.7,64.7),new Point(37.5,21.5)})
                assertNull(HuntReadiness.location(floor,p,active));
            assertEquals(floor.zones().getFirst().name(),HuntReadiness.location(floor,center,active));
            assertTrue(HuntReadiness.status(floor,clearing,center,421,1,1,active).startsWith("§a"));
        }
    }

    @Test void sameColumnIncludesElevationAndLevelBoundaries() {
        assertTrue(HuntReadiness.status(floor,center,center,1024,1,6,true).startsWith("§a"));
        assertTrue(HuntReadiness.status(floor,center,center,1024.01,1,6,true).contains("32"));
        assertTrue(HuntReadiness.status(floor,center,center,0,1,7,true).startsWith("§e"));
        assertTrue(HuntReadiness.status(floor,center,center,0,49,50,true).startsWith("§e"));
        assertFalse(HuntReadiness.status(floor,center,center,Double.NaN,1,1,false).startsWith("§a"));
    }

    @Test void closeOutsideBoundaryIsExcludedAndModeDoesNotPromisePayout() {
        var outside=new Point(35.5,-8.5);
        assertTrue(HuntReadiness.status(floor,outside,clearing,729,1,1,false).contains("Chưa cùng bãi"));
        assertTrue(HuntReadiness.notes(true).getFirst().contains("200 tick"));
        assertFalse(HuntReadiness.notes(false).getFirst().contains("200 tick"));
        assertTrue(HuntReadiness.notes(false).getLast().contains("/ashen hunt history"));
    }
}

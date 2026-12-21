package com.ashenrealms.rpg.world;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class TowerReturnTest {
    @Test void reconnectChecksOnlyTheOutboundRouteOfEveryGatedWorld(){
        for(int floor=1;floor<=7;floor++){
            String world=TowerPortal.FLOORS.get(floor-1);
            var route=TowerPortal.entryFor(world);
            assertEquals(TowerPortal.entrance(floor),route.origin);
            assertEquals(floor,route.destinationFloor());
            assertEquals(world,route.destination(new TowerPortal.Arch(TowerPortal.FLOORS.getFirst(),95,66,175)).world());
        }
        assertSame(TowerPortal.Route.ETERNAL,TowerPortal.entryFor(TowerPortal.FINALE));
    }
    @Test void unrelatedWorldsAndHubDoNotRequireProgression(){
        assertNull(TowerPortal.entryFor(null));
        assertNull(TowerPortal.entryFor(TowerPortal.HUB));
        assertNull(TowerPortal.entryFor("floor_01_valthera_old"));
        assertNull(TowerPortal.entryFor("world"));
    }
}

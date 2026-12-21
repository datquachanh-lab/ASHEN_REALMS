package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.valthera.Valthera;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class TowerSanctuaryTest {
    @Test void sevenDistinctLocalArrivalPads() throws Exception{
        var rules=Valthera.load();
        var w=rules.waystone();
        var first=new TowerPortal.Arch(TowerPortal.RETURN.world(),w.x(),w.y(),w.z());
        for(var route:TowerPortal.Route.values()){
            var arrival=route.destination(first);
            var pad=TowerSanctuary.pad(arrival.world(),rules);
            assertEquals(arrival,pad);
            assertTrue(TowerSanctuary.safe(pad.world(),pad.x()+.5,pad.z()+.5,rules,false));
            assertNull(TowerPortal.route(pad.world(),pad.x(),pad.y(),pad.z()));
        }
        assertNull(TowerSanctuary.pad("floor_07_aurelion",rules));
        assertNull(TowerSanctuary.pad("other",rules));
    }
    @Test void resetBufferDoesNotGrantExtraInvulnerability() throws Exception{
        var rules=Valthera.load();
        for(String world:TowerPortal.FLOORS){
            var center=TowerSanctuary.pad(world,rules);
            assertTrue(TowerSanctuary.safe(world,center.x()+120,center.z(),rules,false));
            assertFalse(TowerSanctuary.safe(world,center.x()+120.01,center.z(),rules,false));
            assertTrue(TowerSanctuary.safe(world,center.x()+125,center.z(),rules,true));
            assertFalse(TowerSanctuary.safe(world,center.x()+125.01,center.z(),rules,true));
        }
        assertFalse(TowerSanctuary.safe("unrelated",0,0,rules,false));
        assertFalse(TowerSanctuary.safe(TowerPortal.HUB,Double.NaN,0,rules,false));
    }
}

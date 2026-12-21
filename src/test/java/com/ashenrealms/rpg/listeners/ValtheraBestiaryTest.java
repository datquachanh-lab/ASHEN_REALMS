package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.Valthera;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraBestiaryTest {
    @Test void realStatsAreBoundToCorrectMaps() throws Exception {
        var book=TowerBestiary.load();
        var first=Valthera.load();
        for(var entry:first.registry().entrySet())
            assertEquals(entry.getValue(),book.require("floor_01_valthera",entry.getKey()).mob());
        for(var entry:HuntingAtlas.load().entrySet()){
            var f=entry.getValue();
            String world=TowerPortal.FLOORS.get(entry.getKey()-1);
            for(var other:TowerPortal.FLOORS)
                if(!world.equals(other))assertThrows(IllegalArgumentException.class,()->book.require(other,f.guardian()));
            assertEquals(Valthera.Tier.WORLD_GUARDIAN,book.require(world,f.guardian()).mob().tier());
            f.lairs().keySet().forEach(id->assertEquals(Valthera.Tier.MINI_BOSS,book.require(world,id).mob().tier()));
        }
    }
    @Test void oversizedGuardiansGetFloorSpecificClearance() throws Exception {
        var book=TowerBestiary.load();
        var celestial=book.require("floor_07_aetherion","aetherion_celestial_sentinel");
        assertEquals(28,celestial.clearance().radius());
        assertEquals(26,celestial.clearance().height());
        assertThrows(IllegalArgumentException.class,()->book.require("world_nexus","aetherion_celestial_sentinel"));
    }
}

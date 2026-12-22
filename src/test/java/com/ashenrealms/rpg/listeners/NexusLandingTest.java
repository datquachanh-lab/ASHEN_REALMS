package com.ashenrealms.rpg.listeners;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class NexusLandingTest {
    @Test void singleSnowLayerOnTheSavedPlazaHasNoCollision(){
        assertTrue(NexusLanding.clear(1,true));
        assertTrue(NexusLanding.clear(0,true));
        assertFalse(NexusLanding.clear(2,true));
        assertFalse(NexusLanding.clear(-1,true));
        assertFalse(NexusLanding.clear(1,false));
        assertTrue(NexusLanding.matches("world_nexus",0,142,0,true));
    }
    @Test void returningAndNewPlayersOnTheGoldDisc(){
        for(boolean first:new boolean[]{true,false})
            for(int x=-11;x<=11;x++)for(int z=-11;z<=11;z++)
                assertEquals(x*x+z*z<100,NexusLanding.matches("world_nexus",x,141,z,first));
    }
    @Test void ordinaryLogoutsAndOtherWorldsRemainUntouched(){
        assertTrue(NexusLanding.matches("world_nexus",0,100,0,true));
        assertFalse(NexusLanding.matches("world_nexus",0,100,0,false));
        assertFalse(NexusLanding.matches("world_nexus",0,100,12,false));
        assertFalse(NexusLanding.matches("world_eternal_nexus",0,141,0,true));
        assertFalse(NexusLanding.matches("floor_01_valthera",0,141,0,false));
        assertFalse(NexusLanding.matches("world_nexus",0,142,0,false));
        assertFalse(NexusLanding.matches("world_nexus",0,116,0,false));
    }
}

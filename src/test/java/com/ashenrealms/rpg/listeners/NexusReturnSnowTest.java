package com.ashenrealms.rpg.listeners;

import org.junit.jupiter.api.Test;
import static org.bukkit.Material.*;
import static org.junit.jupiter.api.Assertions.*;
import static com.ashenrealms.rpg.listeners.TrainingGate.clearHomeSnow;

class NexusReturnSnowTest {
    @Test void thinSnowAtSavedReturnPad(){
        assertTrue(clearHomeSnow("world_nexus",0,100,44,GOLD_BLOCK,1));
        for(int layers=2;layers<=8;layers++)
            assertFalse(clearHomeSnow("world_nexus",0,100,44,GOLD_BLOCK,layers));
    }
    @Test void exactReturnMarkerOnly(){
        assertFalse(clearHomeSnow("world_nexus",0,100,44,LODESTONE,1));
        assertFalse(clearHomeSnow("world_eternal_nexus",0,100,44,GOLD_BLOCK,1));
        assertFalse(clearHomeSnow("world_nexus",1,100,44,GOLD_BLOCK,1));
        assertFalse(clearHomeSnow("world_nexus",0,101,44,GOLD_BLOCK,1));
        assertFalse(clearHomeSnow("world_nexus",0,100,43,GOLD_BLOCK,1));
    }
}

package com.ashenrealms.rpg.listeners;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class NexusLandingTest {
    @Test void plazaSpreadsArrivalsWithoutMovingSavedLogouts(){
        assertTrue(NexusLanding.matches("world_nexus",0,100,12,true));
        assertFalse(NexusLanding.matches("world_nexus",0,100,12,false));
        var players=new java.util.ArrayList<org.bukkit.Location>();
        for(int x:new int[]{0,2,-2,4,-4}){
            assertEquals(x,NexusLanding.chooseColumn(players,c->true));
            players.add(new org.bukkit.Location(null,x+.5,100,12.5));
        }
        assertEquals(0,NexusLanding.chooseColumn(players,c->true));
        players.add(players.getFirst());
        assertEquals(2,NexusLanding.chooseColumn(players,c->true));
    }
    @Test void unsafeColumnsAreSkippedAndRoofDoesNotOccupyPlaza(){
        var at=new org.bukkit.Location(null,.5,141,12.5);
        var players=java.util.List.of(at);
        assertEquals(0,NexusLanding.chooseColumn(players,c->true));
        at.setY(100);
        assertEquals(-2,NexusLanding.chooseColumn(players,c->c<=0));
        assertEquals(0,NexusLanding.chooseColumn(players,c->c==0));
    }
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

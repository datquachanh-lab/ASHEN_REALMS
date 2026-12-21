package com.ashenrealms.rpg.listeners;

import java.util.List;
import org.bukkit.Location;
import org.bukkit.util.BoundingBox;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class GuardianOccupancyTest {
    @Test void bystanderAtSearchEdgeAndVerticalLimits(){
        var at=new Location(null,-100.5,76,87.5);
        var bystander=new BoundingBox(-97.75,76,87,-97.15,77.8,88);
        var above=new BoundingBox(-101,79,87,-100,81,88);
        assertFalse(GuardianArena.obstructed(List.of(),at,2.85));
        assertFalse(GuardianArena.obstructed(List.of(above),at,2.85));
        assertTrue(GuardianArena.obstructed(List.of(above,bystander),at,2.85));
        assertTrue(GuardianArena.obstructed(List.of(above),at.clone().add(0,3,0),2.85));
        assertFalse(GuardianArena.obstructed(List.of(bystander),at.clone().add(-1,0,0),2.85));
    }
    @Test void largeGuardianNeverAppearsOverAPlayerAtCenter(){
        var person=new BoundingBox(.2,64,.2,.8,65.8,.8);
        for(int r:new int[]{11,27,28})for(int dx=-8;dx<=8;dx++)for(int dz=-8;dz<=8;dz++)for(int dy=-3;dy<=3;dy++){
            assertTrue(GuardianArena.obstructed(List.of(person),new Location(null,dx+.5,64+dy,dz+.5),r+.85));
        }
    }
    @Test void registeredGroupAtNorthRallyLeavesCenterFree(){
        for(int r:new int[]{7,11,27,28}){
            var nearest=new BoundingBox(.2,64,-r-2.8,.8,65.8,-r-2.2);
            assertFalse(GuardianArena.obstructed(List.of(nearest),new Location(null,.5,64,.5),r+.85));
        }
    }
}

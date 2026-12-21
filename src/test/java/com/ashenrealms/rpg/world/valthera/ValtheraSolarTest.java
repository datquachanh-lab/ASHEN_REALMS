package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.combat.SessionKey;
import java.util.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraSolarTest {
    private final UUID world=UUID.randomUUID();
    private final Life a=new Life(new SessionKey(UUID.randomUUID(),1),1,world);
    private final Life b=new Life(new SessionKey(UUID.randomUUID(),1),1,world);
    @Test void tenUniqueTicksBeforeDetonation() {
        for(int deadline:new int[]{24,56}){
            var seal=new SolarSeal(deadline);
            for(int i=deadline-10;i<deadline-1;i++){
                assertTrue(seal.hold(i,Set.of(a)).isEmpty());
                assertTrue(seal.hold(i,Set.of(a)).isEmpty());
            }
            assertEquals(a,seal.hold(deadline-1,Set.of(a)).orElseThrow());
            assertFalse(seal.explodes(deadline));
            assertTrue(seal.hold(deadline,Set.of(a)).isEmpty());
        }
    }
    @Test void noSharingOrLateDisarm(){
        var seal=new SolarSeal(24);
        for(int i=9;i<15;i++)assertTrue(seal.hold(i,Set.of(a)).isEmpty());
        for(int i=15;i<=24;i++)assertTrue(seal.hold(i,Set.of(b)).isEmpty());
        assertFalse(seal.explodes(23));
        assertTrue(seal.explodes(24));
    }
    @Test void interruptedSamplesAndReconnect(){
        var seal=new SolarSeal(56);
        var rejoin=new Life(new SessionKey(a.id(),2),1,world);
        for(int i=1;i<10;i++)assertTrue(seal.hold(i,Set.of(a)).isEmpty());
        for(int i=10;i<19;i++)assertTrue(seal.hold(i,Set.of(rejoin)).isEmpty());
        assertTrue(seal.hold(19,Set.of()).isEmpty());
        for(int i=20;i<29;i++)assertTrue(seal.hold(i,Set.of(rejoin)).isEmpty());
        for(int i=30;i<39;i++)assertTrue(seal.hold(i,Set.of(rejoin,b)).isEmpty());
        assertEquals(rejoin,seal.hold(39,Set.of(rejoin)).orElseThrow());
        assertFalse(seal.explodes(56));
    }
    @Test void distinctSealAndBlastZones(){
        assertTrue(SolarSeal.inCore(.85,.55,0));
        assertFalse(SolarSeal.inCore(.85,.56,0));
        assertFalse(SolarSeal.inCore(.75,0,.75));
        assertTrue(SolarSeal.inBlast(1.5,3,2));
        assertFalse(SolarSeal.inBlast(1.5,3,2.01));
        assertFalse(SolarSeal.inBlast(1.5,-3.01,2));
    }
    @Test void leapMatchesEclipseWindow(){
        var eclipse=FallenGuardian.profile().moves().stream().filter(m->m.clip().equals(FallenGuardian.ECLIPSE)).findFirst().orElseThrow();
        assertEquals(EclipseLeap.STEPS,eclipse.impact(2)-eclipse.impact(1));
        assertEquals(0,EclipseLeap.height(0));
        assertEquals(1.25,EclipseLeap.height(3));
        assertEquals(0,EclipseLeap.height(6));
        assertThrows(IllegalArgumentException.class,()->EclipseLeap.height(7));
    }
}

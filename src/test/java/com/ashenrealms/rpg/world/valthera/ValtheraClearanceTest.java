package com.ashenrealms.rpg.world.valthera;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraClearanceTest {
    @Test void dimensionsUseArtAndHost() throws Exception {
        var rules=Valthera.load();
        assertEquals(23,rules.registry().size());
        for(var id:rules.registry().keySet()){
            var s=rules.clearance(id);
            assertTrue(s.height()>=2 && s.height()<=6 && s.radius()>=0 && s.radius()<=2,id);
        }
        assertEquals(new Valthera.Clearance(2,6),rules.clearance(GuardianTrial.ID));
        assertEquals(new Valthera.Clearance(2,3),rules.clearance(Warhound.ID));
        assertEquals(new Valthera.Clearance(1,2),rules.clearance(CrowDive.ID));
        assertEquals(new Valthera.Clearance(1,2),rules.clearance("valthera_rusted_rat"));
    }
    @Test void refuseInvalidAndRetainYawClearance(){
        assertEquals(new Valthera.Clearance(1,3),Valthera.Clearance.of(1,1,2.01));
        assertEquals(new Valthera.Clearance(0,2),Valthera.Clearance.of(.6,.8,1.5));
        assertThrows(IllegalArgumentException.class,()->Valthera.Clearance.of(1,1,Double.NaN));
        assertThrows(IllegalArgumentException.class,()->Valthera.Clearance.of(1,0,2));
    }
}

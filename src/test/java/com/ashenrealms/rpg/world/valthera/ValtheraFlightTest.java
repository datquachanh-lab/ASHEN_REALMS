package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import org.bukkit.util.BoundingBox;
import org.bukkit.util.Vector;
import java.util.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraFlightTest {
    final UUID world=UUID.randomUUID();
    final Life a=new Life(new SessionKey(UUID.randomUUID(),2),1,world);
    final Life b=new Life(new SessionKey(UUID.randomUUID(),3),1,world);
    final double clear=Double.POSITIVE_INFINITY;

    private ValtheraFlight fire(boolean pierce) {
        return new ValtheraFlight(new Vector(0,1,0),new Vector(1,0,0),5,2,pierce,Set.of(a,b));
    }
    static BoundingBox box(double x) { return new BoundingBox(x,0,-.3,x+.6,2,.3); }
    @Test void nearestTargetStopsRegularBolt() {
        var bolt=fire(false);
        var hits=bolt.advance(clear,Map.of(a,box(1.4),b,box(.5)));
        assertEquals(1,hits.size());
        assertEquals(b,hits.getFirst().life());
        assertEquals(.5,bolt.start().getX());
        assertTrue(bolt.ended());
    }
    @Test void obstructionBeforeTargetWinsAndSoDoesATie() {
        for (double wall:List.of(0.,.2,1.5)) {
            var bolt=fire(true);
            assertTrue(bolt.advance(wall,Map.of(a,box(1.5))).isEmpty());
            assertTrue(bolt.ended());
        }
    }
    @Test void newLifeCannotInheritHit() {
        var bolt=fire(false);
        var next=new Life(a.session(),a.generation()+1,world);
        assertTrue(bolt.advance(clear,Map.of(next,box(.8))).isEmpty());
        assertFalse(bolt.ended());
    }
    @Test void movingTargetEscapes() {
        var bolt=fire(false);
        assertTrue(bolt.advance(clear,Map.of(a,box(3))).isEmpty());
        assertTrue(bolt.advance(clear,Map.of(a,box(3).shift(0,0,1))).isEmpty());
        assertTrue(bolt.advance(clear,Map.of(a,box(3))).isEmpty());
        assertEquals(5,bolt.start().getX());
        assertTrue(bolt.ended());
    }
    @Test void piercingDoesNotRepeatOrExceedRange() {
        var bolt=fire(true);
        assertEquals(a,bolt.advance(clear,Map.of(a,box(1.8))).getFirst().life());
        assertEquals(b,bolt.advance(clear,Map.of(a,box(1.8),b,box(3.5))).getFirst().life());
        assertTrue(bolt.advance(clear,Map.of(a,box(4.8))).isEmpty());
        assertTrue(bolt.ended());
        assertTrue(fire(false).advance(clear,Map.of(a,box(2.1))).isEmpty());
    }
}

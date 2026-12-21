package com.ashenrealms.rpg.world.valthera;

import java.util.*;
import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;
import static com.ashenrealms.rpg.world.valthera.Valthera.*;
import com.ashenrealms.rpg.world.valthera.ValtheraLairs.Viewer;

class ValtheraPresenceTest {
    static Valthera rules;
    @BeforeAll static void load() throws Exception {rules=Valthera.load();}
    private final ValtheraPresence clock=new ValtheraPresence();
    private final Point mob=new Point(-50,175);
    private final List<Viewer> near=List.of(new Viewer(new Point(-94,175),66,true));
    @Test void cityAndPursuitBuffer(){
        assertTrue(rules.inCity(new Point(-25,175)));
        assertFalse(rules.inCity(new Point(-25.01,175)));
        assertTrue(rules.resetAggro(new Point(-30,175)));
        assertFalse(rules.resetAggro(new Point(-30.01,175)));
        assertEquals(Hunt.OUTSIDE,rules.hunt(new Point(-30,175)));
        assertEquals(Hunt.GRAVEYARD,rules.hunt(new Point(-30.01,175)));
        assertFalse(rules.inCity(rules.arenaCenter()));
        assertTrue(rules.inArena(rules.arenaCenter()));
    }
    @Test void firstAbsentSampleStartsFullTimeout(){
        assertEquals(1800,rules.idleTicks());
        assertFalse(clock.expired(100,rules,mob,near));
        for(int i=200;i<2000;i+=100)assertFalse(clock.expired(i,rules,mob,List.of()));
        assertFalse(clock.expired(1999,rules,mob,List.of()));
        assertTrue(clock.expired(2000,rules,mob,List.of()));
    }
    @Test void returnAtBoundaryCancelsRetirement(){
        assertFalse(clock.expired(0,rules,mob,List.of()));
        assertFalse(clock.expired(1800,rules,mob,near));
        assertFalse(clock.expired(1900,rules,mob,List.of()));
        assertFalse(clock.expired(3699,rules,mob,List.of()));
        assertTrue(clock.expired(3700,rules,mob,List.of()));
    }
    @Test void spectatorAndDistantVisitorDoNotRetainAcrossTickWrap(){
        var observers=List.of(new Viewer(mob,66,false),new Viewer(new Point(-94.01,175),66,true));
        int start=Integer.MAX_VALUE-100;
        assertFalse(clock.expired(start,rules,mob,observers));
        assertFalse(clock.expired(start+1799,rules,mob,observers));
        assertTrue(clock.expired(start+1800,rules,mob,observers));
    }
}

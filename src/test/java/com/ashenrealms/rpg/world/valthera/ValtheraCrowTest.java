package com.ashenrealms.rpg.world.valthera;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraCrowTest {
    @Test void hoverAndContactCurve(){
        assertEquals(0,CrowDive.rise(0,6));
        for(int i=1;i<=6;i++)assertTrue(CrowDive.rise(i,6)>=CrowDive.rise(i-1,6));
        for(int i=4;i<=6;i++)assertEquals(2.2,CrowDive.rise(i,6));
        assertEquals(CrowDive.HEIGHT,CrowDive.height(0));
        for(int i=1;i<=5;i++)assertTrue(CrowDive.height(i/5.)<CrowDive.height((i-1)/5.));
        assertEquals(.12,CrowDive.height(1));
        assertThrows(IllegalArgumentException.class,()->CrowDive.height(Double.NaN));
        assertThrows(IllegalArgumentException.class,()->CrowDive.height(1.0001));
        assertThrows(IllegalArgumentException.class,()->CrowDive.rise(1,2));
    }
    @Test void diveKeepsDamageAndDodgeWindow() throws Exception {
        var rules=Valthera.load();
        var profile=rules.behaviour(CrowDive.ID);
        var m=new ValtheraBehaviour.Brain(profile).begin(0,5.5,false);
        assertEquals("skill_1",m.clip());
        assertEquals(6,m.windup());
        assertEquals(5,m.active());
        assertEquals(8,m.recovery());
        assertEquals(120,m.cooldown());
        assertEquals(20.25,m.damage()*rules.registry().get(CrowDive.ID).damage(),1e-8);
        assertEquals("Bleed (2.5s)",m.status());
        assertTrue(m.area().covers(5.5,.7,0));
        assertFalse(m.area().covers(5.51,0,0));
        assertFalse(m.area().covers(3,.71,0));
    }
    @Test void staggerKeepsCooldownAndPeck() throws Exception {
        var brain=new ValtheraBehaviour.Brain(Valthera.load().behaviour(CrowDive.ID));
        assertNotNull(brain.begin(100,4,false));
        brain.interrupt();
        assertEquals(-1,brain.advance(106));
        assertNull(brain.begin(110,1,false));
        assertEquals("attack",brain.begin(119,2,false).clip());
        brain.interrupt();
        assertNull(brain.begin(219,5,false));
        assertEquals("skill_1",brain.begin(220,5,false).clip());
    }
}

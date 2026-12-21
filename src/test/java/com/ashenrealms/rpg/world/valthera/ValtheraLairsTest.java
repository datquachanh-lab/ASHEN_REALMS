package com.ashenrealms.rpg.world.valthera;

import org.junit.jupiter.api.Test;
import java.util.*;
import static org.junit.jupiter.api.Assertions.*;
import com.ashenrealms.rpg.world.valthera.Valthera.*;
import com.ashenrealms.rpg.world.valthera.ValtheraLairs.Viewer;

class ValtheraLairsTest {
    final Valthera rules;
    ValtheraLairsTest() throws Exception {rules=Valthera.load();}
    @Test void lockedSpeciesAndSeparateZones(){
        var seen=new HashSet<Integer>();
        var expected=Map.of(Warbear.ID,new Point(-279.5,-319.5),Executioner.ID,new Point(340.5,-279.5),
                Warhound.ID,new Point(-339.5,260.5),Colossus.ID,new Point(260.5,320.5));
        for(var l:rules.lairs()){
            assertEquals(expected.get(l.mob()),l.center());
            assertEquals(Tier.MINI_BOSS,rules.registry().get(l.mob()).tier());
            int zone=rules.sector(l.center());
            assertTrue(zone<0 && seen.add(zone));
            assertEquals(zone,rules.sector(new Point(l.center().x()+50,l.center().z())));
            assertNotEquals(zone,rules.sector(new Point(l.center().x()+50.01,l.center().z())));
        }
        assertEquals(4,seen.size());
    }
    @Test void nearestObserverAndDistanceBoundaries(){
        for(var lair:rules.lairs()){
            var site=lair.center();
            int y=lair.y();
            for(double dx:new double[]{17.99,18,44,44.01}){
                var eye=new Viewer(new Point(site.x()+dx,site.z()),y,true);
                assertEquals(dx>=18 && dx<=44,ValtheraLairs.admits(rules,site,y,List.of(eye)));
                assertFalse(ValtheraLairs.admits(rules,site,y,List.of(eye,new Viewer(site,y,false))));
                assertFalse(ValtheraLairs.admits(rules,site,y,List.of(new Viewer(eye.point(),y,false))));
                assertFalse(ValtheraLairs.admits(rules,site,y,List.of(new Viewer(eye.point(),y-13,true))));
            }
        }
    }
    @Test void worldTicksIncludingRollbackAndUnavailable(){
        long ticks=rules.miniCooldownTicks();
        assertEquals(12000,ticks);
        assertFalse(ValtheraLairs.elapsed(10,9,ticks));
        assertFalse(ValtheraLairs.elapsed(-1,Long.MAX_VALUE,ticks));
        assertFalse(ValtheraLairs.elapsed(10,12009,ticks));
        assertTrue(ValtheraLairs.elapsed(10,12010,ticks));
        assertFalse(ValtheraLairs.elapsed(Long.MAX_VALUE-1,Long.MAX_VALUE,ticks));
    }
    @Test void sharedCapacityAndNoReroll(){
        assertTrue(rules.hasCapacity(5,119));
        assertFalse(rules.hasCapacity(6,119));
        assertFalse(rules.hasCapacity(1,120));
        assertFalse(rules.hasCapacity(4,3));
        var p=rules.lairs().getFirst().center();
        var near=new Point(p.x()+20,p.z());
        var lock=new SpawnSite(near,p,0,0,599);
        var rng=new Random(1){@Override public int nextInt(int n){return n-1;}};
        assertTrue(rules.spawn(lock,rng).isEmpty());
        assertTrue(rules.spawn(new SpawnSite(near,p,0,0,600),rng).isEmpty());
    }
}

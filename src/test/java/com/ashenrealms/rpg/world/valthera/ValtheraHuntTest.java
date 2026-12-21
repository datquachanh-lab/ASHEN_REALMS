package com.ashenrealms.rpg.world.valthera;

import java.util.*;
import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;
import static com.ashenrealms.rpg.world.valthera.Valthera.*;

class ValtheraHuntTest {
    static Valthera rules;
    @BeforeAll static void load() throws Exception { rules=Valthera.load(); }
    final Random rng=new Random(19);
    @Test void boundariesAndProtectedSites(){
        assertEquals(Hunt.COAST,rules.hunt(new Point(-10,10)));
        assertEquals(Hunt.GRAVEYARD,rules.hunt(new Point(-100,60)));
        for(int z:new int[]{-345,-685})assertEquals(Hunt.HIGHLANDS,rules.hunt(new Point(95,z)));
        for(var p:List.of(new Point(95,-344),new Point(95,-686),new Point(95,735),
                new Point(95,175),new Point(0,175),new Point(480,480),new Point(-241,0)))
            assertEquals(Hunt.OUTSIDE,rules.hunt(p));
    }
    @Test void inactiveAreaAndBoundaryLeak(){
        var inside=new Point(-100,50);
        var outside=new Point(-250,20);
        for(var site:List.of(new SpawnSite(inside,new Point(-100,70),0,0,600),
                new SpawnSite(outside,new Point(-230,20),0,0,600),
                new SpawnSite(outside,new Point(-270,20),0,0,600)))
            for(int n=0;n<200;n++)assertTrue(rules.spawn(site,rng).isEmpty());
        assertTrue(rules.anchors(List.of(outside),rng).isEmpty());
        assertTrue(rules.anchors(List.of(),rng).isEmpty());
    }
    @Test void occupancyIsSharedAndResetsOnDeparture(){
        var a=new Point(-5,10);
        var b=new Point(-80,10);
        var c=new Point(-200,10);
        var party=new ArrayList<>(Collections.nCopies(100,a));
        party.add(b);
        party.add(c);
        assertEquals(2,rules.anchors(party,rng).size());
        assertEquals(1,rules.anchors(List.of(a,new Point(1,10)),rng).size());
        assertTrue(rules.anchors(List.of(),rng).isEmpty());
        assertEquals(List.of(b),rules.anchors(List.of(b),rng));
    }
    @Test void highlandsLevelAndRoster(){
        var ground=new Point(95,-445);
        var site=new SpawnSite(new Point(95,-465),ground,0,0,600);
        var ids=new HashSet<String>();
        for(int i=0;i<10000;i++){
            var mob=rules.spawn(site,rng).orElse(null);
            if(mob==null)continue;
            assertTrue(mob.tier()==Tier.ELITE || mob.tier()==Tier.NORMAL);
            int level=rules.levelAt(mob,ground,rng);
            assertTrue(level>=Math.max(mob.minLevel(),5) && level<=mob.maxLevel());
            ids.add(mob.id());
        }
        assertEquals(5,ids.size());
    }
}

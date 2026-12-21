package com.ashenrealms.rpg.world.valthera;

import java.util.*;
import com.ashenrealms.rpg.world.HuntingAtlas;
import static com.ashenrealms.rpg.world.HuntingAtlas.Area.*;
import static com.ashenrealms.rpg.world.HuntingAtlas.Kind.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraAtlasTest {
    @Test void allAreasHavePrivateSpecies() throws Exception {
        var all=new HashSet<String>();
        var worlds=HuntingAtlas.load();
        var prefixes=List.of("valthera","sylvaris","khazdrumm","drakgor","noctharis","draconis","aetherion");
        for(int i=1;i<=7;i++){
            var floor=worlds.get(i);
            var local=new HashSet<String>();
            for(var area:HuntingAtlas.Area.values())for(var kind:HuntingAtlas.Kind.values()){
                int expected=switch(area){
                    case EAST,WEST -> kind==NORMAL?6:0;
                    case NORTH -> kind==ELITE?6:kind==MINI_BOSS?4:0;
                    case OUTSIDE -> 0;
                };
                var pool=floor.sourcePool(area,kind);
                assertEquals(expected,pool.size());
                for(var id:pool)assertTrue(local.add(id));
            }
            assertEquals(floor.lairs().keySet(),Set.copyOf(floor.sourcePool(NORTH,MINI_BOSS)));
            assertTrue(local.add(floor.guardian()));
            assertEquals(23,local.size());
            var actual=new HashSet<String>();
            assertEquals(6,floor.zones().size());
            for(var zone:floor.zones()){
                assertEquals(4,zone.normal().size());
                var rng=new Random(9);
                int elites=0;
                for(int n=0;n<10000;n++){
                    String pick=zone.roll(rng);
                    assertTrue(zone.normal().contains(pick)||zone.elite().equals(pick));
                    if(zone.elite().equals(pick))elites++;
                    actual.add(pick);
                }
                assertTrue(Math.abs(elites-zone.elitePct()*100)<100);
            }
            assertEquals(18,actual.size());
            for(var t:floor.territories()){
                assertTrue(actual.add(t.mob()));
                assertNull(floor.zone(t.center().x()+t.radius(),t.center().z()));
                assertEquals(t,floor.territory(t.center().x(),t.center().z()));
            }
            actual.add(floor.guardian());
            assertEquals(local,actual);
            for(var id:local){
                assertTrue(id.startsWith(prefixes.get(i-1)+"_"),id);
                assertTrue(all.add(id));
            }
        }
        assertEquals(161,all.size());
    }
    @Test void cityArenaAndSectorEdges() throws Exception {
        var worlds=HuntingAtlas.load();
        for(int i=2;i<=7;i++){
            var f=worlds.get(i);
            assertEquals(OUTSIDE,f.area(0,0));
            assertEquals(OUTSIDE,f.area(139,0));
            assertEquals(EAST,f.area(140,0));
            assertEquals(WEST,f.area(-540,0));
            assertEquals(NORTH,f.area(0,-520));
            assertEquals(OUTSIDE,f.area(0,-861));
            assertEquals(OUTSIDE,f.area(0,850));
            assertEquals(OUTSIDE,f.area(Double.NaN,0));
        }
    }
}

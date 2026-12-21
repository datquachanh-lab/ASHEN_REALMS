package com.ashenrealms.rpg.world.valthera;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.valthera.EternalCouncil.*;
import org.junit.jupiter.api.Test;
import java.util.*;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraCouncilTest{
    @Test void sixFactionsFourEndings(){
        var assigned=EnumSet.noneOf(Ending.class);
        var names=new HashSet<String>();
        for(var f:Faction.values()){
            int x=-15+f.ordinal()*6;
            assertEquals(f,Altar.at(TowerPortal.HUB,x,100,-24).faction());
            assertNull(Altar.at(TowerPortal.FINALE,x,100,-24));
            assigned.add(f.aligned);
            assertTrue(names.add(f.title));
        }
        assertEquals(6,names.size());
        assertEquals(EnumSet.allOf(Ending.class),assigned);
        for(var e:Ending.values()){
            int x=-9+e.ordinal()*6;
            assertEquals(e,Altar.at(TowerPortal.FINALE,x,100,-12).choice());
            assertNull(Altar.at(TowerPortal.HUB,x,100,-12));
            assertNull(Altar.at(TowerPortal.FINALE,x,101,-12));
            for(String w:TowerPortal.FLOORS)assertNull(Altar.at(w,x,100,-12));
        }
    }
    @Test void noWinnerBeforeQuorumOrDuringTie(){
        var tally=new EnumMap<Ending,Integer>(Ending.class);
        for(var e:Ending.values())tally.put(e,2);
        assertNull(EternalCouncil.winner(tally,8));
        for(var e:Ending.values()){
            tally.put(e,3);
            assertNull(EternalCouncil.winner(tally,10));
            assertEquals(e,EternalCouncil.winner(tally,8));
            tally.put(e,2);
        }
        assertThrows(IllegalArgumentException.class,()->new Cycle("../test",1));
        assertThrows(IllegalArgumentException.class,()->new Cycle("test",0));
        assertThrows(IllegalArgumentException.class,()->new Altar(null,null));
    }
}

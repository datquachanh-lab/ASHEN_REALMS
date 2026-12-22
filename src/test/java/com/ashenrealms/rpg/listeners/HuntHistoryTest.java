package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.valthera.ValtheraLoot.HuntEntry;
import java.util.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class HuntHistoryTest {
    @Test void labelsHaveMatchingEncounterAndNoPartyLoot(){
        var id=UUID.randomUUID();
        var own=HuntHistory.lines(List.of(new HuntEntry(id,"valthera_ashen_wolf",1,false,13,11,Map.of("stone_t1",1))));
        var mate=HuntHistory.lines(List.of(new HuntEntry(id,"valthera_ashen_wolf",1,true,12,0,Map.of())));
        for(var lines:List.of(own,mate))assertTrue(lines.get(1).contains(id.toString().substring(0,8)));
        assertTrue(own.get(1).contains("+11 vàng"));
        assertTrue(own.get(2).contains("stone_t1 ×1"));
        assertTrue(mate.get(1).contains("+12 XP"));
        assertFalse(mate.get(1).contains("vàng"));
        assertEquals(2,mate.size());
    }
    @Test void rejectsUntrustedChatAndWrongShare(){
        var id=UUID.randomUUID();
        assertThrows(IllegalArgumentException.class,()->HuntHistory.lines(List.of(new HuntEntry(id,"wolf",1,true,5,1,Map.of()))));
        assertThrows(IllegalArgumentException.class,()->HuntHistory.lines(List.of(new HuntEntry(id,"wolf\n§a",1,false,5,1,Map.of()))));
    }
}

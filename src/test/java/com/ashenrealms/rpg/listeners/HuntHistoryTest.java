package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.valthera.ValtheraLoot.HuntWallet;
import com.ashenrealms.rpg.world.valthera.ValtheraLoot.HuntEntry;
import java.util.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class HuntHistoryTest {
    @Test void emptyWalletAndUntrustedKeysStayOutOfChat(){
        var lines=HuntHistory.wallet(new HuntWallet(1,12,150,Map.of("stone_t3",0L,"mat_floor_14\n§a",1L,"guild/x/stone_t3",5L)));
        assertTrue(lines.getFirst().contains("12 XP"));
        assertTrue(lines.getFirst().contains("150 vàng"));
        assertTrue(lines.get(1).contains("Chưa có"));
        assertFalse(lines.toString().contains("stone_t3"));
        assertThrows(IllegalArgumentException.class,()->new HuntWallet(1,12,0,Map.of("stone_t3",-2L)));
    }
    @Test void fullWalletFitsNineChatLines(){
        var items=new TreeMap<String,Long>();
        for(int n=1;n<=14;n++)items.put("mat_floor_"+(n<10?"0":"")+n,(long)n);
        for(int n=1;n<=7;n++)items.put("stone_t"+n,(long)n);
        var lines=HuntHistory.wallet(new HuntWallet(2,0,0,items));
        assertEquals(9,lines.size());
        assertTrue(lines.get(1).contains("mat_floor_01 §f×1"));
        assertTrue(lines.get(7).endsWith("stone_t7 §f×7"));
    }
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
        assertThrows(IllegalArgumentException.class,()->HuntHistory.lines(List.of(new HuntEntry(id,"wolf",1,true,5,1,Map.of("mat_floor_01",1)))));
        assertThrows(IllegalArgumentException.class,()->HuntHistory.lines(List.of(new HuntEntry(id,"wolf\n§a",1,false,5,1,Map.of()))));
    }
}

package com.ashenrealms.rpg.listeners;
import com.ashenrealms.rpg.world.valthera.ValtheraLoot;
import org.junit.jupiter.api.Test;
import java.util.*;
import static org.junit.jupiter.api.Assertions.*;

class GuardianNoticeTest {
    @org.junit.jupiter.api.Test void repeatVictoryIsLabelledAsHistoryWithEncounterNotTransactionId(){
        UUID host=UUID.randomUUID(),tx=UUID.randomUUID();
        var result=new ValtheraLoot.Result(tx,false,Map.of("stone_t6",2),36,27);
        var lines=GuardianArena.historyLines(new ValtheraLoot.GuardianReceipt(7,host,result),null);
        assertTrue(lines.getFirst().contains("Tầng 7 · Đã ghi nhận"));
        assertFalse(lines.getFirst().contains("lần thắng đầu"));
        assertEquals("§estone_t6 ×2",lines.get(1));
        assertTrue(lines.getLast().endsWith(host.toString()));
        assertFalse(lines.toString().contains(tx.toString()));
    }
    @Test void historyCannotLookLikeANewGrant(){
        var id=UUID.randomUUID();
        var fresh=GuardianArena.receiptLines(new ValtheraLoot.Result(id,true,Map.of("stone_t1",8,"mat_floor_02",5),0,55),null);
        assertTrue(fresh.getFirst().contains("Đã nhận"));
        assertTrue(fresh.getFirst().contains("0 XP"));
        assertTrue(fresh.getFirst().contains("55 vàng"));
        assertEquals("§emat_floor_02 ×5 §7· §estone_t1 ×8",fresh.getLast());
        var history=GuardianArena.receiptLines(new ValtheraLoot.Result(id,false,Map.of(),0,0),null);
        assertEquals(1,history.size());
        assertTrue(history.getFirst().contains("lần thắng đầu"));
        assertFalse(history.getFirst().contains("Đã nhận"));
    }
}

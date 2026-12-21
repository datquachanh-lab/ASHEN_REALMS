package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.valthera.ValtheraJournal.Visit;
import java.util.Map;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraDialogueTest {
    private final com.ashenrealms.rpg.world.valthera.Valthera rules;
    ValtheraDialogueTest() throws Exception {rules=com.ashenrealms.rpg.world.valthera.Valthera.load();}
    private String guide(int done, Map<String,Integer> kills) {
        return ValtheraGivers.guide(rules,new Visit(done,null,kills,0,0,5,8,false));
    }

    @Test void directsPlayerBackToAldricWithActualProgress() {
        String line=guide(1,Map.of("meadow",6));
        assertTrue(line.contains("6/8"));
        assertTrue(line.contains("X -10, Z 10"));
        assertTrue(line.contains("78, 66, 172"));
        assertTrue(line.contains("4 mảnh sắt và 2 lõi đá"));
    }

    @Test void onlyDirectsToHuntWhileStillNeeded() {
        String open=guide(3,Map.of("elite",2));
        assertTrue(open.contains("2/2"));
        assertTrue(open.contains("340, 70, 260"));
        assertTrue(open.contains("18–44"));
        String ready=guide(3,Map.of("elite",2,"mini",1));
        assertFalse(ready.contains("Chiến khuyển"));
        assertTrue(ready.contains("95, 66, 220"));
    }
}

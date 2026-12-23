package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.valthera.FactionReputation.*;
import com.ashenrealms.rpg.world.valthera.EternalCouncil.Faction;
import java.time.LocalDate;
import java.util.Set;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class ReputationGuideTest {
    private String show(Faction faction, int hunts, boolean donated, Set<Integer> floors){
        int total=(hunts==5?10:0)+(donated?5:0)+25*floors.size();
        var row=new Standing(faction,total,hunts,floors.size(),donated,false,null);
        return String.join("\n",ReputationGuide.lines(new Progress(LocalDate.of(2026,12,23),row,floors)));
    }
    @Test void noFactionOnlyOffersDirections(){
        String lines=show(null,0,false,Set.of());
        assertTrue(lines.contains("cấp 20") && lines.contains("Z −24"));
        assertFalse(lines.contains("Hiến"));
    }
    @Test void everyFactionSeesOnlyOutstandingFloors(){
        for(var faction:Faction.values()){
            String lines=show(faction,3,false,Set.of(7,2,4));
            assertTrue(lines.contains(faction.title) && lines.contains("75 danh vọng"));
            assertTrue(lines.contains("3/5") && lines.contains("23/12/2026"));
            assertTrue(lines.contains("tầng 1, 3, 5, 6 · +25"));
            assertTrue(lines.contains("Z −32"));
        }
    }
    @Test void completedDayDoesNotPromptSecondDonation(){
        String lines=show(Faction.DRAGON_THRONE,5,true,Set.of(1,2,3,4,5,6,7));
        assertTrue(lines.contains("190 danh vọng") && lines.contains("Đã hiến") && lines.contains("Đã săn đủ"));
        assertFalse(lines.contains("Chưa nhận") || lines.contains("Z −32"));
    }
}

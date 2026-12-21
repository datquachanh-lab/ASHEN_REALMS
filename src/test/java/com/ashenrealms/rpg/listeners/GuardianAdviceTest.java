package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.valthera.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class GuardianAdviceTest {
    @Test void eachFloorUsesTheQuestGiverForTheRequestedStep()throws Exception{
        var rules=Valthera.load();
        var grove=new Sylvaris();
        for(int floor=1;floor<=7;floor++){
            UpperHunts region=switch(floor){
                case 1->null;
                case 2->grove;
                case 3->new Khazrund(grove.book());
                default->new Frontier(grove.book(),floor);
            };
            var quests=region==null?rules.quests():region.quests();
            for(int step:new int[]{4,5}){
                var npc=GuardianArena.giver(rules,region,step);
                assertEquals(quests.giver(step),npc.id());
                assertFalse(npc.name().isBlank());
            }
        }
    }
}

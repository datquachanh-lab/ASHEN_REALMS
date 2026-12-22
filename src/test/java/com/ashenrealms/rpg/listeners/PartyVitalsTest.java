package com.ashenrealms.rpg.listeners;

import java.util.List;
import org.junit.jupiter.api.Test;
import static com.ashenrealms.rpg.listeners.PaperParty.*;
import static org.junit.jupiter.api.Assertions.*;

class PartyVitalsTest {
    @Test void twoNamesThatPreviouslyBothReadScale0(){
        assertEquals("§6✦ §aScale04A 100%  §cScale04B 29%",
                healthTitle(List.of(new Vital("Scale04A",100),new Vital("Scale04B",29))));
    }
    @Test void singleVisibleMemberHasRoomForWholeMinecraftName(){
        assertEquals("§6✦ §e1234567890abcdef 30%",healthTitle(List.of(new Vital("1234567890abcdef",30))));
    }
    @Test void collisionOnlyNumbersTheAffectedLabelsInVisibleOrder(){
        var title=healthTitle(List.of(new Vital("AshKnight01",59),new Vital("AshHunter01",60),
                new Vital("AshWizard02",0),new Vital("Bao",99)));
        assertEquals("§6✦ §eAsh…#1 59%  §aAsh…#2 60%  §cAsh…02 0%  §aBao 99%",title);
    }
}

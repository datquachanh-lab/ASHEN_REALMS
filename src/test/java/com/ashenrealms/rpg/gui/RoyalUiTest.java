package com.ashenrealms.rpg.gui;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class RoyalUiTest {
    @Test void overlayTilesReturnToTheirColumnWithoutCumulativeDrift() {
        for(int page=0;page<6;page++) {
            String s=((net.kyori.adventure.text.TextComponent)RoyalUi.page(page)).content();
            assertEquals(page<3?16:24,s.length());
            int x=32;
            for(int i=0;i<s.length();i+=2) {
                x+=s.charAt(i)-0xe100;
                assertEquals((i/2)%4*56,x);
                assertEquals(0xe300+12*page+i/2,s.charAt(i+1));
                x+=57;
            }
        }
    }
    @Test void identitiesRetainTheirV5PortraitOrder() {
        assertEquals("HUMAN HIGH_ELF DWARF DRAKARI BEASTFOLK UMBRAKIN SERAPHIM",
            String.join(" ",java.util.Arrays.stream(com.ashenrealms.rpg.race.Race.values()).map(Enum::name).toList()));
    }
}

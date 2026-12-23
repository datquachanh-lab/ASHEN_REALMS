package com.ashenrealms.rpg.gui;

import java.util.HashSet;
import net.kyori.adventure.text.TextComponent;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class HuntPanelTest {
    @Test void distinctPages(){
        var codes=new HashSet<Integer>();
        for(int f=1;f<=7;f++){
            String page=((TextComponent)RoyalUi.hunt(f)).content();
            assertEquals(24,page.length());
            for(int i=0;i<12;i++){
                int code=page.charAt(2*i+1);
                assertEquals(0xee00+12*(f-1)+i,code);
                assertTrue(codes.add(code));
            }
        }
        assertThrows(IllegalArgumentException.class,()->RoyalUi.hunt(0));
        assertThrows(IllegalArgumentException.class,()->RoyalUi.hunt(8));
        assertTrue(RoyalUi.supportsSteps(RoyalUi.HUNT_SHA1));
        assertTrue(RoyalUi.supportsSteps(RoyalUi.ATLAS_SHA1));
    }
    @Test void shortcutsAreConfinedToTheirDrawnSlots(){
        for(int i=-1;i<=90;i++){
            var expected=switch(i){
                case 45,46 -> HuntPanel.PARTY;
                case 47,48 -> HuntPanel.WALLET;
                case 50,51 -> HuntPanel.HISTORY;
                case 52,53 -> HuntPanel.MAP;
                default -> null;
            };
            assertSame(expected,HuntPanel.at(i,true));
            assertSame(i%2==0?expected:null,HuntPanel.at(i,false));
        }
    }
}

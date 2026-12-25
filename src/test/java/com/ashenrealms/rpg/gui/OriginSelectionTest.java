package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.race.Race;
import java.util.List;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class OriginSelectionTest {
    private static final List<Race> ORDER=List.of(Race.HUMAN,Race.HIGH_ELF,Race.DWARF,
            Race.BEASTFOLK,Race.UMBRAKIN,Race.DRAKARI,Race.SERAPHIM);
    @Test void everyCellUsesItsOwnFloor(){
        String packed="1122.3344"+"1122.3344"+".5566677."+".5566677."+"........."+".........";
        String vanilla="........."+".1.2.3.4."+"........."+"..5.6.7.."+"........."+".........";
        for(boolean styled:List.of(true,false)){
            var layout=styled?packed:vanilla;
            for(int i=-1;i<=90;i++){
                var card=RaceSelectionGui.card(i,styled);
                if(i<0 || i>=54 || layout.charAt(i)=='.')assertTrue(card.isEmpty(),"slot "+i);
                else{
                    var race=card.orElseThrow();
                    int floor=layout.charAt(i)-'0';
                    assertEquals(ORDER.get(floor-1),race);
                    assertEquals(floor,race.getHomeFloor());
                }
            }
        }
    }
    @Test void previewBoundToHolderAndPdc(){
        for(boolean styled:List.of(true,false)){
            var preview=new RaceSelectionGui.Preview();
            assertFalse(preview.confirms(49,Race.HUMAN));
            assertFalse(preview.confirms(49,null));
            assertFalse(preview.choose(10,styled,Race.DRAKARI));
            assertTrue(preview.choose(10,styled,Race.HUMAN));
            assertFalse(preview.confirms(10,Race.HUMAN));
            assertFalse(preview.choose(49,styled,Race.HUMAN));
            assertTrue(preview.choose(31,styled,Race.DRAKARI));
            assertFalse(preview.confirms(49,Race.HUMAN));
            assertTrue(preview.confirms(49,Race.DRAKARI));
            assertFalse(new RaceSelectionGui.Preview().confirms(49,Race.DRAKARI));
        }
    }
    @Test void glyphsAndTitleOffset(){
        String t=((net.kyori.adventure.text.TextComponent)RoyalUi.origins()).content();
        assertEquals(48,t.length());
        for(int i=0,cursor=32;i<24;i++){
            cursor+=t.charAt(2*i)-0xe100;
            assertEquals(i%4*56,cursor);
            assertEquals(i<12?0xed00+i:0xeb10+i-12,(int)t.charAt(2*i+1));
            cursor+=57;
        }
    }
}

package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.character.CharacterGender;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class OriginStepsTest {
    @Test void cardsMatchBothLayouts(){
        for(int i=0;i<54;i++){
            int g=i<36?".111.222.".charAt(i%9):'.';
            assertEquals(g=='1'?CharacterGender.MALE:g=='2'?CharacterGender.FEMALE:null,OriginSteps.gender(i,true));
            assertEquals(i==11?CharacterGender.MALE:i==15?CharacterGender.FEMALE:null,OriginSteps.gender(i,false));
            int c=i<36?"1122.3344".charAt(i%9):'.';
            var order=new PlayerClass[]{PlayerClass.VANGUARD,PlayerClass.ARCANIST,PlayerClass.RANGER,PlayerClass.WARDEN};
            assertEquals(c=='.'?null:order[c-'1'],OriginSteps.role(i,true));
            assertEquals(i>=10 && i<=16 && i%2==0?order[(i-10)/2]:null,OriginSteps.role(i,false));
        }
    }
    @Test void previewBelongsToOneView(){
        var a=new OriginSteps.Choice();
        assertFalse(a.confirms(49,null));
        assertFalse(a.select("MALE","FEMALE"));
        assertTrue(a.select("MALE","MALE"));
        assertFalse(a.confirms(11,"MALE"));
        assertTrue(a.select("FEMALE","FEMALE"));
        assertFalse(a.confirms(49,"MALE"));
        assertTrue(a.confirms(49,"FEMALE"));
        assertFalse(new OriginSteps.Choice().confirms(49,"FEMALE"));
    }
    @Test void eachPageUsesItsOwnTwelveTiles(){
        for(int p=0;p<8;p++){
            var s=net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer.plainText().serialize(RoyalUi.step(p));
            for(int i=0;i<96;i++)assertEquals(i/12==p,s.indexOf(0xed10+i)>=0);
        }
    }
}

package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.character.CharacterGender;
import com.ashenrealms.rpg.character.IdentitySnapshot;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.world.TowerPortal;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.TextComponent;
import net.kyori.adventure.text.event.ClickEvent;
import org.junit.jupiter.api.Test;
import java.util.*;
import java.util.stream.Stream;
import static org.junit.jupiter.api.Assertions.*;

class JourneyNoticeTest {
    final UUID id=UUID.randomUUID();
    final CharacterGender choice=CharacterGender.FEMALE;
    final IdentitySnapshot before=new IdentitySnapshot(id,1,2,3,Race.HUMAN,null,null);
    final IdentitySnapshot after=new IdentitySnapshot(id,1,2,4,Race.HUMAN,null,choice);

    static Stream<Component> nodes(Component c){
        return Stream.concat(Stream.of(c),c.children().stream().flatMap(JourneyNoticeTest::nodes));
    }
    static List<ClickEvent> clicks(Component c){
        assertNull(c.clickEvent());
        return nodes(c).filter(n->n.clickEvent()!=null).peek(n->{
            assertNotNull(n.hoverEvent());
            assertTrue(((TextComponent)n).content().startsWith("["));
        }).map(Component::clickEvent).toList();
    }
    @Test void firstSelectionLinksToProfileOnly(){
        var line=JourneyNotice.gender(before,after,choice,true,"Cổng (-36, 100, 50)");
        assertTrue(nodes(line).anyMatch(n->((TextComponent)n).content().contains("(-36, 100, 50)")));
        assertEquals(List.of(ClickEvent.runCommand("/ashen profile")),clicks(line));
    }
    @Test void noTrainingPromptForUnverifiedOrDifferentLife(){
        for(var stale:List.of(before,
                new IdentitySnapshot(id,2,2,4,Race.HUMAN,null,choice),
                new IdentitySnapshot(id,1,3,4,Race.HUMAN,null,choice),
                new IdentitySnapshot(id,1,2,3,Race.HUMAN,null,choice),
                new IdentitySnapshot(id,1,2,4,Race.HUMAN,PlayerClass.VANGUARD,choice),
                new IdentitySnapshot(UUID.randomUUID(),1,2,4,Race.HUMAN,null,choice))){
            assertFalse(JourneyNotice.firstChoice(before,stale,choice));
        }
        assertFalse(JourneyNotice.firstChoice(after,after,choice));
        assertFalse(JourneyNotice.firstChoice(before,after,CharacterGender.MALE));
        assertFalse(JourneyNotice.firstChoice(before,null,choice));
    }
    @Test void noCommandsWithoutPermissionOrHint(){
        assertTrue(clicks(JourneyNotice.gender(before,after,choice,false,"private")).isEmpty());
        assertTrue(clicks(JourneyNotice.gender(before,after,choice,true,null)).isEmpty());
        assertTrue(clicks(JourneyNotice.trained(false)).isEmpty());
    }
    @Test void onlyOpenMenusOrGuidance(){
        assertEquals(List.of(ClickEvent.runCommand("/ashen class")),clicks(JourneyNotice.trained(true)));
        assertEquals(List.of(ClickEvent.runCommand("/ashen tower 1")),clicks(JourneyNotice.afterClass(TowerPortal.HUB)));
        for(String floor:TowerPortal.FLOORS)
            assertEquals(List.of(ClickEvent.runCommand("/ashen quest")),clicks(JourneyNotice.afterClass(floor)));
        assertNull(JourneyNotice.afterClass(TowerPortal.FINALE));
        assertNull(JourneyNotice.afterClass("other"));
    }
}

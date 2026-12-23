package com.ashenrealms.rpg.commands;

import java.util.List;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.event.ClickEvent;
import org.junit.jupiter.api.Test;
import static com.ashenrealms.rpg.character.SelectionResult.*;
import static org.junit.jupiter.api.Assertions.*;

class AdventureMenuTest {
    private static final AdventureMenu.Access ALL = new AdventureMenu.Access(true,true,true,true,true);

    private static List<String> commands(Component root) {
        assertNull(root.clickEvent());
        return root.children().stream().filter(child -> child.clickEvent()!=null).map(child -> {
            var click = child.clickEvent();
            assertEquals(ClickEvent.Action.RUN_COMMAND,click.action());
            assertTrue(click.value().startsWith("/ashen "));
            assertNotNull(child.hoverEvent());
            return click.value().substring(7);
        }).toList();
    }

    @Test void entryStagesFollowActualEligibility() {
        assertEquals(List.of(),commands(AdventureMenu.render(ALL,CHARACTER_NOT_LOADED,true,true)));
        assertEquals(List.of("race"),commands(AdventureMenu.render(ALL,RACE_REQUIRED,true,true)));
        assertEquals(List.of("gender","quest","profile gui","map","help"),
                commands(AdventureMenu.render(ALL,TUTORIAL_NOT_COMPLETED,true,true)));
        assertEquals(List.of("class","profile gui","gender","map","help"),
                commands(AdventureMenu.render(ALL,SUCCESS,false,false)));
        assertEquals(List.of("profile gui","gender","map","help"),
                commands(AdventureMenu.render(ALL,LEVEL_TOO_LOW,false,false)));
    }

    @Test void navigationOnlyAndOneWorldSpecificRoute() {
        for (boolean hub : List.of(true,false))
            assertEquals(List.of(hub?"tower next":"quest guide","tower","quest relics","profile gui","gender",
                    "skills","profile gear","hunt","hunt wallet","hunt history","party list","guild list",
                    "reputation","blacksmith cost","map","help"),commands(AdventureMenu.render(ALL,ALREADY_SELECTED,false,hub)));
    }

    @Test void permissionAndFeatureGates() {
        for(int mask=0;mask<32;mask++){
            var access=new AdventureMenu.Access((mask&1)!=0,(mask&2)!=0,(mask&4)!=0,(mask&8)!=0,(mask&16)!=0);
            var links=commands(AdventureMenu.render(access,ALREADY_SELECTED,false,true));
            assertEquals(access.profile() && access.tower(),links.contains("guild list"));
            assertEquals(access.profile() && access.tower(),links.contains("map"));
            assertEquals(access.profile(),links.contains("profile gui"));
            assertEquals(access.identity(),links.contains("gender"));
            assertEquals(access.smith(),links.contains("blacksmith cost"));
            assertEquals(access.classes(),commands(AdventureMenu.render(access,SUCCESS,true,true)).contains("class"));
            assertEquals(access.identity(),commands(AdventureMenu.render(access,RACE_REQUIRED,true,true)).contains("race"));
        }
    }
}

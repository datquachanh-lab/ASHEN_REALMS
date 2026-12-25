package com.ashenrealms.rpg.commands;

import java.util.List;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.event.ClickEvent;
import net.kyori.adventure.text.format.NamedTextColor;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

class JournalLinksTest {
    @Test void journalAccessAloneDoesNotOfferSmithCommands() {
        verify(false, List.of("/ashen profile gui", "/ashen skills"));
    }

    @Test void smithShortcutOnlyRequestsTheQuote() {
        verify(true, List.of("/ashen profile gui", "/ashen skills", "/ashen blacksmith cost"));
    }

    private static void verify(boolean smith, List<String> commands) {
        var row = AshenCommand.journalLinks(smith);
        assertNull(row.clickEvent());
        var links = row.children().stream().filter(c -> c.clickEvent() != null).toList();
        assertEquals(commands.size(), links.size());
        for (int i = 0; i < commands.size(); i++) {
            var cmd = commands.get(i);
            assertEquals(ClickEvent.runCommand(cmd), links.get(i).clickEvent());
            assertEquals(Component.text(cmd, NamedTextColor.YELLOW), links.get(i).hoverEvent().value());
        }
    }
}

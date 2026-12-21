package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.character.AuctionManager.Stock;
import net.kyori.adventure.text.event.ClickEvent;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class AuctionWalletTest {
    @Test void compareOpensSearchButSellOnlySuggestsIncompleteCommand(){
        var line=PaperAuction.stockLine(new Stock("stone_t3",10001));
        assertNull(line.clickEvent());
        assertEquals(2,line.children().size());
        assertEquals(ClickEvent.runCommand("/ah find stone_t3"),line.children().getFirst().clickEvent());
        assertEquals(ClickEvent.suggestCommand("/ah sell stone_t3 "),line.children().getLast().clickEvent());
    }
}

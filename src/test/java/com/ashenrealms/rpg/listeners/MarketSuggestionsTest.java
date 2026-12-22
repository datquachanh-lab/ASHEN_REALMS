package com.ashenrealms.rpg.listeners;

import org.junit.jupiter.api.Test;
import java.util.List;
import static org.junit.jupiter.api.Assertions.*;

class MarketSuggestionsTest {
    @Test void neverOffersConfirmationOrAmounts() {
        assertEquals(List.of("cancel"), MarketSuggestions.trade(new String[]{"c"},List.of("Confirm")));
        assertTrue(MarketSuggestions.trade(new String[]{"confirm",""},List.of()).isEmpty());
        assertTrue(MarketSuggestions.trade(new String[]{"Alex","gold",""},List.of()).isEmpty());
        assertTrue(MarketSuggestions.auction(new String[]{"sell","stone_t3",""}).isEmpty());
        assertEquals(21,MarketSuggestions.auction(new String[]{"sell",""}).size());
        assertEquals(List.of("stone_t3"),MarketSuggestions.trade(new String[]{"Alex","gold","30","stone_t3"},List.of()));
    }
}

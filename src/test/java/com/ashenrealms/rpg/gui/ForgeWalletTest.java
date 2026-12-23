package com.ashenrealms.rpg.gui;

import java.util.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class ForgeWalletTest {
    @Test void overviewNeverCountsAsQuoteAndCannotOverwriteSelection() {
        var s = new BlacksmithGui.SessionState();
        assertNull(s.startOverviewRead());
        s.setActiveTab(BlacksmithGui.Tab.TIER_UPGRADE);
        Object pending=s.startOverviewRead();
        assertNotNull(pending);
        assertNull(s.startOverviewRead());
        BlacksmithGui.applyContentSelection(s,"item:bow");
        assertNull(s.startPriceRead());
        assertFalse(s.consumePriceRead(pending));
        assertNull(s.startOverviewRead());
        var quote=s.startPriceRead();
        assertNotNull(quote);
        assertFalse(s.consumePriceRead(pending));
        assertTrue(s.consumePriceRead(quote));
    }

    @Test void switchingTabsAndSpendingInvalidateOverview() {
        var s = new BlacksmithGui.SessionState();
        s.setActiveTab(BlacksmithGui.Tab.TIER_UPGRADE);
        var old=s.startOverviewRead();
        s.setActiveTab(BlacksmithGui.Tab.REPAIR);
        s.setActiveTab(BlacksmithGui.Tab.TIER_UPGRADE);
        assertFalse(s.consumePriceRead(old));
        var current=s.startOverviewRead();
        assertNotNull(current);
        s.beginAction(UUID.randomUUID());
        assertFalse(s.consumePriceRead(current));
        assertNull(s.startOverviewRead());
    }

    @Test void missingIsDistinctFromZeroAndNonMaterialsAreHidden() {
        assertTrue(BlacksmithGui.stockLines(null).getFirst().contains("/ashen hunt wallet"));
        var stock=Map.of("stone_t1",12L,"stone_t7",47L,"mat_floor_14",55L,
                "mat_floor_02",23L,"mat_floor_01",9L,"private",777L);
        var lines=BlacksmithGui.stockLines(stock);
        assertEquals(List.of("Đá  T1 ×12  ·  T2 ×0  ·  T3 ×0  ·  T4 ×0",
                "Đá  T5 ×0  ·  T6 ×0  ·  T7 ×47","Tầng  1 ×9  ·  2 ×23  ·  14 ×55"),lines);
        assertEquals("Chưa có nguyên liệu tầng.",BlacksmithGui.stockLines(Map.of()).getLast());
    }
}

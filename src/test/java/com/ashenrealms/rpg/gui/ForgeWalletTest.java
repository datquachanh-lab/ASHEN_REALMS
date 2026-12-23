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

    private static com.ashenrealms.rpg.items.ItemRegistry items() throws Exception {
        var cfg = java.nio.file.Path.of("src/main/resources/config");
        return com.ashenrealms.rpg.items.ItemConfigLoader.loadFromPaths(cfg.resolve("items.yml"),cfg.resolve("runes.yml"));
    }

    @Test void allFourteenMaterialsShowOnTheirRegisteredFloor() throws Exception {
        var registry = items();
        var stock = new HashMap<String,Long>();
        for (var m : registry.getMaterials().values()) stock.put(m.id(), (long)stock.size()+1);
        var lines = BlacksmithGui.stockLines(stock,registry);
        assertEquals(14,stock.size());
        for (var m : registry.getMaterials().values()) {
            String expected = m.displayName()+" ×"+stock.get(m.id());
            assertEquals(1,lines.stream().filter(l->l.startsWith("Tầng "+m.floor()+" · ")
                && (l.endsWith(expected) || l.contains(expected+" · "))).count(),expected);
        }
        assertTrue(lines.stream().anyMatch(l->l.startsWith("Tầng 2 · Gỗ Cổ Thụ") && l.contains("Tinh Thể Linh Hồn")));
        assertFalse(lines.stream().anyMatch(l->l.startsWith("Tầng 8") || l.startsWith("Tầng 14")));
    }

    @Test void missingIsDistinctFromZeroAndNonMaterialsAreHidden() throws Exception {
        var registry=items();
        assertTrue(BlacksmithGui.stockLines(null,registry).getFirst().contains("/ashen hunt wallet"));
        var stock=Map.of("stone_t1",12L,"stone_t7",47L,"mat_floor_14",55L,
                "mat_floor_02",23L,"mat_floor_01",9L,"private",777L);
        var lines=BlacksmithGui.stockLines(stock,registry);
        assertEquals(List.of("Đá  T1 ×12  ·  T2 ×0  ·  T3 ×0  ·  T4 ×0",
                "Đá  T5 ×0  ·  T6 ×0  ·  T7 ×47","Tầng 1 · Ashen Iron Shard ×9 · Mossy Stone Core ×23","Tầng 7 · Divine Essence ×55"),lines);
        assertEquals("Chưa có nguyên liệu tầng.",BlacksmithGui.stockLines(Map.of(),registry).getLast());
    }
}

package com.ashenrealms.rpg.stats;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class Wp04StatGrowthTest {
    @Test
    void growthSeparatesRatingsAndCritAndClampsAtBounds() {
        var base = BaseStats.defaults();
        var growth = new StatGrowth(2, 0.10);
        var level50 = growth.atLevel(base, 50);
        for (var stat : StatType.values()) {
            assertEquals(stat == StatType.CRIT ? 5 : 10, growth.atLevel(base, 1).get(stat));
            assertEquals(stat == StatType.CRIT ? 9.9 : 108, level50.get(stat), 1e-10);
        }
        assertEquals(9.9, new StatGrowth(0, 0.10).atLevel(base, 50).get(StatType.CRIT), 1e-10);
        assertEquals(100, growth.atLevel(base, Integer.MAX_VALUE).get(StatType.CRIT));
        assertEquals(5, growth.atLevel(base, Integer.MIN_VALUE).get(StatType.CRIT));
        assertEquals(0, growth.atLevel(base.with(StatType.CRIT, 0), 1).get(StatType.CRIT));
    }

    @Test
    void modelRejectsInvalidRates() {
        for (double bad : new double[]{-1, Double.NaN, Double.POSITIVE_INFINITY, Double.NEGATIVE_INFINITY}) {
            assertThrows(IllegalArgumentException.class, () -> new StatGrowth(bad, 0));
            assertThrows(IllegalArgumentException.class, () -> new StatGrowth(0, bad));
        }
    }
}

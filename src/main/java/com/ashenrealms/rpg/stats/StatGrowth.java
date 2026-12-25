package com.ashenrealms.rpg.stats;

import java.util.EnumMap;

/** Per-level gains. Critical chance is expressed in percentage points. */
public record StatGrowth(double common, double crit) {
    public StatGrowth {
        if (!Double.isFinite(common) || !Double.isFinite(crit) || common < 0 || crit < 0) {
            throw new IllegalArgumentException("Stat growth must be finite and non-negative");
        }
    }

    public BaseStats atLevel(BaseStats base, int level) {
        if (level <= 1 || (common == 0 && crit == 0)) {
            return base;
        }
        var values = new EnumMap<StatType, Double>(StatType.class);
        for (StatType type : StatType.values()) {
            double rate = type == StatType.CRIT ? crit : common;
            double value = base.get(type) + (level - 1) * rate;
            values.put(type, Math.min(value, type.getMaxValue()));
        }
        return new BaseStats(values);
    }
}

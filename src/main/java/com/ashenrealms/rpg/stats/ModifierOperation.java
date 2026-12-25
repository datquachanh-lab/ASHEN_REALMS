package com.ashenrealms.rpg.stats;

/**
 * How a stat or resource modifier is combined during calculation.
 *
 * <p>Calculation order: {@code (base + sum(FLAT)) * (1.0 + sum(PERCENT))}.
 */
public enum ModifierOperation {
    FLAT,
    PERCENT
}

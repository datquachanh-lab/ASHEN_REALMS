package com.ashenrealms.rpg.items;

import java.util.Arrays;
import java.util.Locale;
import java.util.Optional;

/**
 * Equipment progression tiers (T1..T7).
 *
 * <p>Multipliers follow M3_02 Section 3 (PROPOSED tuning).
 */
public enum Tier {

    T1(1, 1.00),
    T2(2, 1.15),
    T3(3, 1.32),
    T4(4, 1.52),
    T5(5, 1.75),
    T6(6, 2.02),
    T7(7, 2.35);

    public static final int MIN_VALUE = 1;
    public static final int MAX_VALUE = 7;

    private final int value;
    private final double multiplier;

    Tier(int value, double multiplier) {
        this.value = value;
        this.multiplier = multiplier;
    }

    public int getValue() {
        return value;
    }

    public double getMultiplier() {
        return multiplier;
    }

    public boolean isMax() {
        return this == T7;
    }

    public Optional<Tier> next() {
        return isMax() ? Optional.empty() : Optional.of(fromValue(value + 1));
    }

    public static Tier fromValue(int value) {
        for (Tier tier : values()) {
            if (tier.value == value) {
                return tier;
            }
        }
        throw new IllegalArgumentException("Tier value must be between 1 and 7, got: " + value);
    }

    public static Optional<Tier> fromKey(String raw) {
        if (raw == null || raw.isBlank()) {
            return Optional.empty();
        }
        String normalized = raw.trim().toUpperCase(Locale.ROOT);
        return Arrays.stream(values())
                .filter(tier -> tier.name().equals(normalized) || String.valueOf(tier.value).equals(normalized))
                .findFirst();
    }
}

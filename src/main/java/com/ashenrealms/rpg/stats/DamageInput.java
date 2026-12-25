package com.ashenrealms.rpg.stats;

import java.util.List;
import java.util.Objects;

/** Caller resolves weapon tier, scaling stat and hit eligibility before evaluation. */
public record DamageInput(DamageType type, Power power, Armor armor, Element element, Critical critical,
                          List<Double> outgoingBonuses, List<Double> incomingReductions,
                          boolean hasUltimate, boolean evaded, boolean blocked) {
    public DamageInput {
        Objects.requireNonNull(type);
        Objects.requireNonNull(power);
        Objects.requireNonNull(armor);
        Objects.requireNonNull(element);
        Objects.requireNonNull(critical);
        outgoingBonuses = List.copyOf(outgoingBonuses);
        incomingReductions = List.copyOf(incomingReductions);
        outgoingBonuses.forEach(DamageInput::finite);
        for (double reduction : incomingReductions) {
            finite(reduction);
            if (reduction < 0 || reduction > 1) {
                throw new IllegalArgumentException("Damage reduction must be a fraction in [0,1]");
            }
        }
    }

    public record Power(double base, double stat, double scalingRate, double multiplier) {
        public Power(double base, double stat, double multiplier) {
            this(base, stat, 0.025, multiplier);
        }
        public Power {
            finite(base, stat, scalingRate, multiplier);
        }
    }

    public record Armor(double defense, double resistance, double penetrationPct, double penetrationFlat) {
        public Armor {
            finite(defense, resistance, penetrationPct, penetrationFlat);
        }
    }

    public record Element(double bonus, double resistance) {
        public Element {
            finite(bonus, resistance);
        }
    }

    public record Critical(boolean canCrit, double stat, double baseMultiplier, double bonus) {
        public Critical(boolean canCrit, double stat, double bonus) {
            this(canCrit, stat, 1.50, bonus);
        }
        public Critical {
            finite(stat, baseMultiplier, bonus);
        }

        public static Critical disabled() {
            return new Critical(false, 0, 0);
        }
    }

    private static void finite(double... values) {
        for (double value : values) {
            if (!Double.isFinite(value)) {
                throw new IllegalArgumentException("Damage input must be finite");
            }
        }
    }
}

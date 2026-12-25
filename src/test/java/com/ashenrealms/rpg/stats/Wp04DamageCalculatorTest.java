package com.ashenrealms.rpg.stats;

import com.ashenrealms.rpg.stats.DamageInput.*;
import org.junit.jupiter.api.Test;
import java.util.ArrayList;
import java.util.List;
import static org.junit.jupiter.api.Assertions.*;

class Wp04DamageCalculatorTest {
    private final DamageCalculator calculator = new DamageCalculator();
    private final Power power = new Power(100, 0, 1);
    private final Element element = new Element(0, 0);
    private final Critical noCrit = Critical.disabled();
    private final Armor unarmored = new Armor(0, 0, 0, 0);

    private DamageInput hit(DamageType type, Armor armor, Critical crit) {
        return new DamageInput(type, power, armor, element, crit, List.of(), List.of(), false, false, false);
    }

    @Test
    void damageTypePenetrationAndArmorFloor() {
        var armor = new Armor(150, 0, 0, 0);
        assertEquals(50, calculator.calculate(hit(DamageType.PHYSICAL, armor, noCrit), 0).finalDamage());
        assertEquals(100, calculator.calculate(hit(DamageType.MAGICAL, armor, noCrit), 0).finalDamage());
        assertEquals(50, calculator.calculate(hit(DamageType.MAGICAL,
                new Armor(0, 150, 0, 0), noCrit), 0).finalDamage());
        assertEquals(100, calculator.calculate(hit(DamageType.TRUE, armor, noCrit), 0).finalDamage());
        assertEquals(100 * 150.0 / 225, calculator.calculate(
                hit(DamageType.PHYSICAL, new Armor(150, 0, 0.5, 0), noCrit), 0).finalDamage(), 1e-10);
        assertEquals(100, calculator.calculate(
                hit(DamageType.MAGICAL, new Armor(0, 150, 0, 200), noCrit), 0).finalDamage());
        assertEquals(20, calculator.calculate(
                hit(DamageType.PHYSICAL, new Armor(3000, 0, 0, 0), noCrit), 0).finalDamage());
    }

    @Test
    void strictCritThresholdAndChanceMultiplierClamps() {
        var threshold = hit(DamageType.TRUE, unarmored, new Critical(true, 50, 0));
        assertEquals(150, calculator.calculate(threshold, Math.nextDown(0.5)).finalDamage());
        assertFalse(calculator.calculate(threshold, 0.5).critical());
        assertFalse(calculator.calculate(threshold, Math.nextUp(0.5)).critical());
        assertEquals(110, calculator.calculate(hit(DamageType.TRUE, unarmored,
                new Critical(true, 200, -5)), Math.nextDown(1.0)).finalDamage(), 1e-10);
        assertEquals(225, calculator.calculate(hit(DamageType.TRUE, unarmored, new Critical(true, 100, 5)), 0).finalDamage());
        assertFalse(calculator.calculate(hit(DamageType.TRUE, unarmored, new Critical(true, -5, 10)), 0).critical());
        assertFalse(calculator.calculate(hit(DamageType.TRUE, unarmored, new Critical(false, 100, 0)), 0).critical());
    }

    @Test
    void resolvedPowerElementsAndOutgoingAreApplied() {
        var outgoing = new ArrayList<>(List.of(0.2, 0.3));
        // Caller supplies the approved Lv5 tier and resolved Shield Bash stat.
        var input = new DamageInput(DamageType.PHYSICAL, new Power(13, 40, 2), unarmored,
                new Element(0.25, -1), noCrit, outgoing, List.of(0.2, 0.25), false, false, false);
        outgoing.clear();
        assertEquals(13 * 2 * 2 * 1.25 * 1.5 * 1.5 * 0.8 * 0.75,
                calculator.calculate(input, 0).finalDamage(), 1e-10);
        for (var e : List.of(new Element(-1, 0), new Element(0, 1))) {
            var elemental = new DamageInput(DamageType.TRUE, power, unarmored, e, noCrit,
                    List.of(), List.of(), false, false, false);
            assertEquals(e.bonus() == -1 ? 25 : 40, calculator.calculate(elemental, 0).finalDamage());
        }
    }

    @Test
    void incomingCapsCombinedFloorAndBlockedHits() {
        for (boolean ult : new boolean[]{false, true}) {
            for (double defense : new double[]{0, 600}) {
                var input = new DamageInput(DamageType.PHYSICAL, power, new Armor(defense, 0, 0, 0),
                        element, noCrit, List.of(), List.of(0.9, 0.9), ult, false, false);
                double expected = defense == 600 ? 12 : (ult ? 25 : 35);
                assertEquals(expected, calculator.calculate(input, 0).finalDamage(), 1e-10);
            }
        }
        for (boolean evaded : new boolean[]{true, false}) {
            for (boolean blocked : new boolean[]{true, false}) {
                var input = new DamageInput(DamageType.TRUE, new Power(0.1, 0, 1), unarmored,
                        element, noCrit, List.of(), List.of(), false, evaded, blocked);
                assertEquals(evaded || blocked ? 0 : 1, calculator.calculate(input, 0).finalDamage());
            }
        }
    }

    @Test
    void rejectsNonFiniteFieldsAndInvalidRolls() {
        for (double bad : new double[]{Double.NaN, Double.POSITIVE_INFINITY, Double.NEGATIVE_INFINITY}) {
            assertThrows(IllegalArgumentException.class, () -> new Power(bad, 1, 1));
            assertThrows(IllegalArgumentException.class, () -> new Armor(0, 0, bad, 0));
            assertThrows(IllegalArgumentException.class, () -> new Critical(true, bad, 0));
            assertThrows(IllegalArgumentException.class, () -> new Element(0, bad));
            assertThrows(IllegalArgumentException.class, () -> new DamageInput(DamageType.TRUE, power,
                    unarmored, element, noCrit, List.of(bad), List.of(), false, false, false));
        }
        var input = hit(DamageType.TRUE, unarmored, noCrit);
        for (double bad : new double[]{-0.1, 1, Double.NaN, Double.POSITIVE_INFINITY, Double.NEGATIVE_INFINITY}) {
            assertThrows(IllegalArgumentException.class, () -> calculator.calculate(input, bad));
        }
    }
}

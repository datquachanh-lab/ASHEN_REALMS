package com.ashenrealms.rpg.stats;

public final class DamageCalculator {
    public DamageResult calculate(DamageInput input, double critRoll) {
        if (!(critRoll >= 0 && critRoll < 1)) {
            throw new IllegalArgumentException("Critical roll must be in [0,1)");
        }
        if (input.evaded() || input.blocked()) {
            return new DamageResult(0, false);
        }
        var power = input.power();
        double raw = power.base() * (1 + power.stat() * power.scalingRate()) * power.multiplier();
        var element = input.element();
        double elemental = Math.max(0.25, (1 + element.bonus())
                * (1 - Math.clamp(element.resistance(), -0.50, 0.60)));

        var crit = input.critical();
        boolean critical = crit.canCrit() && critRoll < Math.clamp(crit.stat() / 100, 0, 1);
        double critMultiplier = critical ? Math.clamp(crit.baseMultiplier() + crit.bonus(), 1.10, 2.25) : 1;
        double outgoing = 1 + input.outgoingBonuses().stream().mapToDouble(Double::doubleValue).sum();
        double incoming = 1;
        for (double reduction : input.incomingReductions()) {
            incoming *= 1 - reduction;
        }
        incoming = Math.max(input.hasUltimate() ? 0.25 : 0.35, incoming);
        double mitigation = Math.max(0.12, armorFactor(input.type(), input.armor()) * incoming);
        double damage = raw * elemental * critMultiplier * outgoing * mitigation;
        if (!Double.isFinite(damage)) {
            throw new IllegalArgumentException("Damage exceeds finite range");
        }
        return new DamageResult(Math.max(1, damage), critical);
    }

    private static double armorFactor(DamageType type, DamageInput.Armor armor) {
        if (type == DamageType.TRUE) {
            return 1;
        }
        double defense = type == DamageType.PHYSICAL ? armor.defense() : armor.resistance();
        double effective = Math.max(0, defense * (1 - armor.penetrationPct()) - armor.penetrationFlat());
        return Math.max(0.20, 150 / (150 + effective));
    }
}

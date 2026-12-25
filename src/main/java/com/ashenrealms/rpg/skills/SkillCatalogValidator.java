package com.ashenrealms.rpg.skills;

import java.util.EnumSet;
import java.util.Set;

public final class SkillCatalogValidator {
    private static final Set<String> ELEMENTS = Set.of("NONE", "PHYSICAL", "ARCANE", "HOLY", "FIRE", "FROST", "SHADOW");
    private static final Set<String> STATS = Set.of("NONE", "STR", "INT", "DEX", "WIS", "DEF", "ADAPTIVE");

    private SkillCatalogValidator() {}

    static void validate(SkillDefinition d) {
        SkillBehaviorId behavior = d.behavior();
        require(d, "behavior-id", behavior != null && behavior.id().equals(d.id()));
        require(d, "owner-id", behavior.owner.equals(d.ownerId()));
        require(d, "slot", behavior.slot == d.slot());
        require(d, "owner-type", d.ownerType() == (behavior.slot == 6
                ? SkillDefinition.OwnerType.RACE : SkillDefinition.OwnerType.CLASS));
        require(d, "is-ultimate", d.ultimate() == (behavior.slot == 7));
        require(d, "micro-gcd", d.microGcd() == behavior.microGcd());
        require(d, "resource-type", d.resource() != null);
        range(d, "base-cost", d.baseCost(), Double.MAX_VALUE);
        require(d, "base-cost", d.resource() != SkillDefinition.Resource.NONE || d.baseCost() == 0);
        range(d, "cooldown-sec", d.cooldownSec(), Long.MAX_VALUE / 1.0e9);
        range(d, "cast-time-sec", d.castTimeSec(), Long.MAX_VALUE / 1.0e9);
        range(d, "duration-sec", d.durationSec(), Long.MAX_VALUE / 1.0e9);
        range(d, "base-power", d.basePower(), Double.MAX_VALUE);
        range(d, "multiplier", d.multiplier(), Double.MAX_VALUE);
        range(d, "base-poise", d.basePoise(), Double.MAX_VALUE);
        range(d, "range", d.range(), Double.MAX_VALUE);
        range(d, "radius", d.radius(), Double.MAX_VALUE);
        range(d, "angle-deg", d.angleDeg(), 360);
        require(d, "hits", d.hits() >= 1);
        require(d, "aoe-targets", d.aoeTargets() >= 1);
        require(d, "element", d.element() != null && ELEMENTS.contains(d.element()));
        require(d, "scaling-stat", d.scalingStat() != null && STATS.contains(d.scalingStat()));
        require(d, "phases", !d.phases().isEmpty());
        var seen = EnumSet.noneOf(SkillPhase.Kind.class);
        for (SkillPhase phase : d.phases()) {
            require(d, "phases.kind", phase.kind() != null && seen.add(phase.kind()));
            if (phase.kind() == SkillPhase.Kind.DOT || phase.kind() == SkillPhase.Kind.UTILITY) {
                require(d, "phases." + phase.kind(), !(phase.appliesPoise() || phase.canParry()
                        || phase.canCrit() || phase.canDodge()));
            }
            if (phase.kind() == SkillPhase.Kind.GROUND_HIT) require(d, "phases.can-parry", !phase.canParry());
        }
        d.parameters().forEach((key, value) -> {
            double cap = switch (key) {
                case "dr" -> d.ultimate() ? 0.75 : 0.65;
                case "shield-cap", "shield-hp-ratio", "hp-ratio" -> 0.45;
                case "total-cdr-cap" -> 0.35;
                case "cdr" -> 1.0;
                case "slow" -> 0.50;
                case "boss-slow" -> 0.30;
                default -> Double.MAX_VALUE;
            };
            range(d, "parameters." + key, value, cap);
        });
        for (String key : behavior.parameterKeys) {
            require(d, "parameters." + key, d.parameters().containsKey(key));
        }
        for (String key : d.parameters().keySet()) {
            require(d, "parameters." + key, behavior.parameterKeys.contains(key));
        }
    }

    private static void range(SkillDefinition d, String key, double value, double cap) {
        require(d, key, Double.isFinite(value) && value >= 0 && value <= cap);
    }

    private static void require(SkillDefinition d, String path, boolean valid) {
        if (!valid) throw new IllegalArgumentException("skills." + d.id() + "." + path + ": invalid value or binding");
    }
}

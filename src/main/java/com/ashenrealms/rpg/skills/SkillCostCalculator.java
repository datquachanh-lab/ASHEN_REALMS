package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.resources.ResourceType;
import com.ashenrealms.rpg.stats.CharacterStats;
import com.ashenrealms.rpg.stats.ClassModifierRegistry;
import com.ashenrealms.rpg.stats.StatConfig;
import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.Objects;
import java.util.UUID;

public final class SkillCostCalculator {
    public record Quote(long amount) {
        public boolean requiresConsume() { return amount > 0; }
    }

    private static final BigDecimal MP_GROWTH = new BigDecimal("0.030");
    private static final BigDecimal STA_GROWTH = new BigDecimal("0.015");
    private static final BigDecimal EXCESS_RATE = new BigDecimal("0.020");

    private SkillCostCalculator() {}

    public static double baseClassMaxMp(UUID uuid, PlayerClass playerClass, int level,
                                        StatConfig config, ClassModifierRegistry classes) {
        if (level < 1) throw new IllegalArgumentException("level must be positive");
        return CharacterStats.calculate(uuid, config.baseStatsForLevel(level), classes.getStatModifiers(playerClass),
                classes.getResourceModifiers(playerClass), config).getMaxResource(ResourceType.MP);
    }

    public static Quote quote(SkillDefinition skill, int level, double preRacialMaxMp) {
        return quote(skill.resource(), skill.baseCost(), level, preRacialMaxMp);
    }

    public static Quote quote(SkillDefinition.Resource resource, double base, int level, double preRacialMaxMp) {
        Objects.requireNonNull(resource, "resource");
        if (!Double.isFinite(base) || base < 0 || !Double.isFinite(preRacialMaxMp) || preRacialMaxMp < 0 || level < 1) {
            throw new IllegalArgumentException("Invalid skill price inputs");
        }
        if (resource == SkillDefinition.Resource.NONE || base == 0) return new Quote(0);
        boolean mp = resource == SkillDefinition.Resource.MP;
        BigDecimal growth = mp ? MP_GROWTH : STA_GROWTH;
        BigDecimal factor = BigDecimal.ONE.add(growth.multiply(BigDecimal.valueOf(level - 1L)));
        BigDecimal amount = BigDecimal.valueOf(base).multiply(factor);
        if (mp && preRacialMaxMp > 220) {
            amount = amount.add(BigDecimal.valueOf(preRacialMaxMp).subtract(BigDecimal.valueOf(220)).multiply(EXCESS_RATE));
        }
        return new Quote(amount.setScale(0, RoundingMode.HALF_EVEN).longValueExact());
    }
}

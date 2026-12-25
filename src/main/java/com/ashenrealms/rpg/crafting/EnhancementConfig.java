package com.ashenrealms.rpg.crafting;

import com.ashenrealms.rpg.items.Tier;

import java.util.Collections;
import java.util.EnumMap;
import java.util.Map;
import java.util.Objects;
import java.util.Optional;

/**
 * Immutable configuration for Tier Upgrades (T1->T7), Stone Fusion (5:1), Repair, and Rune Infusion.
 */
public final class EnhancementConfig {

    public record TierUpgradeRule(
            Tier fromTier,
            Tier toTier,
            Tier stoneTier,
            long stoneCost,
            long goldCost,
            double successRate,
            int pityThreshold
    ) {
        public TierUpgradeRule {
            Objects.requireNonNull(fromTier, "fromTier must not be null");
            Objects.requireNonNull(toTier, "toTier must not be null");
            Objects.requireNonNull(stoneTier, "stoneTier must not be null");
            if (fromTier == Tier.T7 || toTier.getValue() != fromTier.getValue() + 1) {
                throw new IllegalArgumentException("Invalid tier transition: " + fromTier + " -> " + toTier);
            }
            if (stoneCost <= 0L) {
                throw new IllegalArgumentException("stoneCost must be > 0");
            }
            if (goldCost < 0L) {
                throw new IllegalArgumentException("goldCost must be >= 0");
            }
            if (!Double.isFinite(successRate) || successRate <= 0.0 || successRate > 1.0) {
                throw new IllegalArgumentException("successRate must be in (0, 1], got: " + successRate);
            }
            if (pityThreshold < 1) {
                throw new IllegalArgumentException("pityThreshold must be >= 1, got: " + pityThreshold);
            }
        }
    }

    public record StoneFusionRule(int ratio, long goldCost, Tier maxTier) {
        public StoneFusionRule {
            if (ratio != 5) {
                throw new IllegalArgumentException("Stone Fusion ratio is locked to 5:1 (M3-Q02=A), got: " + ratio);
            }
            if (goldCost < 0L) {
                throw new IllegalArgumentException("goldCost must be >= 0");
            }
            Objects.requireNonNull(maxTier, "maxTier must not be null");
        }
    }

    public record RepairRule(long baseGoldCost, long goldPerDurability) {
        public RepairRule {
            if (baseGoldCost < 0L || goldPerDurability < 0L) {
                throw new IllegalArgumentException("repair costs must be >= 0");
            }
        }

        public long calculateCost(int missingDurability) {
            if (missingDurability <= 0) {
                return 0L;
            }
            return baseGoldCost + (long) missingDurability * goldPerDurability;
        }
    }

    public record RuneInfusionRule(
            long unlockSocketGoldCost,
            long infusionGoldCost,
            double infusionSuccessRate,
            long repairBrokenSocketGoldCost,
            boolean brokenSocketOnFail
    ) {
        public RuneInfusionRule {
            if (unlockSocketGoldCost < 0L || infusionGoldCost < 0L || repairBrokenSocketGoldCost < 0L) {
                throw new IllegalArgumentException("rune costs must be >= 0");
            }
            if (!Double.isFinite(infusionSuccessRate) || infusionSuccessRate <= 0.0 || infusionSuccessRate > 1.0) {
                throw new IllegalArgumentException("infusionSuccessRate must be in (0, 1], got: " + infusionSuccessRate);
            }
        }
    }

    private final Map<Tier, TierUpgradeRule> tierUpgrades;
    private final StoneFusionRule stoneFusion;
    private final RepairRule repair;
    private final RuneInfusionRule runeInfusion;

    public EnhancementConfig(
            Map<Tier, TierUpgradeRule> tierUpgrades,
            StoneFusionRule stoneFusion,
            RepairRule repair,
            RuneInfusionRule runeInfusion
    ) {
        Objects.requireNonNull(tierUpgrades, "tierUpgrades must not be null");
        EnumMap<Tier, TierUpgradeRule> copy = new EnumMap<>(Tier.class);
        copy.putAll(tierUpgrades);
        this.tierUpgrades = Collections.unmodifiableMap(copy);
        this.stoneFusion = Objects.requireNonNull(stoneFusion, "stoneFusion must not be null");
        this.repair = Objects.requireNonNull(repair, "repair must not be null");
        this.runeInfusion = Objects.requireNonNull(runeInfusion, "runeInfusion must not be null");
    }

    public Optional<TierUpgradeRule> findUpgradeRule(Tier fromTier) {
        return fromTier == null ? Optional.empty() : Optional.ofNullable(tierUpgrades.get(fromTier));
    }

    public Map<Tier, TierUpgradeRule> getTierUpgrades() {
        return tierUpgrades;
    }

    public StoneFusionRule getStoneFusion() {
        return stoneFusion;
    }

    public RepairRule getRepair() {
        return repair;
    }

    public RuneInfusionRule getRuneInfusion() {
        return runeInfusion;
    }
}

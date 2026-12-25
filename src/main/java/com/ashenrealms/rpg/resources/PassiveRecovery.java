package com.ashenrealms.rpg.resources;

import com.ashenrealms.rpg.skills.SkillPorts.Life;
import java.util.EnumMap;
import java.util.Map;
import java.util.Objects;
import java.util.Set;

/**
 * M2.2 resource model section 3.1. Owner-thread calculation only. One instance per
 * admitted life. Settle the interval BEFORE changing a pool/max, then report actual
 * outcomes at the same timestamp. No offline time, JDBC, or scheduling here.
 */
public final class PassiveRecovery {
    public enum Event { DEALT_DAMAGE, TOOK_HIT, COMBAT_CAST, SPENT_MP, SPENT_STA, DODGED }

    public record Admission(Life life, long characterGeneration) {
        public Admission {
            Objects.requireNonNull(life.session());
            Objects.requireNonNull(life.world());
            if (characterGeneration <= 0 || life.generation() <= 0) throw new IllegalArgumentException();
        }
    }

    private static final long SECOND = 1_000_000_000L;
    private static final ResourceType[] POOLS = ResourceType.values();
    private final Admission admission;
    private long last;
    private long combatLeft;
    private long manaLeft;
    private long staminaLeft;
    private long poiseLeft;
    private boolean retired;

    public PassiveRecovery(Admission admission, long admittedAtNanos) {
        this.admission = Objects.requireNonNull(admission);
        last = admittedAtNanos;
    }

    /** Only remaining delays can cross a session boundary. No balance, rate or offline credit. */
    public record Delays(java.util.UUID owner, long generation, long sampledAt, long combat, long mana, long stamina, long poise) {
        public boolean expired(long now) {
            return Long.compareUnsigned(now - sampledAt,
                    Math.max(Math.max(combat, mana), Math.max(stamina, poise))) >= 0;
        }
    }

    public Delays detach(long now, Set<Event> pending) {
        if (retired || now - last < 0) return null;
        elapse(now);
        apply(pending);
        retire();
        return new Delays(admission.life().id(), admission.characterGeneration(), now, combatLeft, manaLeft, staminaLeft, poiseLeft);
    }

    public PassiveRecovery(Admission admission, long now, Delays delays) {
        this(admission, now);
        if (delays == null || delays.expired(now) || !admission.life().id().equals(delays.owner())
                || admission.characterGeneration() != delays.generation()) return;
        long elapsed = now - delays.sampledAt();
        combatLeft = Math.max(0, delays.combat() - elapsed);
        manaLeft = Math.max(0, delays.mana() - elapsed);
        staminaLeft = Math.max(0, delays.stamina() - elapsed);
        poiseLeft = Math.max(0, delays.poise() - elapsed);
    }

    public void retire() {
        retired = true;
    }

    /**
     * Returns positive, capped increments for immediate use only. Never queue the result.
     * Caller must retire on death, exit or loss of admission. Stagger refill belongs to
     * PoiseManager. Events at now start new windows, never retroactively change past time.
     */
    public Map<ResourceType, Double> settle(Admission current, long now, ResourceSnapshot before,
                                             boolean staggered, Set<Event> outcomes) {
        long elapsed = now - last;
        if (retired || !admission.equals(current) || elapsed < 0) return Map.of();
        Objects.requireNonNull(outcomes);
        if (before == null || !before.isComplete() || !admission.life().id().equals(before.getOwnerUuid())
                || !valid(before)) {
            retire();
            return Map.of();
        }

        EnumMap<ResourceType, Double> result = null;
        if (elapsed > 0) {
            long combat = Math.min(elapsed, combatLeft);
            for (ResourceType pool : POOLS) {
                double max = before.getMax(pool);
                double value = before.getCurrent(pool);
                if (value >= max || (pool == ResourceType.POISE && staggered)) continue;
                long delay = switch (pool) {
                    case HP -> 0;
                    case MP -> manaLeft;
                    case STA -> staminaLeft;
                    case POISE -> poiseLeft;
                };
                double in = Math.max(0, combat - delay) / (double) SECOND;
                double out = Math.max(0, elapsed - Math.max(combat, delay)) / (double) SECOND;
                double gain = switch (pool) {
                    case HP -> out * .03 * max;
                    case MP -> in * (1.5 + .005 * max) + out * .06 * max;
                    case STA -> in * (8 + .025 * max) + out * (25 + .10 * max);
                    case POISE -> (in * .12 + out * .25) * max;
                };
                double amount = Math.min(max - value, gain);
                if (value + amount > value) {
                    if (result == null) result = new EnumMap<>(ResourceType.class);
                    result.put(pool, amount);
                }
            }
            elapse(now);
        }
        apply(outcomes);
        return result == null ? Map.of() : Map.copyOf(result);
    }

    private void elapse(long now) {
        long elapsed = now - last;
        combatLeft = Math.max(0, combatLeft - elapsed);
        manaLeft = Math.max(0, manaLeft - elapsed);
        staminaLeft = Math.max(0, staminaLeft - elapsed);
        poiseLeft = Math.max(0, poiseLeft - elapsed);
        last = now;
    }

    private void apply(Set<Event> outcomes) {
        for (Event event : outcomes) {
            switch (event) {
                case DEALT_DAMAGE, COMBAT_CAST -> combatLeft = 6 * SECOND;
                case TOOK_HIT -> {
                    combatLeft = 6 * SECOND;
                    poiseLeft = 4 * SECOND;
                }
                case SPENT_MP -> manaLeft = 2_500_000_000L;
                case SPENT_STA -> staminaLeft = Math.max(staminaLeft, 500_000_000L);
                case DODGED -> staminaLeft = 1_200_000_000L;
            }
        }
    }

    private static boolean valid(ResourceSnapshot snapshot) {
        for (ResourceType type : POOLS) {
            double value = snapshot.getCurrent(type);
            double max = snapshot.getMax(type);
            if (!Double.isFinite(value) || !Double.isFinite(max) || max < type.getMinMaximum()
                    || max > type.getMaxCap() || value < 0 || value > max) return false;
        }
        return snapshot.getCurrent(ResourceType.HP) > 0;
    }
}

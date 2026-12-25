package com.ashenrealms.rpg.items;

/**
 * Immutable durability state with strict domain bounds:
 * {@code max >= 1} and {@code 0 <= current <= max}.
 */
public record DurabilityState(int current, int max) {

    public DurabilityState {
        if (max < 1) {
            throw new IllegalArgumentException("maxDurability must be >= 1, got: " + max);
        }
        if (current < 0 || current > max) {
            throw new IllegalArgumentException(
                    "durability must be in [0.." + max + "], got: " + current);
        }
    }

    public static DurabilityState full(int max) {
        return new DurabilityState(max, max);
    }

    public boolean isBroken() {
        return current == 0;
    }

    public boolean isFull() {
        return current == max;
    }

    public double ratio() {
        return (double) current / (double) max;
    }

    public DurabilityState withDamage(int amount) {
        if (amount < 0) {
            throw new IllegalArgumentException("damage amount must be >= 0, got: " + amount);
        }
        int next = Math.max(0, current - amount);
        return new DurabilityState(next, max);
    }

    public DurabilityState repairedBy(int amount) {
        if (amount < 0) {
            throw new IllegalArgumentException("repair amount must be >= 0, got: " + amount);
        }
        int next = Math.min(max, current + amount);
        return new DurabilityState(next, max);
    }

    public DurabilityState repairedFull() {
        return new DurabilityState(max, max);
    }
}

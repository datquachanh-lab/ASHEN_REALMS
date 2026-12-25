package com.ashenrealms.rpg.resources;

/**
 * Bounded exponential backoff configuration for failed SQLite resource saves (FIX C1).
 */
public record RetryPolicy(
        long initialDelayMillis,
        long maxDelayMillis,
        int maxAttempts
) {

    public static final long DEFAULT_INITIAL_DELAY_MILLIS = 5_000L;
    public static final long DEFAULT_MAX_DELAY_MILLIS = 15L * 60_000L;
    public static final int DEFAULT_MAX_ATTEMPTS = 10;

    public RetryPolicy {
        if (initialDelayMillis < 0L) {
            throw new IllegalArgumentException("initialDelayMillis must be >= 0");
        }
        if (maxDelayMillis < initialDelayMillis) {
            throw new IllegalArgumentException("maxDelayMillis must be >= initialDelayMillis");
        }
        if (maxAttempts < 1) {
            throw new IllegalArgumentException("maxAttempts must be >= 1");
        }
    }

    public static RetryPolicy defaults() {
        return new RetryPolicy(DEFAULT_INITIAL_DELAY_MILLIS, DEFAULT_MAX_DELAY_MILLIS, DEFAULT_MAX_ATTEMPTS);
    }

    /**
     * Computes capped exponential backoff delay in milliseconds for the given failure attempt count (1-based).
     */
    public long computeBackoffMillis(int attemptCount) {
        if (initialDelayMillis == 0L) {
            return 0L;
        }
        int steps = Math.max(0, Math.min(30, attemptCount - 1));
        long delay = initialDelayMillis;
        for (int i = 0; i < steps; i++) {
            if (delay >= maxDelayMillis / 2L) {
                return maxDelayMillis;
            }
            delay *= 2L;
        }
        return Math.min(maxDelayMillis, delay);
    }
}

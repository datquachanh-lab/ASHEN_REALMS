package com.ashenrealms.rpg.combat;

import java.util.Objects;
import java.util.function.LongSupplier;

/** Relative deadlines in the clock's monotonic time domain. */
public final class CombatClock {
    private final LongSupplier nanosSupplier;

    public CombatClock(LongSupplier nanosSupplier) {
        this.nanosSupplier = Objects.requireNonNull(nanosSupplier);
    }

    public static CombatClock system() {
        return new CombatClock(System::nanoTime);
    }

    public long monotonicNanos() {
        return nanosSupplier.getAsLong();
    }

    public Deadline deadlineAfter(long durationNanos) {
        return new Deadline(monotonicNanos(), durationNanos);
    }

    public record Deadline(long startedAt, long durationNanos) {
        public Deadline {
            if (durationNanos < 0) {
                throw new IllegalArgumentException("Negative duration");
            }
        }

        /** Unsigned elapsed time remains ordered across a signed nanoTime wrap. */
        public boolean isActiveAt(long now) {
            return Long.compareUnsigned(now - startedAt, durationNanos) < 0;
        }
    }
}

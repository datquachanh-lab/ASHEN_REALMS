package com.ashenrealms.rpg.combat;

import java.util.Objects;

/** The resource port reports what was actually spent, including a positive-to-zero edge. */
public record AppliedLoss(Status status, double before, double applied, double after, boolean crossedZero) {
    public enum Status { APPLIED, UNAVAILABLE }

    public AppliedLoss {
        Objects.requireNonNull(status);
        if (!Double.isFinite(before) || !Double.isFinite(applied) || !Double.isFinite(after)
                || before < 0 || applied < 0 || after < 0 || applied > before
                || after != before - applied || crossedZero != (before > 0 && after == 0)
                || (status == Status.UNAVAILABLE && applied != 0)) {
            throw new IllegalArgumentException("Inconsistent resource loss");
        }
    }
}

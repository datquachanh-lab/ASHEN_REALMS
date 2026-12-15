package com.ashenrealms.rpg.database;

/**
 * Structured outcome of {@link DatabaseManager#shutdownWithFlush} reporting whether worker
 * termination, pre-close flush, and connection closure all succeeded without timeout or interrupt.
 */
public record ShutdownResult(
        boolean workerTerminatedCleanly,
        boolean interrupted,
        boolean flushSucceeded,
        boolean connectionClosedCleanly,
        String failureSummary,
        boolean recoveryExportSucceeded
) {

    public ShutdownResult(boolean workerTerminatedCleanly, boolean interrupted, boolean flushSucceeded,
                          boolean connectionClosedCleanly, String failureSummary) {
        this(workerTerminatedCleanly, interrupted, flushSucceeded, connectionClosedCleanly, failureSummary, false);
    }

    /** Export is true only when a failed flush needed recovery and every required export succeeded. */
    public record FlushResult(boolean flushSucceeded, boolean recoveryExportSucceeded) {
        public static FlushResult persisted() { return new FlushResult(true, false); }
        public static FlushResult failed(boolean exported) { return new FlushResult(false, exported); }

        public FlushResult combine(FlushResult other) {
            if (flushSucceeded) return other;
            if (other.flushSucceeded) return this;
            return failed(recoveryExportSucceeded && other.recoveryExportSucceeded);
        }
    }

    public static ShutdownResult clean() {
        return new ShutdownResult(true, false, true, true, "");
    }

    public boolean isClean() {
        return workerTerminatedCleanly
                && !interrupted
                && flushSucceeded
                && connectionClosedCleanly;
    }
}

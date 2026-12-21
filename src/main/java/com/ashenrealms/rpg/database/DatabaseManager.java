package com.ashenrealms.rpg.database;

import org.sqlite.SQLiteConfig;
import org.sqlite.SQLiteConnection;

import java.io.File;
import java.io.IOException;
import java.lang.reflect.InvocationTargetException;
import java.nio.channels.FileChannel;
import java.nio.channels.FileLock;
import java.nio.channels.OverlappingFileLockException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.sql.Connection;
import java.sql.Driver;
import java.sql.DriverManager;
import java.sql.SQLException;
import java.sql.Statement;
import java.util.Enumeration;
import java.util.List;
import java.util.Locale;
import java.util.Objects;
import java.util.Properties;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.RejectedExecutionException;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicReference;
import java.util.concurrent.locks.ReentrantLock;
import java.util.function.BooleanSupplier;
import java.util.function.Supplier;
import com.ashenrealms.rpg.database.ShutdownResult.FlushResult;
import java.util.logging.Level;
import java.util.logging.Logger;

/**
 * Manages the SQLite connection lifecycle, schema migrations, and single-threaded async execution
 * so database work never blocks the Paper server main thread.
 */
public final class DatabaseManager {

    public static final String WORKER_THREAD_NAME = "ashen-db-worker";
    public static final long DEFAULT_WORKER_DRAIN_TIMEOUT_MS = 5_000L;
    public static final long DEFAULT_FORCE_DRAIN_TIMEOUT_MS = 2_000L;
    public static final long DEFAULT_LOCK_TIMEOUT_MS = 2_000L;

    /**
     * System-property key storing only JDK-bootstrap types ({@link ConcurrentHashMap}{@code <String, String>})
     * so plugin classloaders are never retained across Paper reloads.
     */
    private static final String JVM_OWNER_REGISTRY_PROP = "com.ashenrealms.rpg.sqlite.activeOwners";
    private static final AtomicInteger ACTIVE_CONNECTIONS_IN_CLASSLOADER = new AtomicInteger(0);

    @FunctionalInterface
    public interface SqlFunction<T, R> {
        R apply(T connection) throws SQLException;
    }

    @FunctionalInterface
    public interface SqlConsumer<T> {
        void accept(T connection) throws SQLException;
    }

    @FunctionalInterface
    public interface ConnectionCloseAction {
        void close(Connection connection) throws SQLException;
    }

    public enum ShutdownState {
        RUNNING, QUIESCING, DRAINING, FINAL_PERSISTENCE, CLOSING, SHUTDOWN_INCOMPLETE, TERMINATED
    }

    @FunctionalInterface
    interface LockFileUnlink {
        void delete(Path path) throws IOException;
    }

    private static final int NORMAL_BUSY_MS = 5000;
    private static final int FINAL_BUSY_MS = 2000;
    private final AtomicReference<CompletableFuture<ShutdownResult>> shutdownFlight = new AtomicReference<>();
    private final Object workerExitGate = new Object();
    private volatile Thread workerThread;
    private volatile ShutdownState shutdownState = ShutdownState.RUNNING;
    private LockFileUnlink lockFileUnlink = Files::deleteIfExists;

    private final File databaseFile;
    private final String jdbcUrl;
    private final boolean fileBacked;
    private final Logger logger;
    private final MigrationRunner migrationRunner;
    private final ExecutorService dbExecutor;
    private final ReentrantLock connectionLock = new ReentrantLock();
    private final String ownerToken = UUID.randomUUID().toString();
    private final String ownershipKey;

    private volatile ConnectionCloseAction connectionCloseAction = Connection::close;
    private Connection connection;
    private FileChannel lockFileChannel;
    private FileLock osFileLock;
    private volatile boolean ownershipHeld;
    private volatile boolean countedInClassLoader;
    private volatile boolean initialized;
    private volatile boolean shuttingDown;
    private volatile boolean workerTimedOutDuringShutdown;
    private volatile boolean closeRequested;
    private volatile boolean closeFailed;
    private volatile boolean connectionClosed;
    private volatile long activeShutdownLockTimeoutMs = DEFAULT_LOCK_TIMEOUT_MS;
    private volatile long lastSyncTimeoutMillisForTest;
    private volatile Runnable afterDeferredCloseHookForTest;

    private final boolean identities;
    private volatile boolean resetUncertain;
    public void freezeForReconciliation() { resetUncertain = true; }
    public boolean requiresReconciliation() { return resetUncertain; }
    private final ConcurrentHashMap<UUID,Long> generations = new ConcurrentHashMap<>();

    public static List<DatabaseMigration> identityMigrations() {
        return List.of(new V1InitialSchemaMigration(), new V2CharacterResourcesMigration(),
                new V3ItemsAndEquipmentMigration(), new V4CharacterIdentityMigration());
    }

    public boolean usesIdentity() { return identities; }

    /** Admission only. Queued work and persisted snapshots must retain this original token. */
    public long generation(UUID id) { return generations.getOrDefault(id, 0L); }

    /** Original party at kill time. Never resolve generations from current UUIDs for queued work. */
    public <T> CompletableFuture<T> forHunt(Map<UUID,Long> captured, SqlFunction<Connection,T> work) {
        return forOwners(captured,work);
    }
    public <T> CompletableFuture<T> forOwners(Map<UUID,Long> captured, SqlFunction<Connection,T> work) {
        var owners=Map.copyOf(captured);
        if(!identities || owners.size()<2 || owners.size()>5)
            return CompletableFuture.failedFuture(new IllegalArgumentException("Invalid hunting group"));
        return supplyAsync(c->{
            try(var scope=GenerationFence.batch(c,owners)){
                for(var entry:owners.entrySet())
                    if(GenerationFence.state(c,entry.getKey())!=entry.getValue())
                        throw new SQLException("Stale hunting group");
                return work.apply(c);
            }
        });
    }
    public <T> CompletableFuture<T> forCharacter(UUID id, SqlFunction<Connection,T> work) {
        return forGeneration(id, generation(id), work);
    }

    public <T> CompletableFuture<T> forGeneration(UUID id, long expected, SqlFunction<Connection,T> work) {
        if (!identities) return supplyAsync(work);
        return supplyAsync(c -> {
            if (GenerationFence.state(c,id) != expected || expected == -Long.MAX_VALUE)
                throw new SQLException("Stale or exhausted character generation");
            long target = expected > 0 ? expected : 1 - expected;
            try (var guard = GenerationFence.bind(c,id,target)) {
                return work.apply(c);
            } finally {
                if (!resetUncertain) {
                    try {
                        long actual = GenerationFence.state(c,id);
                        if (actual != expected) generations.put(id, actual);
                    } catch (SQLException ex) {
                        freezeForReconciliation();
                        throw ex;
                    }
                }
            }
        });
    }

    public static List<DatabaseMigration> defaultMigrations() {
        return List.of(
                new V1InitialSchemaMigration(),
                new V2CharacterResourcesMigration()
        );
    }

    public static List<DatabaseMigration> m3Migrations() {
        return List.of(
                new V1InitialSchemaMigration(),
                new V2CharacterResourcesMigration(),
                new V3ItemsAndEquipmentMigration()
        );
    }

    public DatabaseManager(File databaseFile, Logger logger) {
        this(
                Objects.requireNonNull(databaseFile, "databaseFile must not be null"),
                "jdbc:sqlite:" + databaseFile.getAbsolutePath(),
                true,
                defaultMigrations(),
                logger
        );
    }

    public DatabaseManager(File databaseFile, List<DatabaseMigration> migrations, Logger logger) {
        this(
                Objects.requireNonNull(databaseFile, "databaseFile must not be null"),
                "jdbc:sqlite:" + databaseFile.getAbsolutePath(),
                true,
                migrations,
                logger
        );
    }

    public DatabaseManager(String jdbcUrl, boolean fileBacked, Logger logger) {
        this(
                null,
                Objects.requireNonNull(jdbcUrl, "jdbcUrl must not be null"),
                fileBacked,
                defaultMigrations(),
                logger
        );
    }

    private DatabaseManager(
            File databaseFile,
            String jdbcUrl,
            boolean fileBacked,
            List<DatabaseMigration> migrations,
            Logger logger
    ) {
        this.databaseFile = databaseFile;
        this.jdbcUrl = jdbcUrl;
        this.fileBacked = fileBacked;
        this.ownershipKey = resolveOwnershipKey(databaseFile, fileBacked);
        this.logger = logger;
        this.identities = migrations.stream().anyMatch(V4CharacterIdentityMigration.class::isInstance);
        this.migrationRunner = new MigrationRunner(
                Objects.requireNonNull(migrations, "migrations must not be null"),
                logger
        );
        this.dbExecutor = Executors.newSingleThreadExecutor(runnable -> {
            Thread thread = new Thread(() -> {
                try {
                    runnable.run();
                } finally {
                    finishWorkerExit();
                }
            }, WORKER_THREAD_NAME);
            workerThread = thread;
            thread.setDaemon(true);
            return thread;
        });
    }

    /**
     * Opens the SQLite connection, acquires exclusive DB ownership, configures PRAGMAs, and applies
     * pending schema migrations. Cleans up any partially opened handle or ownership on any failure
     * (including {@link RuntimeException} and {@link Error}) unless the connection remains unclosed.
     *
     * @throws SQLException if ownership conflict, driver loading, connection, or migration fails
     */
    public void initialize() throws SQLException {
        connectionLock.lock();
        try {
            if (shuttingDown) {
                throw new SQLException("DatabaseManager has already been shut down");
            }
            if (initialized && connection != null && !connection.isClosed()) {
                return;
            }
            if (fileBacked && databaseFile != null) {
                if (databaseFile.isDirectory()) {
                    throw new SQLException("Database path points to a directory: " + databaseFile.getAbsolutePath());
                }
                File parent = databaseFile.getParentFile();
                if (parent != null && !parent.exists() && !parent.mkdirs()) {
                    throw new SQLException("Failed to create database directory: " + parent.getAbsolutePath());
                }
                acquireOwnershipLocked();
            }

            Connection opened = null;
            try {
                opened = openSqliteConnection();
                configurePragmas(opened);
                try (var check=opened.createStatement(); var r=check.executeQuery("""
                        SELECT EXISTS(SELECT 1 FROM sqlite_master WHERE name='schema_migrations'),
                               EXISTS(SELECT 1 FROM sqlite_master WHERE name IN ('character_generations','active_characters','reset_holds'))
                        """)) {
                    if (r.next()) {
                        boolean v4 = r.getBoolean(2);
                        boolean marked = false;
                        if (r.getBoolean(1)) {
                            try (var q=opened.createStatement(); var m=q.executeQuery(
                                    "SELECT description FROM schema_migrations WHERE version=4")) {
                                marked = m.next();
                                if (marked && !new V4CharacterIdentityMigration().getDescription().equals(m.getString(1)))
                                    throw new SQLException("V4 marker mismatch");
                            }
                        }
                        if (v4!=marked || (v4 && !identities))
                            throw new SQLException("Cannot open generation schema with missing marker or legacy writer");
                    }
                }
                if (identities) {
                    try (var stmt = opened.createStatement();
                         var rs = stmt.executeQuery("SELECT name FROM sqlite_master WHERE name='schema_migrations'")) {
                        if (rs.next()) {
                            try (var check = opened.createStatement();
                                 var versions = check.executeQuery("SELECT version FROM schema_migrations ORDER BY version")) {
                                int next = 1;
                                while (versions.next()) {
                                    if (versions.getInt(1) != next++ || next > 5)
                                        throw new SQLException("Unsupported migration history");
                                }
                            }
                        }
                    }
                }
                migrationRunner.runPendingMigrations(opened);
                if (identities) {
                    V4CharacterIdentityMigration.verify(opened);
                    GenerationFence.install(opened);
                    generations.clear();
                    try (var stmt=opened.createStatement(); var r=stmt.executeQuery(
                            "SELECT g.uuid,CASE WHEN p.uuid IS NULL THEN -generation_id ELSE generation_id END " +
                            "FROM character_generations g LEFT JOIN players p ON p.uuid=g.uuid")) {
                        while (r.next()) generations.put(UUID.fromString(r.getString(1)), r.getLong(2));
                    }
                }
                connection = opened;
                initialized = true;
                closeRequested = false;
                closeFailed = false;
                connectionClosed = false;
                ACTIVE_CONNECTIONS_IN_CLASSLOADER.incrementAndGet();
                countedInClassLoader = true;
            } catch (Throwable ex) {
                initialized = false;
                if (opened != null) {
                    try {
                        if (!opened.isClosed()) {
                            connectionCloseAction.close(opened);
                        }
                    } catch (Throwable closeEx) {
                        ex.addSuppressed(closeEx);
                        if (logger != null) {
                            logger.log(Level.SEVERE, "Failed to close partially initialized SQLite connection", closeEx);
                        }
                    }
                }
                boolean closedOrUnopened = opened == null || isConnectionActuallyClosed(opened);
                if (closedOrUnopened) {
                    connection = null;
                    try {
                        releaseFileLockOnlyLocked();
                        releaseJvmOwnershipOnlyLocked();
                    } catch (Throwable lockEx) {
                        ex.addSuppressed(lockEx);
                        if (logger != null) {
                            logger.log(Level.SEVERE, "Failed to release DB file lock after initialize failure", lockEx);
                        }
                    }
                } else {
                    // Fail-closed: keep open reference & retain JVM/OS ownership so a 2nd manager cannot race.
                    connection = opened;
                    closeFailed = true;
                    if (logger != null) {
                        logger.severe("SQLite connection remained open after failed initialize(); retaining DB ownership fail-closed.");
                    }
                }

                if (ex instanceof SQLException sqlEx) {
                    throw sqlEx;
                }
                if (ex instanceof RuntimeException rte) {
                    throw rte;
                }
                if (ex instanceof Error err) {
                    throw err;
                }
                throw new SQLException("Unexpected failure during SQLite initialization", ex);
            }
        } finally {
            connectionLock.unlock();
        }
    }

    /**
     * Executes a database query/mutation asynchronously on the dedicated DB worker thread.
     *
     * @param work SQL operation receiving an open {@link Connection}
     * @param <T>  result type
     * @return future completing with the operation result, or failed future if shutting down
     */
    public <T> CompletableFuture<T> supplyAsync(SqlFunction<Connection, T> work) {
        Objects.requireNonNull(work, "work must not be null");
        if (shuttingDown || dbExecutor.isShutdown()) {
            return CompletableFuture.failedFuture(new IllegalStateException("DatabaseManager is shutting down"));
        }
        DatabaseTask<T> task = new DatabaseTask<>(work);
        try {
            dbExecutor.execute(task);
            return task.result;
        } catch (RejectedExecutionException ex) {
            return CompletableFuture.failedFuture(new IllegalStateException("DatabaseManager is shutting down", ex));
        }
    }

    private final class DatabaseTask<T> implements Runnable {
        private final SqlFunction<Connection, T> work;
        private final CompletableFuture<T> result = new CompletableFuture<>();

        DatabaseTask(SqlFunction<Connection, T> work) {
            this.work = work;
        }

        @Override
        public void run() {
            if (result.isDone()) return;
            try {
                result.complete(executeWithConnection(work));
            } catch (Throwable ex) {
                if (ex instanceof SQLException && logger != null) logger.log(Level.SEVERE, "Async SQLite operation failed", ex);
                result.completeExceptionally(ex);
            }
        }
    }

    private void forceStopWorker() {
        for (Runnable queued : dbExecutor.shutdownNow()) {
            DatabaseTask<?> task = (DatabaseTask<?>) queued;
            // A dependent completion can itself wait for shutdown. Keep it off the coordinator.
            CompletableFuture.runAsync(() -> task.result.completeExceptionally(
                    new IllegalStateException("DatabaseManager is shutting down")));
        }
    }

    /**
     * Executes a void database operation asynchronously on the dedicated DB worker thread.
     *
     * @param work SQL operation receiving an open {@link Connection}
     * @return future completing when done
     */
    public CompletableFuture<Void> runAsync(SqlConsumer<Connection> work) {
        Objects.requireNonNull(work, "work must not be null");
        return supplyAsync(conn -> {
            work.accept(conn);
            return null;
        });
    }

    /**
     * Executes a database operation synchronously under the connection lock.
     * Intended only for plugin shutdown flushing and test verification.
     *
     * @param work SQL operation receiving an open {@link Connection}
     * @param <T>  result type
     * @return operation result
     * @throws SQLException if the operation fails
     */
    <T> T executeSync(SqlFunction<Connection, T> work) throws SQLException {
        Objects.requireNonNull(work, "work must not be null");
        return executeWithConnection(work);
    }

    /**
     * Executes a synchronous database operation waiting at most {@code timeoutMillis} to acquire
     * {@link #connectionLock}. Prevents server shutdown flushes from hanging Paper's main thread if a
     * worker thread is stuck inside a native SQLite call.
     */
    public <T> T executeSyncWithTimeout(SqlFunction<Connection, T> work, long timeoutMillis) throws SQLException {
        Objects.requireNonNull(work, "work must not be null");
        long waitMs = Math.max(1L, timeoutMillis);
        this.lastSyncTimeoutMillisForTest = waitMs;
        if (shuttingDown && workerTimedOutDuringShutdown
                && connectionLock.isLocked() && !connectionLock.isHeldByCurrentThread()) {
            throw new SQLException(
                    "SQLite connection lock is still held by a timed-out worker thread during shutdown");
        }
        boolean acquired;
        try {
            acquired = connectionLock.tryLock(waitMs, TimeUnit.MILLISECONDS);
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
            throw new SQLException("Interrupted while waiting for SQLite connection lock", ex);
        }
        if (!acquired) {
            throw new SQLException("Timed out waiting for SQLite connection lock after " + waitMs + "ms");
        }
        try {
            if (!initialized || closeRequested || connection == null || connection.isClosed()) {
                throw new SQLException("DatabaseManager is not initialized or connection is closed");
            }
            if (resetUncertain) throw new SQLException("Unresolved reset. Writes frozen for reconciliation");
            return work.apply(connection);
        } finally {
            connectionLock.unlock();
        }
    }

    /**
     * Returns the current applied schema version in {@code schema_migrations}.
     *
     * @return schema version number
     * @throws SQLException if query fails
     */
    public int getAppliedSchemaVersion() throws SQLException {
        return executeWithConnection(migrationRunner::getCurrentVersion);
    }

    /**
     * Drains all already-queued async tasks on {@code ashen-db-worker}, runs an optional bounded
     * pre-close flush while SQLite is open, and closes SQLite safely without blocking indefinitely.
     */
    public ShutdownResult shutdownWithFlush(BooleanSupplier preCloseFlush) {
        return shutdownWithFlush(
                preCloseFlush,
                DEFAULT_WORKER_DRAIN_TIMEOUT_MS,
                DEFAULT_FORCE_DRAIN_TIMEOUT_MS,
                DEFAULT_LOCK_TIMEOUT_MS
        );
    }

    public ShutdownResult shutdownWithFlush(
            BooleanSupplier preCloseFlush,
            long workerDrainTimeoutMs,
            long forceDrainTimeoutMs,
            long lockTimeoutMs
    ) {
        return shutdownWithRecoveryFlush(() -> preCloseFlush == null || preCloseFlush.getAsBoolean()
                ? FlushResult.persisted() : FlushResult.failed(false), workerDrainTimeoutMs, forceDrainTimeoutMs, lockTimeoutMs);
    }

    public ShutdownResult shutdownWithRecoveryFlush(Supplier<FlushResult> preCloseFlush,
                                                    long workerDrainTimeoutMs, long forceDrainTimeoutMs, long lockTimeoutMs) {
        CompletableFuture<ShutdownResult> mine = new CompletableFuture<>();
        CompletableFuture<ShutdownResult> first = shutdownFlight.compareAndExchange(null, mine);
        if (first != null) {
            return first.join();
        }
        try {
            ShutdownResult result = coordinateShutdown(preCloseFlush, workerDrainTimeoutMs, forceDrainTimeoutMs, lockTimeoutMs);
            mine.complete(result);
            return result;
        } catch (RuntimeException | Error ex) {
            mine.completeExceptionally(ex);
            throw ex;
        }
    }

    private ShutdownResult coordinateShutdown(Supplier<FlushResult> preCloseFlush, long workerDrainTimeoutMs,
                                              long forceDrainTimeoutMs, long lockTimeoutMs) {
        shuttingDown = true;
        transitionTo(ShutdownState.QUIESCING);
        dbExecutor.shutdown();
        transitionTo(ShutdownState.DRAINING);

        long drainMs = Math.max(1L, workerDrainTimeoutMs);
        long forceMs = Math.max(1L, forceDrainTimeoutMs);
        long lockMs = Math.max(1L, lockTimeoutMs);
        this.activeShutdownLockTimeoutMs = lockMs;
        this.workerTimedOutDuringShutdown = false;

        boolean workerTerminatedCleanly = false;
        boolean interrupted = false;
        StringBuilder failures = new StringBuilder();

        try {
            if (dbExecutor.awaitTermination(drainMs, TimeUnit.MILLISECONDS)) {
                workerTerminatedCleanly = true;
            } else {
                if (logger != null) {
                    logger.warning("Timed out waiting " + drainMs
                            + "ms for pending async SQLite tasks; forcing worker stop.");
                }
                forceStopWorker();
                workerTerminatedCleanly = dbExecutor.awaitTermination(forceMs, TimeUnit.MILLISECONDS);
                if (!workerTerminatedCleanly) {
                    this.workerTimedOutDuringShutdown = true;
                    String msg = "ashen-db-worker did not terminate within forced timeout (" + forceMs + "ms)";
                    appendFailure(failures, msg);
                    if (logger != null) {
                        logger.severe(msg + ". SQLite lock may still be held.");
                    }
                }
            }
        } catch (InterruptedException ex) {
            interrupted = true;
            appendFailure(failures, "Interrupted while awaiting ashen-db-worker termination");
            forceStopWorker();
            try {
                workerTerminatedCleanly = dbExecutor.awaitTermination(forceMs, TimeUnit.MILLISECONDS);
                if (!workerTerminatedCleanly) {
                    this.workerTimedOutDuringShutdown = true;
                    appendFailure(failures, "ashen-db-worker did not terminate after interrupt");
                }
            } catch (InterruptedException inner) {
                ex.addSuppressed(inner);
                workerTerminatedCleanly = false;
                this.workerTimedOutDuringShutdown = true;
                appendFailure(failures, "Interrupted twice while awaiting worker shutdown");
            }
            if (logger != null) {
                logger.log(Level.SEVERE, "Interrupted while waiting for pending async SQLite tasks", ex);
            }
        }

        synchronized (workerExitGate) {
            // The worker may have terminated between the timed wait and this handoff.
            workerTerminatedCleanly |= dbExecutor.isTerminated();
            if (!workerTerminatedCleanly) {
                workerTimedOutDuringShutdown = true;
                initialized = false;
                transitionTo(ShutdownState.SHUTDOWN_INCOMPLETE);
                closeRequested = true;
            }
        }
        boolean closed = false;
        FlushResult flushed = FlushResult.failed(false);
        try {
            if (!workerTerminatedCleanly) {
                String message = "[DATA_RECOVERY_UNSAFE] Live database worker; skipping final persistence and retaining ownership for deferred close";
                appendFailure(failures, message);
                if (logger != null) logger.severe(message);
            } else {
                // Take the lock even for an empty flush: synchronous callers may still own it.
                boolean acquired = connectionLock.tryLock() || connectionLock.tryLock(lockMs, TimeUnit.MILLISECONDS);
                if (acquired) {
                    try {
                        transitionTo(ShutdownState.FINAL_PERSISTENCE);
                        flushed = flushWithScopedTimeout(preCloseFlush, failures);
                        transitionTo(ShutdownState.CLOSING);
                        closed = closeConnectionAndReleaseOwnershipLocked(failures);
                        transitionTo(closed ? ShutdownState.TERMINATED : ShutdownState.SHUTDOWN_INCOMPLETE);
                    } finally {
                        connectionLock.unlock();
                    }
                } else {
                    recordCloseLockFailure(failures);
                }
            }
        } catch (InterruptedException ex) {
            interrupted = true;
            recordCloseLockFailure(failures);
        } finally {
            interrupted |= Thread.currentThread().isInterrupted();
            if (interrupted) Thread.currentThread().interrupt();
        }
        return new ShutdownResult(workerTerminatedCleanly, interrupted, flushed.flushSucceeded(), closed, failures.toString(), flushed.recoveryExportSucceeded());
    }

    private void recordCloseLockFailure(StringBuilder failures) {
        String message = "Could not acquire SQLite connection lock for shutdown; retaining ownership";
        initialized = false;
        closeFailed = true;
        transitionTo(ShutdownState.SHUTDOWN_INCOMPLETE);
        appendFailure(failures, message);
        if (logger != null) logger.severe(message);
    }

    private FlushResult flushWithScopedTimeout(Supplier<FlushResult> flush, StringBuilder failures) {
        if (!initialized) return FlushResult.persisted();
        FlushResult result = FlushResult.failed(false);
        try {
            SQLiteConnection sqlite = connection.unwrap(SQLiteConnection.class);
            try {
                sqlite.setBusyTimeout(FINAL_BUSY_MS);
                result = Objects.requireNonNull(flush.get(), "Shutdown flush must return an outcome");
                if (!result.flushSucceeded()) appendFailure(failures, "Pre-close database flush failed or timed out");
            } finally {
                sqlite.setBusyTimeout(NORMAL_BUSY_MS);
            }
            return result;
        } catch (SQLException | RuntimeException ex) {
            appendFailure(failures, "Pre-close flush failed: " + ex);
            if (logger != null) logger.log(Level.SEVERE, "Error during pre-close database flush", ex);
            return FlushResult.failed(result.recoveryExportSucceeded());
        }
    }

    public ShutdownState getShutdownState() {
        return shutdownState;
    }

    public boolean isCloseFailed() {
        return closeFailed;
    }

    private void transitionTo(ShutdownState state) {
        shutdownState = state;
        if (logger != null) logger.fine("SQLite shutdown state " + state);
    }

    void setLockFileUnlinkForTest(LockFileUnlink unlink) {
        lockFileUnlink = Objects.requireNonNull(unlink);
    }

    /**
     * Gracefully drains pending async DB tasks and closes the SQLite connection.
     */
    public ShutdownResult shutdown() {
        return shutdownWithFlush(null);
    }

    public boolean isInitialized() {
        return initialized;
    }

    public boolean isShuttingDown() {
        return shuttingDown;
    }

    public long getShutdownLockTimeoutMillis() {
        return activeShutdownLockTimeoutMs;
    }

    public boolean isConnectionClosed() {
        return connectionClosed;
    }

    public boolean isOwnershipHeld() {
        return ownershipHeld;
    }

    public boolean isCloseRequested() {
        return closeRequested;
    }

    public long getLastSyncTimeoutMillisForTest() {
        return lastSyncTimeoutMillisForTest;
    }

    public void setAfterDeferredCloseHookForTest(Runnable hook) {
        this.afterDeferredCloseHookForTest = hook;
    }

    public void setConnectionCloseActionForTest(ConnectionCloseAction action) {
        this.connectionCloseAction = action != null ? action : Connection::close;
    }

    private void finishWorkerExit() {
        synchronized (workerExitGate) {
            // A completion handler can outlive the SQL call. If it crossed the drain
            // deadline, revisit the worker's connection-finally path before thread exit.
            if (!closeRequested) return;
        }
        try {
            executeWithConnection(null);
        } catch (SQLException ex) {
            throw new IllegalStateException("Unexpected SQL operation during worker exit", ex);
        }
    }

    private <T> T executeWithConnection(SqlFunction<Connection, T> work) throws SQLException {
        boolean deferred = false;
        connectionLock.lock();
        try {
            if (work == null) return null; // Final worker handoff; no additional SQL.
            if (!initialized || closeRequested || connection == null || connection.isClosed()) {
                throw new SQLException("DatabaseManager is not initialized or connection is closed");
            }
            if (resetUncertain) throw new SQLException("Unresolved reset. Writes frozen for reconciliation");
            return work.apply(connection);
        } finally {
            try {
                if (Thread.currentThread() == workerThread && closeRequested && !connectionClosed && !closeFailed) {
                    performDeferredCloseLocked();
                    deferred = true;
                }
            } finally {
                connectionLock.unlock();
            }
            Runnable hook = afterDeferredCloseHookForTest;
            if (deferred && hook != null) hook.run();
        }
    }

    private void performDeferredCloseLocked() {
        StringBuilder deferredFailures = new StringBuilder();
        boolean closedOk = closeConnectionAndReleaseOwnershipLocked(deferredFailures);
        if (closedOk) transitionTo(ShutdownState.TERMINATED);
        if (!closedOk && logger != null) {
            logger.severe("Deferred SQLite connection close failed after worker exit: " + deferredFailures);
        }
    }

    private boolean closeConnectionAndReleaseOwnershipLocked(StringBuilder failures) {
        this.initialized = false;
        if (connection == null) {
            if (closeFailed) {
                appendFailure(failures, "Previous SQLite connection close failed; ownership remains held");
                return false;
            }
            this.closeRequested = false;
            return releaseOwnershipAfterClose(failures);
        }

        Connection connToClose = this.connection;
        boolean closeOk = true;
        try {
            if (!connToClose.isClosed()) {
                connectionCloseAction.close(connToClose);
            }
            if (!isConnectionActuallyClosed(connToClose)) {
                closeOk = false;
                appendFailure(failures, "SQLite connection remained open after close attempt");
            }
        } catch (SQLException | RuntimeException ex) {
            closeOk = false;
            appendFailure(failures, "Failed to close SQLite connection: " + ex.getMessage());
            if (logger != null) {
                logger.log(Level.SEVERE, "Failed to close SQLite connection cleanly", ex);
            }
        }

        if (closeOk) {
            this.connection = null;
            this.connectionClosed = true;
            this.closeRequested = false;
            this.closeFailed = false;
            boolean released = releaseOwnershipAfterClose(failures);
            if (countedInClassLoader) {
                countedInClassLoader = false;
                onClassLoaderConnectionClosed();
            }
            return released;
        }

        this.closeFailed = true;
        this.closeRequested = false;
        // A throwing close is ambiguous even if a subsequent probe reports closed.
        if (logger != null) logger.severe("SQLite close failed; retaining JVM and OS ownership");
        return false;
    }

    private Connection openSqliteConnection() throws SQLException {
        Class<?> driverClass;
        try {
            driverClass = Class.forName("org.sqlite.JDBC");
        } catch (ClassNotFoundException ex) {
            throw new SQLException("SQLite JDBC driver not found on classpath", ex);
        }

        if (jdbcUrl.startsWith("jdbc:sqlite:")) {
            try {
                Driver driver = (Driver) driverClass.getDeclaredConstructor().newInstance();
                SQLiteConfig config = new SQLiteConfig();
                config.setBusyTimeout(NORMAL_BUSY_MS);
                Connection opened = driver.connect(jdbcUrl, config.toProperties());
                if (opened == null) {
                    throw new SQLException("SQLite JDBC driver returned null connection for " + jdbcUrl);
                }
                return opened;
            } catch (InstantiationException | IllegalAccessException | InvocationTargetException
                     | NoSuchMethodException ex) {
                throw new SQLException("Failed to instantiate SQLite JDBC driver", ex);
            }
        }
        return DriverManager.getConnection(jdbcUrl);
    }

    private void acquireOwnershipLocked() throws SQLException {
        if (ownershipKey == null || ownershipHeld) {
            return;
        }
        ConcurrentHashMap<String, String> registry = getJvmOwnerRegistry();
        String existingOwner = registry.putIfAbsent(ownershipKey, ownerToken);
        if (existingOwner != null && !ownerToken.equals(existingOwner)) {
            throw new SQLException(
                    "Database file is already owned by another active DatabaseManager instance: " + ownershipKey);
        }

        Path lockPath = Path.of(databaseFile.getAbsolutePath() + ".lock");
        FileChannel channel = null;
        FileLock lock = null;
        try {
            channel = FileChannel.open(lockPath, StandardOpenOption.CREATE, StandardOpenOption.WRITE);
            lock = channel.tryLock();
            if (lock == null) {
                throw new SQLException("Could not acquire OS file lock for database: " + lockPath);
            }
            this.lockFileChannel = channel;
            this.osFileLock = lock;
            this.ownershipHeld = true;
        } catch (OverlappingFileLockException | IOException ex) {
            quietCloseLock(lock, channel);
            registry.remove(ownershipKey, ownerToken);
            throw new SQLException("Database file is already locked by another owner: " + lockPath, ex);
        } catch (SQLException ex) {
            quietCloseLock(lock, channel);
            registry.remove(ownershipKey, ownerToken);
            throw ex;
        } catch (Throwable ex) {
            quietCloseLock(lock, channel);
            registry.remove(ownershipKey, ownerToken);
            throw ex;
        }
    }

    private boolean releaseOwnershipAfterClose(StringBuilder failures) {
        try {
            releaseFileLockOnlyLocked();
            releaseJvmOwnershipOnlyLocked();
            return true;
        } catch (IOException ex) {
            closeFailed = true;
            appendFailure(failures, "OS lock release failed: " + ex);
            if (logger != null) logger.log(Level.SEVERE, "OS lock release failed; retaining JVM ownership", ex);
            return false;
        }
    }

    private void releaseFileLockOnlyLocked() throws IOException {
        if (osFileLock == null && lockFileChannel == null) return;
        try (FileChannel channel = lockFileChannel) {
            if (osFileLock != null) osFileLock.release();
        }
        osFileLock = null;
        lockFileChannel = null;
        try {
            lockFileUnlink.delete(Path.of(databaseFile.getAbsolutePath() + ".lock"));
        } catch (IOException ex) {
            if (logger != null) logger.log(Level.FINE, "Released SQLite lock; lock file remains on disk", ex);
        }
    }

    private void releaseJvmOwnershipOnlyLocked() {
        if (ownershipKey != null) {
            getJvmOwnerRegistry().remove(ownershipKey, ownerToken);
        }
        ownershipHeld = false;
    }

    private static void quietCloseLock(FileLock lock, FileChannel channel) {
        if (lock != null) {
            try {
                lock.release();
            } catch (IOException ignored) {
            }
        }
        if (channel != null) {
            try {
                channel.close();
            } catch (IOException ignored) {
            }
        }
    }

    private static boolean isConnectionActuallyClosed(Connection conn) {
        try {
            return conn.isClosed();
        } catch (SQLException ex) {
            return false;
        }
    }

    private void onClassLoaderConnectionClosed() {
        int remaining = ACTIVE_CONNECTIONS_IN_CLASSLOADER.updateAndGet(cur -> Math.max(0, cur - 1));
        if (remaining == 0) {
            deregisterOwnedSqliteDrivers();
        }
    }

    private void deregisterOwnedSqliteDrivers() {
        ClassLoader myLoader = DatabaseManager.class.getClassLoader();
        try {
            Enumeration<Driver> drivers = DriverManager.getDrivers();
            while (drivers.hasMoreElements()) {
                Driver driver = drivers.nextElement();
                if ("org.sqlite.JDBC".equals(driver.getClass().getName())
                        && driver.getClass().getClassLoader() == myLoader) {
                    DriverManager.deregisterDriver(driver);
                }
            }
        } catch (SQLException ex) {
            if (logger != null) {
                logger.log(Level.WARNING, "Failed to deregister SQLite JDBC driver on shutdown", ex);
            }
        }
    }

    @SuppressWarnings("unchecked")
    private static ConcurrentHashMap<String, String> getJvmOwnerRegistry() {
        Properties props = System.getProperties();
        Object existing = props.get(JVM_OWNER_REGISTRY_PROP);
        if (existing instanceof ConcurrentHashMap<?, ?> map) {
            return (ConcurrentHashMap<String, String>) map;
        }
        synchronized (props) {
            Object again = props.get(JVM_OWNER_REGISTRY_PROP);
            if (again instanceof ConcurrentHashMap<?, ?> map) {
                return (ConcurrentHashMap<String, String>) map;
            }
            ConcurrentHashMap<String, String> created = new ConcurrentHashMap<>();
            props.put(JVM_OWNER_REGISTRY_PROP, created);
            return created;
        }
    }

    private static String resolveOwnershipKey(File databaseFile, boolean fileBacked) {
        if (!fileBacked || databaseFile == null) {
            return null;
        }
        String canonical;
        try {
            canonical = databaseFile.getCanonicalPath();
        } catch (IOException ex) {
            canonical = databaseFile.getAbsolutePath();
        }
        if (File.separatorChar == '\\') {
            return canonical.toLowerCase(Locale.ROOT);
        }
        return canonical;
    }

    private static void appendFailure(StringBuilder sb, String message) {
        if (message == null || message.isBlank()) {
            return;
        }
        if (sb.length() > 0) {
            sb.append("; ");
        }
        sb.append(message);
    }

    private void configurePragmas(Connection conn) throws SQLException {
        try (Statement stmt = conn.createStatement()) {
            stmt.execute("PRAGMA foreign_keys = ON");
            if (fileBacked) {
                stmt.execute("PRAGMA journal_mode = WAL");
                stmt.execute("PRAGMA synchronous = NORMAL");
            }
        }
    }
}

package com.ashenrealms.rpg.resources;

import java.io.File;
import java.io.IOException;
import java.lang.ref.WeakReference;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.channels.FileLock;
import java.nio.channels.OverlappingFileLockException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import java.util.regex.Pattern;
import java.util.Locale;
import java.util.Objects;
import java.util.Properties;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.locks.ReentrantLock;
import java.util.logging.Level;
import java.util.logging.Logger;
import java.util.zip.CRC32;

/**
 * Bounded append-only recovery and dead-letter writer for resource snapshots that could not be
 * persisted to SQLite after max retries or during server shutdown failure (FIX C1 & D1).
 *
 * <p>Guarantees:
 * <ul>
 *     <li>Strict byte-cap enforcement ({@code currentSize + recordBytes <= maxFileBytes})</li>
 *     <li>JVM-wide per-canonical-path {@link ReentrantLock} (weak-referenced, zero plugin classloader retention)
 *         plus OS-level {@link FileLock} synchronization across concurrent instances/processes</li>
 *     <li>CRC32 integrity verification per record and {@link FileChannel#force(boolean)} durability</li>
 *     <li>Fail-closed poisoned state if append and truncate rollback both fail, never overwriting valid history
 *         and never returning {@code true} so callers preserve snapshots in memory</li>
 * </ul>
 */
public final class ResourceRecoveryLog {

    @FunctionalInterface
    public interface WriteActionForTest {
        void writeAndForce(FileChannel channel, long currentSize, byte[] encoded) throws IOException;
    }

    @FunctionalInterface
    public interface TruncateActionForTest {
        void truncate(FileChannel channel, long targetSize) throws IOException;
    }

    @FunctionalInterface
    public interface TryLockActionForTest {
        FileLock tryLock(FileChannel channel) throws IOException;
    }

    public static final long DEFAULT_MAX_FILE_BYTES = 5L * 1024L * 1024L;
    public static final int MAX_REASON_LENGTH = 512;
    public static final int MAX_SOURCE_LENGTH = 64;

    private static final String JVM_PATH_LOCKS_PROP = "com.ashenrealms.rpg.recovery.pathLocks";
    private static final String JVM_POISONED_PATHS_PROP = "com.ashenrealms.rpg.recovery.poisonedPaths";

    private final Path recoveryFile;
    private final String canonicalPathKey;
    private final long maxFileBytes;
    private final Logger logger;
    private final ReentrantLock pathLock;
    private volatile boolean sizeCapWarned;
    private volatile Runnable beforeWriteHookForTest;
    private volatile WriteActionForTest writeActionForTest = ResourceRecoveryLog::defaultWriteAndForce;
    private volatile TruncateActionForTest truncateActionForTest = (channel, targetSize) -> {
        channel.truncate(targetSize);
        channel.force(true);
    };
    private volatile TryLockActionForTest tryLockActionForTest = FileChannel::tryLock;

    public ResourceRecoveryLog(Path recoveryFile, Logger logger) {
        this(recoveryFile, DEFAULT_MAX_FILE_BYTES, logger);
    }

    public ResourceRecoveryLog(Path recoveryFile, long maxFileBytes, Logger logger) {
        this.recoveryFile = recoveryFile;
        this.canonicalPathKey = resolveCanonicalKey(recoveryFile);
        this.maxFileBytes = Math.max(1L, maxFileBytes);
        this.logger = logger;
        this.pathLock = acquirePathLock(this.canonicalPathKey);
    }

    /**
     * Records an unpersisted resource snapshot durably with CRC32 integrity and {@code force(true)}.
     * Never throws; returns {@code true} only if the complete record was flushed cleanly to disk
     * without exceeding {@link #maxFileBytes} and without prior/active poisoning.
     */
    public boolean recordFailure(
            String source,
            StoredResources stored,
            long version,
            int attempts,
            long firstFailedAtMillis,
            String reason
    ) {
        Objects.requireNonNull(stored, "stored must not be null");
        String safeSource = sanitizeField(source != null ? source : "UNKNOWN", MAX_SOURCE_LENGTH);
        String safeReason = sanitizeField(reason != null ? reason : "Unknown failure", MAX_REASON_LENGTH);
        long recordedAt = Instant.now().toEpochMilli();

        String payload = String.format(
                Locale.ROOT,
                "recordedAt=%d source=%s uuid=%s hp=%s mp=%s sta=%s poise=%s version=%d updatedAt=%d attempts=%d firstFailedAt=%d reason=%s",
                recordedAt,
                safeSource,
                stored.uuid(),
                stored.currentHp(),
                stored.currentMp(),
                stored.currentSta(),
                stored.currentPoise(),
                version,
                stored.updatedAt(),
                attempts,
                firstFailedAtMillis,
                safeReason
        );
        if (stored.generation()>0)
            payload = payload.replaceFirst(" attempts=", " identity_v1="+stored.generation()+" attempts=");
        String line = payload + " crc32=" + computeCrc32Hex(payload) + "\n";
        byte[] encoded = line.getBytes(StandardCharsets.UTF_8);

        if (logger != null) {
            logger.severe("[ResourceRecovery] " + line.trim());
        }

        if (recoveryFile == null) {
            return false;
        }

        Runnable hook = beforeWriteHookForTest;
        if (hook != null) {
            hook.run();
        }

        pathLock.lock();
        try {
            if (isPoisoned()) {
                if (logger != null) {
                    logger.severe("[ResourceRecovery] Refusing append because recovery file is POISONED ("
                            + getPoisonReason() + ") at " + recoveryFile.toAbsolutePath()
                            + ". Retaining snapshot in memory.");
                }
                return false;
            }

            try {
                Path parent = recoveryFile.getParent();
                if (parent != null && !Files.exists(parent)) {
                    Files.createDirectories(parent);
                }
                if (encoded.length > maxFileBytes) {
                    warnCapReached(0L, encoded.length);
                    return false;
                }
                try (FileChannel channel = FileChannel.open(
                        recoveryFile, StandardOpenOption.CREATE, StandardOpenOption.WRITE)) {
                    FileLock osLock = null;
                    try {
                        try {
                            osLock = tryLockActionForTest.tryLock(channel);
                        } catch (OverlappingFileLockException ex) {
                            if (logger != null) {
                                logger.log(Level.SEVERE, "[ResourceRecovery] Overlapping OS file lock on "
                                        + recoveryFile.toAbsolutePath() + "; refusing write fail-closed.", ex);
                            }
                            return false;
                        }
                        if (osLock == null) {
                            if (logger != null) {
                                logger.severe("[ResourceRecovery] Could not acquire OS file lock on "
                                        + recoveryFile.toAbsolutePath() + "; refusing write fail-closed.");
                            }
                            return false;
                        }

                        long currentSize = channel.size();
                        if (currentSize + encoded.length > maxFileBytes) {
                            warnCapReached(currentSize, encoded.length);
                            return false;
                        }
                        // Reset cap warning once the file has room again (e.g. after manual archival/cleanup).
                        sizeCapWarned = false;

                        try {
                            writeActionForTest.writeAndForce(channel, currentSize, encoded);
                            return true;
                        } catch (IOException | RuntimeException writeEx) {
                            try {
                                truncateActionForTest.truncate(channel, currentSize);
                                if (logger != null) {
                                    logger.log(Level.SEVERE, "[ResourceRecovery] Append failed at "
                                            + recoveryFile.toAbsolutePath() + "; cleanly rolled back file size to "
                                            + currentSize + " bytes (snapshot retained in memory).", writeEx);
                                }
                            } catch (IOException | RuntimeException rollbackEx) {
                                writeEx.addSuppressed(rollbackEx);
                                String details = "appendError=[" + safeErr(writeEx)
                                        + "], rollbackError=[" + safeErr(rollbackEx)
                                        + "], priorSize=" + currentSize;
                                markPoisoned(details);
                                if (logger != null) {
                                    logger.log(Level.SEVERE, "[ResourceRecovery] CRITICAL: Recovery log entered POISONED "
                                            + "fail-closed state after append + rollback failure (" + details
                                            + ") at " + recoveryFile.toAbsolutePath()
                                            + ". Valid records prior to offset " + currentSize
                                            + " were NOT deleted; rejecting all future appends until verified/repaired.",
                                            writeEx);
                                }
                            }
                            return false;
                        }
                    } finally {
                        if (osLock != null) {
                            try {
                                osLock.release();
                            } catch (IOException ignored) {
                            }
                        }
                    }
                }
            } catch (IOException ex) {
                if (logger != null) {
                    logger.log(Level.SEVERE, "[ResourceRecovery] Failed durable open/lock of recovery file "
                            + recoveryFile.toAbsolutePath() + "; caller must retain in-memory snapshot.", ex);
                }
                return false;
            }
        } finally {
            pathLock.unlock();
        }
    }

    /**
     * Standard durable write + {@link FileChannel#force(boolean)} implementation exposed for deterministic tests.
     */
    public static void defaultWriteAndForce(FileChannel channel, long currentSize, byte[] encoded) throws IOException {
        channel.position(currentSize);
        ByteBuffer buf = ByteBuffer.wrap(encoded);
        int totalWritten = 0;
        while (buf.hasRemaining()) {
            int written = channel.write(buf);
            if (written <= 0) {
                throw new IOException("Zero-byte write while appending recovery record");
            }
            totalWritten += written;
        }
        if (totalWritten != encoded.length) {
            throw new IOException("Incomplete recovery write: wrote "
                    + totalWritten + " of " + encoded.length + " bytes");
        }
        channel.force(true);
    }

    /**
     * Explicit non-destructive recovery verification: clears poisoned state ONLY if the file does not
     * exist, is empty, or ends with a newline and every line passes {@link #verifyRecordLine(String)}.
     * Never deletes or truncates existing records.
     */
    public boolean verifyAndClearPoisonIfFileIntact() {
        if (canonicalPathKey == null || recoveryFile == null) {
            return false;
        }
        pathLock.lock();
        try {
            if (!Files.exists(recoveryFile)) {
                getPoisonedPathsRegistry().remove(canonicalPathKey);
                return true;
            }
            long size = Files.size(recoveryFile);
            if (size == 0L) {
                getPoisonedPathsRegistry().remove(canonicalPathKey);
                return true;
            }
            byte[] allBytes = Files.readAllBytes(recoveryFile);
            if (allBytes.length == 0 || allBytes[allBytes.length - 1] != '\n') {
                return false;
            }
            List<String> lines = Files.readAllLines(recoveryFile, StandardCharsets.UTF_8);
            for (String line : lines) {
                if (!verifyRecordLine(line)) {
                    return false;
                }
            }
            getPoisonedPathsRegistry().remove(canonicalPathKey);
            return true;
        } catch (IOException ex) {
            if (logger != null) {
                logger.log(Level.SEVERE, "[ResourceRecovery] Failed verifying recovery file integrity at "
                        + recoveryFile.toAbsolutePath(), ex);
            }
            return false;
        } finally {
            pathLock.unlock();
        }
    }

    /**
     * Validates a single recovery log line against its trailing {@code crc32=<hex>} checksum so
     * truncated or corrupted lines can be reliably detected during inspection or replay.
     */
    public static boolean verifyRecordLine(String line) {
        if (line == null || line.isBlank()) {
            return false;
        }
        String trimmed = line.replaceAll("[\\r\\n]+$", "");
        int markerIdx = trimmed.lastIndexOf(" crc32=");
        if (markerIdx <= 0) {
            return false;
        }
        String payload = trimmed.substring(0, markerIdx);
        String actualCrc = trimmed.substring(markerIdx + " crc32=".length());
        return computeCrc32Hex(payload).equalsIgnoreCase(actualCrc);
    }

    private static final Pattern SHUTDOWN_RECORD = Pattern.compile(
            "recordedAt=-?\\d+ source=SHUTDOWN_FAILURE uuid=(\\S+) hp=(\\S+) mp=(\\S+) sta=(\\S+) poise=(\\S+) "
                    + "version=\\d+ updatedAt=(-?\\d+)(?: identity_v1=(\\d+))? attempts=\\d+ firstFailedAt=-?\\d+ reason=.* crc32=[0-9a-fA-F]{8}");

    /** Snapshot the bounded append-only log under the same JVM and OS locks as the writer. */
    List<StoredResources> shutdownSnapshots() throws IOException {
        pathLock.lock();
        try {
            if (isPoisoned()) throw new IOException("Poisoned resource recovery log");
            if (recoveryFile == null || Files.notExists(recoveryFile)) return List.of();
            try (var channel = FileChannel.open(recoveryFile, StandardOpenOption.READ);
                 var lock = channel.tryLock(0, Long.MAX_VALUE, true)) {
                if (lock == null) throw new IOException("Resource recovery log is busy");
                long length = channel.size();
                if (length == 0) return List.of();
                if (length > Math.min(maxFileBytes, Integer.MAX_VALUE)) throw new IOException("Resource log exceeds limit");
                ByteBuffer bytes = ByteBuffer.allocate((int) length);
                while (bytes.hasRemaining()) {
                    if (channel.read(bytes) < 0) throw new IOException("Truncated resource log");
                }
                if (bytes.get(bytes.position() - 1) != '\n') throw new IOException("Incomplete resource recovery record");
                String contents = StandardCharsets.UTF_8.newDecoder().decode(bytes.flip()).toString();
                List<StoredResources> snapshots = new ArrayList<>();
                for (String line : contents.split("\n")) {
                    if (!verifyRecordLine(line)) throw new IOException("Invalid resource recovery CRC");
                    if (!line.matches("^recordedAt=-?\\d+ source=SHUTDOWN_FAILURE .*")) continue;
                    var m = SHUTDOWN_RECORD.matcher(line);
                    if (!m.matches()) throw new IOException("Malformed resource shutdown record");
                    StoredResources snapshot = new StoredResources(UUID.fromString(m.group(1)),
                            Double.parseDouble(m.group(2)), Double.parseDouble(m.group(3)),
                            Double.parseDouble(m.group(4)), Double.parseDouble(m.group(5)), Long.parseLong(m.group(6)),
                            m.group(7)==null ? 0 : Long.parseLong(m.group(7)));
                    for (ResourceType type : ResourceType.values()) {
                        if (!Double.isFinite(snapshot.get(type)) || snapshot.get(type) < 0)
                            throw new IOException("Invalid recovery resource amount");
                    }
                    snapshots.add(snapshot);
                }
                return snapshots;
            } catch (IllegalArgumentException | OverlappingFileLockException ex) {
                throw new IOException("Cannot read resource shutdown records", ex);
            }
        } finally {
            pathLock.unlock();
        }
    }

    public Path getRecoveryFile() {
        return recoveryFile;
    }

    public String getCanonicalPathKey() {
        return canonicalPathKey;
    }

    public long getMaxFileBytes() {
        return maxFileBytes;
    }

    public boolean isSizeCapWarned() {
        return sizeCapWarned;
    }

    public boolean isPoisoned() {
        return canonicalPathKey != null && getPoisonedPathsRegistry().containsKey(canonicalPathKey);
    }

    public String getPoisonReason() {
        return canonicalPathKey != null ? getPoisonedPathsRegistry().get(canonicalPathKey) : null;
    }

    public ReentrantLock getPathLockForTest() {
        return pathLock;
    }

    public void setBeforeWriteHookForTest(Runnable hook) {
        this.beforeWriteHookForTest = hook;
    }

    public void setWriteActionForTest(WriteActionForTest action) {
        this.writeActionForTest = action != null ? action : ResourceRecoveryLog::defaultWriteAndForce;
    }

    public void setTruncateActionForTest(TruncateActionForTest action) {
        this.truncateActionForTest = action != null ? action : (channel, targetSize) -> {
            channel.truncate(targetSize);
            channel.force(true);
        };
    }

    public void setTryLockActionForTest(TryLockActionForTest action) {
        this.tryLockActionForTest = action != null ? action : FileChannel::tryLock;
    }

    private void markPoisoned(String details) {
        if (canonicalPathKey != null) {
            getPoisonedPathsRegistry().put(canonicalPathKey, details != null ? details : "Poisoned");
        }
    }

    private void warnCapReached(long currentSize, int nextRecordBytes) {
        if (!sizeCapWarned && logger != null) {
            sizeCapWarned = true;
            logger.severe("[ResourceRecovery] Recovery log at cap ("
                    + currentSize + " + " + nextRecordBytes + " > " + maxFileBytes
                    + " bytes); rejecting append at " + recoveryFile.toAbsolutePath()
                    + ". In-memory snapshots will be retained.");
        } else {
            sizeCapWarned = true;
        }
    }

    private static ReentrantLock acquirePathLock(String canonicalKey) {
        if (canonicalKey == null) {
            return new ReentrantLock();
        }
        ConcurrentHashMap<String, WeakReference<ReentrantLock>> registry = getPathLocksRegistry();
        // Prune any GC'd lock references opportunistically to keep the JVM registry bounded.
        registry.entrySet().removeIf(entry -> entry.getValue().get() == null);
        while (true) {
            WeakReference<ReentrantLock> existingRef = registry.get(canonicalKey);
            ReentrantLock existing = existingRef != null ? existingRef.get() : null;
            if (existing != null) {
                return existing;
            }
            ReentrantLock created = new ReentrantLock();
            WeakReference<ReentrantLock> createdRef = new WeakReference<>(created);
            if (existingRef == null) {
                if (registry.putIfAbsent(canonicalKey, createdRef) == null) {
                    return created;
                }
            } else {
                if (registry.replace(canonicalKey, existingRef, createdRef)) {
                    return created;
                }
            }
        }
    }

    @SuppressWarnings("unchecked")
    private static ConcurrentHashMap<String, WeakReference<ReentrantLock>> getPathLocksRegistry() {
        return getOrCreateJvmMap(JVM_PATH_LOCKS_PROP);
    }

    @SuppressWarnings("unchecked")
    private static ConcurrentHashMap<String, String> getPoisonedPathsRegistry() {
        return getOrCreateJvmMap(JVM_POISONED_PATHS_PROP);
    }

    @SuppressWarnings("unchecked")
    private static <K, V> ConcurrentHashMap<K, V> getOrCreateJvmMap(String propKey) {
        Properties props = System.getProperties();
        Object existing = props.get(propKey);
        if (existing instanceof ConcurrentHashMap<?, ?> map) {
            return (ConcurrentHashMap<K, V>) map;
        }
        synchronized (props) {
            Object again = props.get(propKey);
            if (again instanceof ConcurrentHashMap<?, ?> map) {
                return (ConcurrentHashMap<K, V>) map;
            }
            ConcurrentHashMap<K, V> created = new ConcurrentHashMap<>();
            props.put(propKey, created);
            return created;
        }
    }

    private static String resolveCanonicalKey(Path path) {
        if (path == null) {
            return null;
        }
        Path normalized = path.toAbsolutePath().normalize();
        Path resolved = normalized;
        Path existing = normalized;
        while (existing != null && !Files.exists(existing)) {
            existing = existing.getParent();
        }
        if (existing != null) {
            try {
                Path realAncestor = existing.toRealPath();
                if (existing.equals(normalized)) {
                    resolved = realAncestor;
                } else {
                    resolved = realAncestor.resolve(existing.relativize(normalized)).normalize();
                }
            } catch (IOException ignored) {
                resolved = normalized;
            }
        }
        String raw = resolved.toString();
        return File.separatorChar == '\\' ? raw.toLowerCase(Locale.ROOT) : raw;
    }

    private static String computeCrc32Hex(String payload) {
        CRC32 crc = new CRC32();
        byte[] bytes = payload.getBytes(StandardCharsets.UTF_8);
        crc.update(bytes, 0, bytes.length);
        return String.format(Locale.ROOT, "%08x", crc.getValue());
    }

    private static String safeErr(Throwable ex) {
        String msg = ex.getMessage();
        return msg != null && !msg.isBlank() ? ex.getClass().getSimpleName() + ": " + msg : ex.getClass().getSimpleName();
    }

    private static String sanitizeField(String raw, int maxLen) {
        String singleLine = raw.replace('\r', ' ').replace('\n', ' ').trim();
        if (singleLine.length() <= maxLen) {
            return singleLine;
        }
        if (maxLen <= 3) {
            return singleLine.substring(0, maxLen);
        }
        return singleLine.substring(0, maxLen - 3) + "...";
    }
}

package com.ashenrealms.rpg.character.recovery;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.database.CharacterRepository;
import java.io.IOException;
import java.nio.file.Path;
import java.sql.Connection;
import java.sql.SQLException;
import java.time.Clock;
import java.util.*;
import java.util.logging.Level;
import java.util.logging.Logger;

import static com.ashenrealms.rpg.character.recovery.RecoveryFormat.*;

public final class CharacterRecoveryLog {
    public record ExportResult(boolean recoveryExportSucceeded, UUID recoveryId) {}
    final CompactionStore store;
    private final Object lock;
    private final CharacterRepository repository = new CharacterRepository();

    public CharacterRecoveryLog(Path directory, Logger logger) throws IOException {
        this(new CompactionStore(directory, Log.CHARACTER, new RecoveryStorageOps(){}, Clock.systemUTC(),
                logger, UUID::randomUUID, AppliedRecoveryLedger.SESSION));
    }

    CharacterRecoveryLog(CompactionStore store) throws IOException {
        this.store = store;
        lock = AppliedRecoveryLedger.lock(store.main.getParent());
        synchronized (lock) { store.open(); store.initializeSequence(store.active().image()); }
    }

    public ExportResult export(CharacterData snapshot) {
        synchronized (lock) {
            UUID id = UUID.randomUUID();
            try {
                store.ensureWritable();
                long last = store.effectiveSequence(store.active().image());
                long sequence = Math.incrementExact(last);
                byte[] bytes = character(id, sequence, snapshot, store.clock.millis());
                store.io.write(store.main,bytes,true);
                return new ExportResult(true,id);
            } catch (IOException | ArithmeticException ex) {
                store.logger.log(Level.SEVERE,"[DATA_RECOVERY_UNSAFE] Character recovery export failed for " + snapshot.getUuid(),ex);
                return new ExportResult(false,null);
            }
        }
    }

    /** Discard only records whose committed ledger identity agrees with the source payload. */
    public void compactApplied(AppliedRecoveryLedger ledger) throws IOException {
        checkDirectory(ledger);
        synchronized (lock) {
            Map<UUID,Frame> applied = ledger.index(ledger.store.active().image());
            var source = store.active();
            require(!source.salvaged(), "Manual review required for a salvaged compaction source");
            List<Frame> keep = new ArrayList<>();
            for (Frame f : source.image().frames()) {
                Frame known = applied.get(f.id());
                if (known == null) keep.add(f);
                else if (!known.matches(f)) reject(f,"ledger mismatch during compaction");
            }
            store.compact(source.image(),keep);
        }
    }

    private void checkDirectory(AppliedRecoveryLedger ledger) throws IOException {
        require(store.main.getParent().equals(ledger.store.main.getParent()), "Recovery directory mismatch");
    }

    /** Called with a dedicated idle SQLite connection by the recovery coordinator. */
    public void replay(Connection connection, AppliedRecoveryLedger ledger) throws IOException, SQLException {
        checkDirectory(ledger);
        if (!connection.getAutoCommit()) throw new SQLException("Recovery requires an idle autocommit connection");
        synchronized (lock) {
            Map<UUID,Frame> applied = ledger.index(ledger.store.active().image());
            var read = store.active();
            var records = read.image().frames();
            store.effectiveSequence(read.image());
            if (records.isEmpty()) return;
            store.ensureWritable();
            Map<UUID,Frame> identities = new HashMap<>(applied);
            long lastWritten = Long.MIN_VALUE;
            record Owner(UUID uuid,long generation) {}
            Map<Owner,Long> lastUpdated = new HashMap<>();
            for (Frame f : records) {
                Frame known = identities.putIfAbsent(f.id(),f);
                if (known != null && !known.matches(f)) reject(f,"conflicting recovery_id");
                Owner owner = new Owner(f.character(), f.data().generation());
                long previous = lastUpdated.getOrDefault(owner, Long.MIN_VALUE);
                if (anomaly(f,lastWritten,previous)) reject(f,"clock anomaly");
                lastWritten = f.written();
                lastUpdated.put(owner,f.updated());
            }
            var held = new java.util.ArrayList<Frame>();
            for (Frame f : records) {
                if (applied.containsKey(f.id())) continue;
                if (com.ashenrealms.rpg.database.GenerationFence.enabled(connection) &&
                        (f.data().generation() <= 0 || f.data().generation() !=
                                com.ashenrealms.rpg.database.GenerationFence.state(connection,f.character()))) {
                    held.add(f);
                    continue;
                }
                ledger.store.ensureWritable();
                apply(connection,f);
                store.io.checkpoint("after-sqlite-commit");
                ledger.append(f);
                applied.put(f.id(),f);
                store.io.checkpoint("after-ledger-append");
            }
            // On middle-frame salvage the original remains forensic evidence until cleanup
            // can prove the source and backup. Ledger hits make a repeated scan idempotent.
            // An unbound frame must remain byte-for-byte intact. Rewriting the same held
            // frames would also leave a retained backup across same-JVM reopens on Windows.
            if (!read.salvaged() && held.isEmpty()) store.compact(read.image(),List.of());
        }
    }

    private boolean anomaly(Frame f, long lastWritten, long lastUpdated) {
        long now = store.clock.millis();
        long latest = Math.min(now,Long.MAX_VALUE - 300000) + 300000;
        return f.updated() > latest || f.written() > latest || f.updated() < f.data().getCreatedAt()
                || f.written() < f.updated() - 300000 || f.written() < lastWritten || f.updated() < lastUpdated;
    }

    private void reject(Frame f, String reason) throws IOException {
        store.quarantine.save(store.main,f.raw(),reason,null);
        throw new Invalid(reason + " for " + f.character());
    }

    private void apply(Connection c, Frame f) throws IOException, SQLException {
        var current = repository.findByUuid(c,f.character());
        if (current.isEmpty()) {
            if (com.ashenrealms.rpg.database.GenerationFence.enabled(c)) reject(f,"No active character");
            if (!repository.insert(c,f.data())) throw new SQLException("Concurrent SQLite insert for " + f.character());
            return;
        }
        c.setAutoCommit(false);
        try {
            CharacterData row = repository.findByUuid(c,f.character()).orElseThrow(() -> new SQLException("SQLite row disappeared"));
            if (com.ashenrealms.rpg.database.GenerationFence.enabled(c) &&
                    (row.generation()!=f.data().generation() || row.generation()<=0))
                reject(f,"Stale recovery generation");
            if (crc(payload(row)) != f.payloadCrc()) {
                if (row.getUpdatedAt() >= f.updated() || row.getCreatedAt() != f.data().getCreatedAt())
                    reject(f,"unprovable SQLite ordering or creation time");
                if (!repository.update(c,f.data())) throw new SQLException("Missing recovery update target");
            }
            c.commit();
        } catch (SQLException | IOException | RuntimeException ex) {
            try { c.rollback(); } catch (SQLException rollback) { ex.addSuppressed(rollback); throw ex; }
            c.setAutoCommit(true);
            throw ex;
        }
        c.setAutoCommit(true);
    }
}

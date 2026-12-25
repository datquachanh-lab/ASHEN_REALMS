package com.ashenrealms.rpg.character.recovery;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.file.*;
import java.time.Clock;
import java.util.*;
import java.util.function.Supplier;
import java.util.logging.Logger;

import static com.ashenrealms.rpg.character.recovery.RecoveryFormat.*;

final class CompactionStore {
    final Path main, staged, backup, copy, state, prev, temp;
    final Log log;
    final RecoveryStorageOps io;
    final Quarantine quarantine;
    final Clock clock;
    final Logger logger;
    private final Supplier<UUID> ids;
    private final Map<Path,UUID> retained;

    CompactionStore(Path directory, Log log, RecoveryStorageOps io, Clock clock, Logger logger,
                    Supplier<UUID> ids, Map<Path,UUID> retained) {
        this.log = log; this.io = io; this.clock = clock; this.logger = logger; this.ids = ids; this.retained = retained;
        main = directory.toAbsolutePath().normalize().resolve(log.file);
        staged = sibling(".new"); backup = sibling(".bak"); copy = sibling(".recover.tmp");
        state = sibling(".compact.state"); prev = sibling(".compact.state.prev"); temp = sibling(".compact.state.tmp");
        quarantine = new Quarantine(io, main, clock, logger);
    }

    Path sibling(String suffix) { return Path.of(main + suffix); }
    private boolean sync() { return io.syncDirectory(main.getParent()); }

    void open() throws IOException {
        Files.createDirectories(main.getParent());
        try {
            resolve();
            if (!io.exists(main)) {
                io.write(main, new Header(1, ZERO, clock.millis()).encode(log), false);
                sync();
            }
        } catch (IOException e) { logger.severe("Cannot open " + main + ": " + e); throw e; }
    }

    record Read(LogImage image, boolean salvaged) {}
    Read active() throws IOException {
        byte[] raw = io.read(main);
        boolean[] salvaged = {false};
        try {
            var image = LogImage.parse(log, raw, new LogImage.Damage() {
                public void middle(byte[] span, String reason) throws IOException {
                    salvaged[0] = true;
                    quarantine.save(main, span, reason, null);
                }
                public void tail(int length) throws IOException {
                    require(!io.exists(state), "partial tail during compaction");
                    logger.warning("Removing incomplete EOF tail from " + main);
                    io.truncate(main, length);
                }
            });
            if (salvaged[0]) logger.warning("Resumed after verified recovery-frame rescan: " + main);
            return new Read(image, salvaged[0]);
        } catch (Invalid ex) {
            if (!salvaged[0]) quarantine.save(main, raw, ex.getMessage(), null);
            throw ex;
        }
    }

    void ensureWritable() throws IOException {
        require(!io.exists(state) && !io.exists(prev) && !io.exists(temp) && !io.exists(staged)
                && !io.exists(backup) && !io.exists(copy), "Unresolved or retained compaction files at " + main);
    }

    void compact(LogImage source, List<Frame> keep) throws IOException {
        try {
            ensureWritable();
            require(Arrays.equals(source.raw(), io.read(main)), "source changed before compaction");
            long generation = source.header().generation();
            require(generation > 0 && generation < Long.MAX_VALUE, "generation overflow");
            long target = Math.addExact(generation, 1);
            Set<UUID> forbidden = quarantine.forbidden();
            forbidden.add(ZERO);
            forbidden.add(source.header().origin());
            UUID op = null;
            for (int trial = 0; trial < 3; trial++) {
                UUID candidate = ids.get();
                if (!forbidden.contains(candidate)) { op = candidate; break; }
            }
            require(op != null, "operation_id collision");
            if (log == Log.CHARACTER) saveSequence(effectiveSequence(source));
            var s = new State(op, source.header().origin(), 1, generation, source.frames().size(), crc(source.raw()), target, 0, 0);
            publish(s);
            var bytes = new ByteArrayOutputStream();
            bytes.writeBytes(new Header(target, op, clock.millis()).encode(log));
            for (var f : keep) bytes.writeBytes(f.raw());
            s = new State(op, s.sourceOrigin(), 2, generation, s.count(), s.checksum(), target, keep.size(), 0);
            bytes.writeBytes(s.footer(log));
            io.write(staged, bytes.toByteArray(), false);
            var newImage = LogImage.parse(log, io.read(staged), null);
            s = new State(op, s.sourceOrigin(), 2, generation, s.count(), s.checksum(), target, keep.size(), crc(bytes.toByteArray()));
            require(newImage.target(s), "staging verification failed");
            publish(s);
            io.write(backup, source.raw(), false);
            require(Arrays.equals(io.read(backup), source.raw()), "backup verification failed");
            publish(s.phase(3));
            promote(s);
        } catch (IOException ex) { logger.severe("Compaction halted: " + ex); throw ex; }
    }

    void initializeSequence(LogImage image) throws IOException {
        long last = effectiveSequence(image);
        if (!io.exists(sibling(".seq"))) {
            Path orphan = sibling(".seq.tmp");
            // Preserve an orphan stage until an independently derived marker validates.
            Path stage = io.exists(orphan) ? sibling(".seq.init.tmp") : orphan;
            saveSequence(last,stage);
            io.remove(orphan);
        }
    }

    long effectiveSequence(LogImage image) throws IOException {
        require(log == Log.CHARACTER, "sequence sidecar belongs to ARCR");
        long last = image.frames().isEmpty() ? 0 : image.frames().getLast().sequence();
        Path seq = sibling(".seq");
        if (!io.exists(seq)) return last;
        byte[] raw = io.read(seq);
        var b = ByteBuffer.wrap(raw);
        try {
            require(raw.length == 19 && b.getInt() == 0x41525351 && b.get() == 2, "ARSQ header");
            long high = b.getLong();
            require(high >= 0 && b.getInt() == crc(raw, 4, 9) && b.getShort() == COMMIT, "ARSQ integrity");
            io.remove(sibling(".seq.tmp"));
            return Math.max(high, last);
        } catch (Invalid ex) {
            quarantine.save(seq, raw, ex.getMessage(), null);
            throw ex;
        }
    }

    private void saveSequence(long high) throws IOException {
        saveSequence(high,sibling(".seq.tmp"));
    }

    private void saveSequence(long high, Path tmp) throws IOException {
        var b = ByteBuffer.allocate(19);
        b.putInt(0x41525351).put((byte) 2).putLong(high).putInt(crc(b.array(), 4, 9)).putShort(COMMIT);
        Path marker = sibling(".seq");
        io.write(tmp, b.array(), false);
        require(Arrays.equals(b.array(), io.read(tmp)), "ARSQ staging verification");
        io.move(tmp, marker, true);
        require(Arrays.equals(b.array(), io.read(marker)), "ARSQ publish verification");
        sync();
    }

    private State stateAt(Path p) throws IOException {
        if (!io.exists(p)) return null;
        byte[] raw = io.read(p);
        try { return State.read(log, raw); }
        catch (Invalid ex) { quarantine.save(p, raw, ex.getMessage(), null); return null; }
    }

    private void publish(State next) throws IOException {
        if (io.exists(state)) {
            byte[] source = io.read(state);
            try { State.read(log, source); }
            catch (Invalid ex) { quarantine.save(state, source, ex.getMessage(), next); throw ex; }
            io.write(prev, source, false);
            io.checkpoint("previous-forced");
            byte[] actual = io.read(prev);
            if (!Arrays.equals(source, actual)) {
                quarantine.save(prev, actual, "previous byte-copy mismatch", next);
                throw new Invalid("previous byte-copy mismatch");
            }
            State.read(log, actual);
        }
        writeState(next);
        io.checkpoint("phase-" + next.phase());
    }

    private void writeState(State s) throws IOException {
        byte[] expected = s.encode(log);
        io.write(temp, expected, false);
        require(s.equals(State.read(log, io.read(temp))), "staged state mismatch");
        io.move(temp, state, io.exists(prev) || !io.exists(state));
        require(s.equals(State.read(log, io.read(state))), "published state mismatch");
        sync();
    }

    private record FileImage(byte[] bytes, LogImage image) {
        boolean exists() { return bytes != null; }
        boolean valid() { return image != null; }
        boolean source(State s) { return valid() && image.source(s); }
        boolean target(State s) { return valid() && image.target(s); }

        boolean claimsTargetGeneration(Log log, State s) {
            if (bytes == null) return false;
            try { return Header.read(log,bytes).generation() == s.target(); }
            catch (Invalid badHeader) { return false; }
        }
    }

    private FileImage inspect(Path path) throws IOException {
        if (!io.exists(path)) return new FileImage(null, null);
        byte[] raw = io.read(path);
        try { return new FileImage(raw, LogImage.parse(log, raw, null)); }
        catch (Invalid ex) { return new FileImage(raw, null); }
    }

    private record Disk(FileImage main, FileImage bak, FileImage staged) {}
    private enum Action { ABORT, PROMOTE, PUBLISHED, ROLLBACK, TERMINAL, UNKNOWN }

    private Action classify(State s, Disk d) {
        boolean src = d.main.source(s), bak = d.bak.source(s), target = d.main.target(s), next = d.staged.target(s);
        if (src && bak && !Arrays.equals(d.main.bytes, d.bak.bytes)) return Action.UNKNOWN;
        if (d.bak.valid() && !bak && s.phase() != 1) return Action.UNKNOWN;
        if (d.main.valid() && !src && !target) return Action.UNKNOWN;
        if (d.staged.valid()) {
            Header stagedHeader = d.staged.image.header();
            if (!d.staged.image.sealedAtEnd() || !stagedHeader.origin().equals(s.op())
                    || stagedHeader.generation() != s.target() || (s.phase() != 1 && !next))
                return Action.UNKNOWN;
        }
        return switch (s.phase()) {
            case 1 -> {
                boolean stale = d.bak.valid() && d.bak.image.header().generation() < s.source()
                        && !d.bak.image.header().origin().equals(s.op()) && !d.bak.target(s);
                if (src && (!d.bak.exists() || stale)) yield Action.ABORT;
                yield !d.main.valid() && bak && !d.staged.valid() ? Action.ROLLBACK : Action.UNKNOWN;
            }
            case 2 -> {
                if (d.staged.valid() && !next) yield Action.UNKNOWN;
                if (src && (bak || next)) yield Action.ABORT;
                yield !d.main.valid() && bak && next ? Action.ROLLBACK : Action.UNKNOWN;
            }
            case 3 -> {
                if (target && bak && !d.staged.exists()) yield Action.PUBLISHED;
                if (!target && d.main.claimsTargetGeneration(log,s)) yield Action.UNKNOWN;
                if (next && (bak || d.main.exists() && !d.main.valid())) yield Action.PROMOTE;
                yield !d.main.valid() && !d.staged.valid() && bak ? Action.ROLLBACK : Action.UNKNOWN;
            }
            case 4 -> target && (!d.bak.exists() || bak) ? Action.TERMINAL : Action.UNKNOWN;
            case 5 -> bak && (!d.main.valid() || src) ? Action.ROLLBACK : Action.UNKNOWN;
            case 6 -> src && (!d.bak.exists() || bak) && (!d.staged.valid() || next) ? Action.TERMINAL : Action.UNKNOWN;
            default -> Action.UNKNOWN;
        };
    }

    private void resolve() throws IOException {
        cleanQuarantineStages();
        boolean hadState = io.exists(state) || io.exists(prev);
        State current = stateAt(state), previous = stateAt(prev);
        if (current == null && previous == null) {
            require(!io.exists(staged) && !io.exists(backup) && !io.exists(copy), "Unprovable orphaned compaction files");
            if (hadState || io.exists(temp)) {
                require(inspect(main).valid(), "Unprovable state without valid MAIN");
                logger.warning("Recovered single MAIN without authoritative state");
                removeMarkers();
            }
            cleanQuarantineStages();
            return;
        }
        Disk d = new Disk(inspect(main), inspect(backup), inspect(staged));
        State active = current;
        if (current == null) {
            require(classify(previous, d) != Action.UNKNOWN, "unprovable previous state");
            if (previous.phase() <= 3) {
                boolean stagedForOperation = d.staged.valid() && d.staged.image.sealedAtEnd()
                        && d.staged.image.header().origin().equals(previous.op())
                        && d.staged.image.header().generation() == previous.target();
                require(d.main.target(previous) || (previous.phase() == 1 ? stagedForOperation : d.staged.target(previous)),
                        "previous state lacks unique on-disk operation proof");
            }
            active = previous;
        } else if (previous != null && current.op().equals(previous.op())) {
            require(current.phase() >= previous.phase() && current.source() == previous.source()
                    && current.sourceOrigin().equals(previous.sourceOrigin()) && current.count() == previous.count()
                    && current.checksum() == previous.checksum()
                    && (previous.phase() == 1 || (current.targetCount() == previous.targetCount()
                    && current.targetCrc() == previous.targetCrc())), "state regression or inconsistent lineage");
        } else if (previous != null) {
            boolean chooseCurrent = classify(current,d) != Action.UNKNOWN && stale(previous,current,d);
            boolean choosePrevious = classify(previous,d) != Action.UNKNOWN && stale(current,previous,d);
            require(chooseCurrent != choosePrevious, "ambiguous operation identities");
            active = chooseCurrent ? current : previous;
            logger.warning("Retiring stale compaction marker after resolution");
        }
        Action action = classify(active, d);
        if (action == Action.UNKNOWN) {
            if (!d.main.valid() && d.main.exists()) quarantine.save(main,d.main.bytes,"unprovable MAIN",active);
            if (!d.bak.valid() && d.bak.exists()) quarantine.save(backup,d.bak.bytes,"unprovable backup",active);
            throw new Invalid("Unprovable phase " + active.phase() + " at " + main);
        }
        if (active != current) writeState(active);
        switch (action) {
            case ABORT -> {
                if (active.phase() == 1 && d.bak.exists()) logger.warning("Retiring strictly earlier backup");
                io.remove(staged); io.remove(backup); removeMarkers();
            }
            case PROMOTE -> {
                if (d.main.exists() && !d.main.valid()) quarantine.save(main,d.main.bytes,"invalid MAIN",active);
                promote(active);
            }
            case PUBLISHED -> { publish(active.phase(4)); terminal(active.phase(4),false); }
            case ROLLBACK -> rollback(active,d);
            case TERMINAL -> terminal(active,!active.op().equals(retained.get(main)));
            default -> throw new Invalid("unresolved compaction");
        }
        cleanQuarantineStages();
    }

    private boolean stale(State older, State active, Disk d) {
        return older.target() <= active.source() && !d.staged.target(older)
                && !d.bak.source(older) && !d.bak.target(older) && classify(older,d) == Action.UNKNOWN;
    }

    private void cleanQuarantineStages() throws IOException {
        for (Path p : io.entries(main.getParent(), main.getFileName() + ".")) {
            String name = p.getFileName().toString();
            if (name.contains(".quarantine.") && name.endsWith(".qtmp")) {
                Path source = main.resolveSibling(name.substring(0,name.indexOf(".quarantine.")));
                if (io.exists(source)) io.remove(p);
            }
        }
    }

    private void promote(State s) throws IOException {
        io.move(staged, main, true);
        sync();
        require(inspect(main).target(s), "promoted MAIN mismatch");
        publish(s.phase(4));
        terminal(s.phase(4),false);
    }

    private void rollback(State s, Disk d) throws IOException {
        require(d.bak.source(s), "invalid rollback source");
        if (s.phase() != 5) publish(s.phase(5));
        if (!d.main.source(s)) {
            io.write(copy, new byte[0], false);
            io.checkpoint("rollback-created");
            io.write(copy, d.bak.bytes, false);
            io.checkpoint("rollback-forced");
            require(Arrays.equals(io.read(copy), d.bak.bytes) && inspect(copy).source(s), "rollback copy mismatch");
            if (d.main.exists()) {
                quarantine.save(main,d.main.bytes,"rollback corrupt MAIN",s);
                io.remove(main);
            }
            io.checkpoint("rollback-quarantined");
            io.move(copy, main, true);
            sync();
            io.checkpoint("rollback-published");
        }
        require(inspect(main).source(s), "restored MAIN mismatch");
        if (d.staged.exists() && !d.staged.valid()) quarantine.save(staged,d.staged.bytes,"rollback corrupt staging",s);
        io.checkpoint("P6-1");
        publish(s.phase(6));
        io.checkpoint("P6-2");
        terminal(s.phase(6),false);
    }

    private void terminal(State s, boolean nextSession) throws IOException {
        FileImage live = inspect(main);
        require(s.phase() == 4 ? live.target(s) : live.source(s), "terminal identity mismatch");
        io.remove(copy);
        io.remove(staged);
        if (s.phase() == 6) io.checkpoint("P6-3");
        if (!sync() && !nextSession) {
            retained.put(main,s.op());
            return;
        }
        io.remove(backup);
        if (s.phase() == 6) io.checkpoint("P6-4");
        io.remove(prev); io.remove(temp);
        if (s.phase() == 6) io.checkpoint("P6-5");
        io.remove(state);
        sync();
        retained.remove(main);
    }

    private void removeMarkers() throws IOException {
        io.remove(prev); io.remove(temp); io.remove(state); sync();
    }
}

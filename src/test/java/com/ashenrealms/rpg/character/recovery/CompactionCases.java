package com.ashenrealms.rpg.character.recovery;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.file.*;
import java.util.*;
import java.util.logging.Level;

import static com.ashenrealms.rpg.character.recovery.RecoveryFormat.*;
import static org.junit.jupiter.api.Assertions.*;

abstract class CompactionCases extends RecoveryFixture {
    final Log log;
    CompactionStore files;
    State state;
    byte[] source, target;
    final byte[] torn = {42,0,7};

    CompactionCases(Log log) { this.log = log; }

    void scenario(long gen, int phase) throws Exception {
        nextDirectory(UUID.randomUUID().toString());
        files = store(log);
        UUID origin = gen == 1 ? ZERO : first;
        source = file(log,gen,origin,entry(log,1),entry(log,2));
        target = file(log,gen + 1,operation,entry(log,2));
        state = new State(operation,origin,phase,gen,2,crc(source),gen+1,1,crc(target));
        Files.write(files.state,state.encode(log));
        Files.write(files.main,source);
    }

    void restart() throws IOException {
        session = new HashMap<>();
        files = store(log);
        int before = io.reads.size();
        files.open();
        assertTrue(io.reads.subList(before,io.reads.size()).stream().allMatch(p ->
                p.getFileName().toString().startsWith(log.file)), "Cross-log read");
    }

    void cleaned(byte[] expected) throws IOException {
        assertArrayEquals(expected,Files.readAllBytes(files.main));
        for (Path p : List.of(files.state,files.prev,files.temp,files.staged,files.backup,files.copy))
            assertTrue(Files.notExists(p),p.toString());
    }

    Map<Path,String> artifacts() throws IOException {
        Map<Path,String> snapshot = new HashMap<>();
        for (Path p : List.of(files.main,files.state,files.prev,files.temp,files.backup,files.staged,files.copy))
            if (Files.exists(p)) snapshot.put(p,Base64.getEncoder().encodeToString(Files.readAllBytes(p)));
        return snapshot;
    }

    void unprovable() throws IOException {
        var before = artifacts();
        assertThrows(IOException.class,this::restart);
        assertEquals(before,artifacts());
        logged(Level.SEVERE,"Cannot open");
    }

    void badHeaders() throws Exception {
        for (int version : List.of(1,99,2)) {
            scenario(1,1); Files.delete(files.state);
            byte[] bad = source.clone();
            if (version == 2) bad[37] ^= 1; else bad[4] = (byte)version;
            Files.write(files.main,bad);
            assertThrows(IOException.class,() -> {
                if (log == Log.CHARACTER) new CharacterRecoveryLog(files);
                else new AppliedRecoveryLedger(files);
            });
            forensic(files.main,bad);
            assertArrayEquals(bad,Files.readAllBytes(files.main));
        }
        if (log == Log.CHARACTER) {
            scenario(1,1); Files.delete(files.state);
            byte[] bad = source.clone();
            ByteBuffer.wrap(bad).putInt(HEADER+59,65537);
            Files.write(files.main,bad);
            assertThrows(IOException.class,() -> new CharacterRecoveryLog(files));
            forensic(files.main,Arrays.copyOfRange(bad,HEADER,bad.length));
        }
    }

    void allocationGate() throws Exception {
        scenario(1,1); Files.delete(files.state);
        LogImage image = files.active().image();
        for (Path dirty : List.of(files.staged,files.backup,files.copy,files.prev,files.sibling(".qtmp"))) {
            Files.write(dirty,torn);
            assertThrows(IOException.class,() -> files.compact(image,image.frames()));
            assertArrayEquals(source,Files.readAllBytes(files.main));
            assertFalse(Files.exists(files.state)); Files.delete(dirty);
        }
        scenario(1,1); Files.delete(files.state);
        Files.write(files.main,file(log,Long.MAX_VALUE,first,entry(log,1)));
        LogImage max = files.active().image();
        assertThrows(IOException.class,() -> files.compact(max,max.frames()));
        assertTrue(Files.notExists(files.state));
        Files.write(files.main,new Header(0,ZERO,0).encode(log));
        assertThrows(IOException.class,files::active);
        scenario(2,1); Files.delete(files.state);
        files.quarantine.save(files.main,torn,"prior operation",state);
        for (UUID forbidden : List.of(ZERO,first,operation)) {
            var attempts = new java.util.concurrent.atomic.AtomicInteger();
            ids = () -> { attempts.incrementAndGet(); return forbidden; };
            files = store(log);
            LogImage current = files.active().image();
            assertThrows(IOException.class,() -> files.compact(current,current.frames()));
            assertEquals(3,attempts.get());
            assertTrue(Files.notExists(files.staged));
        }
        Path event = Path.of(blobs(files.main).getFirst() + ".events.log");
        Files.writeString(event,"torn event");
        ids = UUID::randomUUID; files = store(log);
        assertThrows(IOException.class,() -> files.compact(files.active().image(),List.of()));
        logged(Level.SEVERE,"Compaction halted");
    }

    void stageAbort() throws Exception {
        for (int kind : List.of(0,1,2)) {
            scenario(1,1);
            if (kind != 0) Files.write(files.staged,kind == 1 ? target : torn);
            restart(); cleaned(source);
        }
    }

    void staleBackup() throws Exception {
        scenario(2,1);
        Files.write(files.backup,file(log,1,ZERO,entry(log,1)));
        Files.write(files.staged,target);
        restart(); cleaned(source);
        logged(Level.WARNING,"earlier");
        scenario(2,1);
        Files.write(files.backup,file(log,2,UUID.randomUUID(),entry(log,1)));
        unprovable();
    }

    void stageAmbiguous() throws Exception {
        scenario(2,1);
        Files.write(files.backup,source); Files.write(files.staged,target); unprovable();
        for (byte[] invalid : List.of(file(log,4,operation,entry(log,1)),new Header(0,ZERO,0).encode(log))) {
            Files.write(files.backup,invalid); unprovable();
        }
    }

    void phaseTwoAbort(boolean incomplete) throws Exception {
        for (int i = 0; i < 2; i++) {
            scenario(1,2);
            if (!incomplete || i == 1) Files.write(files.backup,incomplete ? torn : source);
            Files.write(files.staged,!incomplete && i == 1 ? torn : target);
            restart(); cleaned(source);
        }
    }

    void restore(int phase, boolean corruptMain) throws Exception {
        for (int gen : List.of(1,2)) {
            scenario(gen,phase);
            Files.write(files.backup,source);
            if (phase == 2) Files.write(files.staged,target);
            if (corruptMain) Files.write(files.main,torn); else Files.delete(files.main);
            restart(); cleaned(source);
            assertTrue(io.checkpoints.containsAll(List.of("phase-5","phase-6")));
            if (corruptMain) forensic(files.main,torn);
            if (gen == 2) {
                scenario(gen,phase);
                Files.delete(files.main);
                Files.write(files.backup,source);
                // Keep the backup checksum/count in state but change its source origin.
                var wrong = new State(operation,UUID.randomUUID(),phase,gen,state.count(),state.checksum(),
                        state.target(),state.targetCount(),state.targetCrc());
                Files.write(files.state,wrong.encode(log));
                if (phase == 2) Files.write(files.staged,target);
                unprovable();
            }
        }
    }

    void promoteNew() throws Exception {
        for (boolean corrupt : List.of(false,true)) {
            scenario(1,3); Files.write(files.backup,source); Files.write(files.staged,target);
            if (corrupt) Files.write(files.main,torn); else Files.delete(files.main);
            restart(); cleaned(target);
            if (corrupt) forensic(files.main,torn);
            assertEquals(1,files.active().image().frames().size());
        }
    }

    void rollbackBoundaries() throws Exception {
        for (String point : List.of("phase-5","rollback-created","rollback-forced","rollback-quarantined",
                "rollback-published","P6-1","P6-2","P6-3","P6-4","P6-5")) {
            scenario(2,3);
            Files.write(files.backup,source); Files.write(files.staged,torn); Files.write(files.main,torn);
            io.crash = point;
            assertThrows(IOException.class,this::restart,point);
            int expected = point.matches("P6-[2-5]") ? 6 : 5;
            assertEquals(expected,State.read(log,Files.readAllBytes(files.state)).phase(),point);
            if (!point.equals("P6-4") && !point.equals("P6-5")) assertArrayEquals(source,Files.readAllBytes(files.backup));
            restart(); cleaned(source);
        }
        // Lost directory update at P6-5: no authoritative state and multiple copies.
        scenario(2,6); Files.write(files.backup,source); Files.delete(files.state); unprovable();
    }

    void published(boolean match) throws Exception {
        scenario(1,3); Files.write(files.backup,source);
        if (match) {
            Files.write(files.main,target); restart(); cleaned(target);
        } else {
            for (byte[] wrong : List.of(file(log,2,UUID.randomUUID(),entry(log,2)),
                    file(log,2,operation,entry(log,1),entry(log,2)))) {
                Files.write(files.main,wrong); unprovable();
            }
            byte[] badFooter = target.clone(); badFooter[badFooter.length-1] ^= 1;
            Files.write(files.main,badFooter);
            // A structurally corrupt target-generation MAIN must not authorize cleanup.
            unprovable();
        }
    }

    void retention() throws Exception {
        for (boolean posix : List.of(true,false)) for (int phase : List.of(3,5)) {
            scenario(2,phase);
            io.posix = posix;
            Files.write(files.backup,source);
            byte[] expected = phase == 3 ? target : source;
            Files.write(files.main,expected);
            restart();
            if (!posix) {
                assertEquals(phase == 3 ? 4 : 6,State.read(log,Files.readAllBytes(files.state)).phase());
                assertArrayEquals(source,Files.readAllBytes(files.backup));
                files.open(); // same session
                assertTrue(Files.exists(files.backup));
                restart();
            }
            cleaned(expected);
        }
        io.posix = true;
    }

    void terminalDamage() throws Exception {
        for (int phase : List.of(4,6)) {
            scenario(2,phase); Files.write(files.main,torn); Files.write(files.backup,source);
            unprovable(); forensic(files.main,torn);
        }
    }

    void quarantineCollision() throws Exception {
        scenario(1,4); Files.write(files.main,torn); Files.write(files.backup,source);
        io.crash = "quarantine-staged";
        assertThrows(IOException.class,this::restart);
        assertArrayEquals(torn,Files.readAllBytes(files.main));
        assertTrue(io.entries(dir,log.file+".quarantine.").stream().anyMatch(p -> p.toString().endsWith(".qtmp")));
        assertThrows(IOException.class,this::restart);
        Path damaged = blobs(files.main).getFirst();
        Files.write(damaged,new byte[]{0});
        assertThrows(IOException.class,this::restart);
        assertArrayEquals(new byte[]{0},Files.readAllBytes(damaged));
        assertEquals(2,blobs(files.main).size());
        assertNotEquals(damaged,blobs(files.main).getLast());
        forensic(files.main,torn);
    }

    void quarantineDedup() throws Exception {
        scenario(1,4);
        files.quarantine.save(files.main,torn,"first",state);
        files.quarantine.save(files.main,torn,"second",state);
        assertEquals(1,blobs(files.main).size());
        Path path = blobs(files.main).getFirst();
        var lines = Files.readAllLines(Path.of(path + ".events.log"));
        assertEquals(2,lines.size());
        assertTrue(lines.getFirst().contains("first") && lines.getFirst().contains("dedup_hit=false"));
        assertTrue(lines.getLast().contains("second") && lines.getLast().contains("dedup_hit=true"));
        forensic(files.main,torn);
    }

    void sameState() throws Exception {
        scenario(2,3); Files.write(files.prev,state.phase(2).encode(log));
        Files.write(files.main,target); Files.write(files.backup,source); restart(); cleaned(target);
        scenario(2,2); Files.write(files.prev,state.phase(3).encode(log)); unprovable();
        scenario(2,3); Files.write(files.prev,state.phase(2).encode(log));
        Files.write(files.main,file(log,3,UUID.randomUUID(),entry(log,1))); unprovable();
    }

    void previousFallback() throws Exception {
        for (boolean corrupt : List.of(false,true)) {
            scenario(2,3);
            Files.write(files.main,target); Files.write(files.backup,source);
            Files.write(files.prev,state.encode(log));
            if (corrupt) Files.write(files.state,torn); else Files.delete(files.state);
            if (log == Log.LEDGER) {
                Path other = dir.resolve(Log.CHARACTER.file + ".compact.state");
                Files.write(other,state.phase(4).encode(Log.CHARACTER));
                Files.write(dir.resolve(Log.CHARACTER.file),file(Log.CHARACTER,3,operation,entry(Log.CHARACTER,2)));
            }
            restart(); cleaned(target);
            if (corrupt) forensic(files.state,torn);
        }
        scenario(2,3); Files.write(files.prev,state.encode(log)); Files.delete(files.state); unprovable();
    }

    void competingStates() throws Exception {
        scenario(2,3); Files.write(files.backup,source); Files.write(files.main,target);
        var older = new State(first,ZERO,4,1,0,0,2,0,0);
        Files.write(files.prev,older.encode(log));
        Files.setLastModifiedTime(files.prev,java.nio.file.attribute.FileTime.fromMillis(System.currentTimeMillis()+999999));
        Files.write(files.temp,torn);
        restart(); cleaned(target);
        scenario(2,3);
        var rival = new State(UUID.randomUUID(),first,3,2,2,state.checksum(),3,1,state.targetCrc());
        Files.write(files.prev,rival.encode(log)); Files.write(files.temp,state.encode(log)); unprovable();
        scenario(1,1); Files.write(files.state,torn); Files.write(files.prev,torn); Files.write(files.temp,target);
        restart(); cleaned(source); forensic(files.prev,torn); forensic(files.state,torn);
        scenario(1,1); Files.delete(files.state); Files.write(files.backup,source); Files.write(files.temp,state.encode(log));
        unprovable();
    }

    void previousIntegrity() throws Exception {
        scenario(1,3); Files.write(files.main,target); Files.write(files.backup,source);
        io.corruptPrevious = files.prev;
        assertThrows(IOException.class,this::restart);
        assertArrayEquals(state.encode(log),Files.readAllBytes(files.state));
        forensic(files.prev,Files.readAllBytes(files.prev));
        io.corruptPrevious = null;
        var valid = state.encode(log);
        var invalid = new ArrayList<byte[]>();
        invalid.add(Arrays.copyOf(valid,75)); invalid.add(Arrays.copyOf(valid,77));
        invalid.add(state.encode(log == Log.CHARACTER ? Log.LEDGER : Log.CHARACTER));
        var flipped = valid.clone(); flipped[32] ^= 1; invalid.add(flipped);
        invalid.add(new State(ZERO,ZERO,3,1,1,1,2,1,1).encode(log));
        invalid.add(new State(operation,ZERO,3,1,1,1,3,1,1).encode(log));
        Files.delete(files.state);
        for (byte[] bad : invalid) {
            Files.write(files.prev,bad);
            unprovable(); forensic(files.prev,bad);
        }
    }
}

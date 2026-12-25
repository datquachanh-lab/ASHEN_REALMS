package com.ashenrealms.rpg.character.recovery;

import com.ashenrealms.rpg.character.CharacterData;
import org.junit.jupiter.api.io.TempDir;
import java.io.*;
import java.nio.ByteBuffer;
import java.nio.file.*;
import java.time.*;
import java.util.*;
import java.util.function.Supplier;
import java.util.logging.*;

import static com.ashenrealms.rpg.character.recovery.RecoveryFormat.*;
import static org.junit.jupiter.api.Assertions.*;

abstract class RecoveryFixture {
    @TempDir Path dir;
    final Clock clock = Clock.fixed(Instant.ofEpochMilli(10000), ZoneOffset.UTC);
    final UUID player = new UUID(0,77), first = new UUID(0,101), operation = new UUID(0,202);
    final List<LogRecord> records = new ArrayList<>();
    final Logger logger = Logger.getAnonymousLogger();
    Map<Path,UUID> session = new HashMap<>();
    Supplier<UUID> ids = UUID::randomUUID;
    final Ops io = new Ops();

    RecoveryFixture() {
        logger.setUseParentHandlers(false);
        logger.addHandler(new Handler() {
            public void publish(LogRecord record) { records.add(record); }
            public void flush() {}
            public void close() {}
        });
    }

    static final class Ops implements RecoveryStorageOps {
        boolean posix = true;
        String crash;
        Path denied, corruptPrevious;
        final List<Path> reads = new ArrayList<>();
        final List<String> checkpoints = new ArrayList<>();
        @Override public byte[] read(Path path) throws IOException {
            reads.add(path);
            return RecoveryStorageOps.super.read(path);
        }
        @Override public void write(Path path, byte[] bytes, boolean append) throws IOException {
            if (path.equals(denied)) throw new IOException("injected write failure");
            if (path.equals(corruptPrevious)) {
                bytes = bytes.clone();
                bytes[19] ^= 1;
            }
            RecoveryStorageOps.super.write(path,bytes,append);
        }
        @Override public void checkpoint(String boundary) throws IOException {
            checkpoints.add(boundary);
            if (boundary.equals(crash)) { crash = null; throw new IOException("crash at " + boundary); }
        }
        @Override public Platform platform() { return posix ? Platform.POSIX : Platform.WINDOWS_NTFS; }
        @Override public boolean syncDirectory(Path directory) { return platform() == Platform.POSIX; }
    }

    CompactionStore store(Log log) { return new CompactionStore(dir,log,io,clock,logger,ids,session); }

    static byte[] join(byte[]... parts) {
        var bytes = new ByteArrayOutputStream();
        for (byte[] p : parts) bytes.writeBytes(p);
        return bytes.toByteArray();
    }

    CharacterData data(int level, long updated) {
        return new CharacterData(player,"Hero\\\n=\r\0",null,null,level,123,2,400,"guild=\\0",
                true,1000,updated);
    }

    Frame record(long sequence, int level, long updated) throws IOException {
        byte[] raw = character(new UUID(0,sequence),sequence,data(level,updated),updated + 100);
        return frame(Log.CHARACTER,raw,0);
    }

    byte[] entry(Log log, int number) throws IOException {
        Frame f = record(number,number,2000 + number);
        return log == Log.CHARACTER ? f.raw() : f.ledger(8000);
    }

    static byte[] file(Log log, long generation, UUID origin, byte[]... frames) {
        byte[] header = new Header(generation,origin,1000).encode(log);
        byte[] body = join(frames);
        if (generation == 1) return join(header,body);
        var footer = new State(origin,ZERO,4,generation - 1,0,0,generation,frames.length,0).footer(log);
        return join(header,body,footer);
    }

    void logged(Level level, String part) {
        assertTrue(records.stream().anyMatch(r -> r.getLevel() == level && r.getMessage().contains(part)),
                "Missing log " + level + " / " + part);
    }

    List<Path> blobs(Path source) throws IOException {
        return io.entries(dir,source.getFileName() + ".quarantine.").stream()
                .filter(p -> !p.toString().endsWith(".events.log") && !p.toString().endsWith(".qtmp")).toList();
    }

    void forensic(Path source, byte[] expected) throws IOException {
        for (Path path : blobs(source)) {
            if (Arrays.equals(expected,Files.readAllBytes(path))) {
                assertFalse(Files.readString(Path.of(path + ".events.log")).isBlank());
                assertTrue(io.checkpoints.contains("quarantine-staged"));
                logged(Level.SEVERE, "Quarantine");
                return;
            }
        }
        fail("Missing exact quarantine bytes from " + source);
    }

    void nextDirectory(String name) throws IOException {
        dir = Files.createDirectories(dir.resolve(name));
        session = new HashMap<>();
        records.clear();
    }
}

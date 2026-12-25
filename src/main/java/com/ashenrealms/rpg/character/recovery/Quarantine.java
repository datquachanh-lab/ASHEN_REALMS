package com.ashenrealms.rpg.character.recovery;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.time.Clock;
import java.time.ZoneOffset;
import java.time.format.DateTimeFormatter;
import java.util.*;
import java.util.logging.Logger;

import static com.ashenrealms.rpg.character.recovery.RecoveryFormat.*;

final class Quarantine {
    private static final DateTimeFormatter UTC = DateTimeFormatter.ofPattern("yyyyMMdd'T'HHmmss'Z'", Locale.ROOT).withZone(ZoneOffset.UTC);
    final RecoveryStorageOps io;
    final Path main;
    final Clock clock;
    final Logger logger;

    Quarantine(RecoveryStorageOps io, Path main, Clock clock, Logger logger) {
        this.io = io; this.main = main; this.clock = clock; this.logger = logger;
    }

    void save(Path source, byte[] raw, String reason, State state) throws IOException {
        String prefix = source.getFileName() + ".quarantine.";
        String checksum = String.format(Locale.ROOT, "%08x", crc(raw));
        String op = state == null ? "none" : state.op().toString();
        String generation = state == null ? "unknown" : Long.toString(state.source());
        int phase = state == null ? 0 : state.phase();
        int highest = 0;
        Path binary = null;
        for (Path candidate : io.entries(main.getParent(), prefix)) {
            String name = candidate.getFileName().toString();
            String[] parts = name.substring(prefix.length()).split("\\.");
            if (parts.length < 5) throw new Invalid("Unrecognized quarantine artifact " + candidate);
            int seq = sequence(parts[4]);
            highest = Math.max(highest, seq);
            if (parts.length != 5 || !parts[3].equals(checksum)) continue;
            try {
                byte[] existing = io.read(candidate);
                if (existing.length == raw.length && crc(existing) == crc(raw) && Arrays.equals(existing, raw)) {
                    binary = candidate;
                } else logger.severe("Quarantine verification failed; preserving " + candidate);
            } catch (IOException unreadable) { logger.severe("Unreadable quarantine retained: " + candidate); }
        }
        String eventTime = UTC.format(clock.instant());
        boolean hit = binary != null;
        if (!hit) {
            String suffix = String.format(Locale.ROOT, "%03d", Math.incrementExact(highest));
            binary = source.resolveSibling(prefix + eventTime + "." + op + "." + generation + "." + checksum + "." + suffix);
            Path tmp = Path.of(binary + ".qtmp");
            io.write(tmp, raw, false);
            io.checkpoint("quarantine-staged");
            require(Arrays.equals(raw, io.read(tmp)), "quarantine staging mismatch");
            require(!io.exists(binary), "quarantine name collision");
            io.move(tmp, binary, true);
            io.syncDirectory(main.getParent());
            require(Arrays.equals(raw, io.read(binary)), "quarantine publish mismatch");
        }
        String seq = binary.toString().substring(binary.toString().lastIndexOf('.') + 1);
        String event = String.join(" | ", clock.instant().toString(), reason.replaceAll("[\\r\\n|]", "_"), op,
                Integer.toString(phase), "dedup_hit=" + hit, seq) + "\n";
        io.write(Path.of(binary + ".events.log"), event.getBytes(StandardCharsets.UTF_8), true);
        io.syncDirectory(main.getParent());
        logger.severe("Quarantine " + binary + " length=" + raw.length + " crc=" + checksum + " " + event.strip());
    }

    private static int sequence(String text) throws Invalid {
        try { int n = Integer.parseInt(text); require(n > 0, "invalid quarantine sequence"); return n; }
        catch (NumberFormatException ex) { throw new Invalid("invalid quarantine sequence"); }
    }

    Set<UUID> forbidden() throws IOException {
        Set<UUID> ids = new HashSet<>();
        for (Path path : io.entries(main.getParent(), main.getFileName() + ".")) {
            String name = path.getFileName().toString();
            int index = name.indexOf(".quarantine.");
            if (name.endsWith(".qtmp")) throw new Invalid("unresolved quarantine stage");
            if (index < 0) continue;
            String[] parts = name.substring(index + ".quarantine.".length()).split("\\.");
            require(parts.length == 5 || (parts.length == 7 && name.endsWith(".events.log")), "unreadable quarantine filename");
            sequence(parts[4]);
            try {
                if (!parts[1].equals("none")) ids.add(UUID.fromString(parts[1]));
                if (name.endsWith(".events.log")) {
                    String events = new String(io.read(path), StandardCharsets.UTF_8);
                    require(!events.isEmpty() && events.endsWith("\n"), "torn quarantine event");
                    for (String line : events.lines().toList()) {
                        String[] fields = line.split(" \\| ", -1);
                        require(fields.length == 6, "unparseable quarantine event");
                        if (!fields[2].equals("none")) ids.add(UUID.fromString(fields[2]));
                    }
                }
            } catch (IllegalArgumentException ex) { throw new Invalid("invalid quarantine operation identity"); }
        }
        return ids;
    }
}

package com.ashenrealms.rpg.character.recovery;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.util.*;

import static com.ashenrealms.rpg.character.recovery.RecoveryFormat.*;

record LogImage(Header header, List<Frame> frames, byte[] raw, boolean sealedAtEnd) {
    interface Damage {
        void middle(byte[] region, String reason) throws IOException;
        void tail(int validLength) throws IOException;
    }

    static LogImage parse(Log log, byte[] bytes, Damage damage) throws IOException {
        Header h = Header.read(log, bytes);
        List<Frame> frames = new ArrayList<>();
        long last = 0;
        int offset = HEADER, truncateAt = -1;
        boolean footerSeen = false, sealed = false, rescan = false;
        while (offset < bytes.length) {
            var remaining = ByteBuffer.wrap(bytes, offset, bytes.length - offset).slice();
            if (remaining.remaining() >= 4 && remaining.getInt(0) == log.footer) {
                require(!footerSeen && h.generation() > 1 && remaining.remaining() >= FOOTER, "invalid compaction footer");
                remaining.getInt();
                require(remaining.get() == 2 && uuid(remaining).equals(h.origin()) && remaining.getLong() == h.generation() - 1
                        && remaining.getLong() == h.generation() && remaining.getInt() == frames.size()
                        && remaining.getInt() == crc(bytes, offset + 4, 37), "footer identity/count/checksum");
                offset += FOOTER;
                sealed = offset == bytes.length;
                footerSeen = true;
                continue;
            }
            Frame f;
            try {
                f = RecoveryFormat.frame(log, bytes, offset);
            } catch (Invalid ex) {
                if (damage == null) throw ex;
                int next = marker(bytes, offset + 1, log.start);
                if (!rescan && next < 0 && partial(log, remaining)) {
                    truncateAt = offset;
                    bytes = Arrays.copyOf(bytes, offset);
                    break;
                }
                if (rescan || next < 0 || log == Log.LEDGER || ex.getMessage().equals("payload length")) {
                    damage.middle(Arrays.copyOfRange(bytes, offset, bytes.length), ex.getMessage());
                    throw ex;
                }
                damage.middle(Arrays.copyOfRange(bytes, offset, next), ex.getMessage());
                offset = next;
                rescan = true;
                continue;
            }
            if (log == Log.CHARACTER) {
                boolean gapAllowed = h.generation() > 1 || rescan || f.sequence() == last + 1;
                if (f.sequence() <= last || !gapAllowed) {
                    if (damage != null) damage.middle(Arrays.copyOfRange(bytes, offset, bytes.length), "sequence order");
                    throw new Invalid("sequence order");
                }
                last = f.sequence();
            }
            rescan = false;
            frames.add(f);
            offset += f.raw().length;
        }
        require(h.generation() == 1 || footerSeen, "missing compaction footer");
        if (truncateAt >= 0) damage.tail(truncateAt);
        return new LogImage(h, List.copyOf(frames), bytes, sealed);
    }

    private static int marker(byte[] bytes, int start, short marker) {
        for (int i = start; i < bytes.length - 1; i++)
            if (bytes[i] == (byte)(marker >> 8) && bytes[i + 1] == (byte)marker) return i;
        return -1;
    }

    private static boolean partial(Log log, ByteBuffer b) {
        if (b.get(0) != (byte)(log.start >> 8)) return false;
        if (b.remaining() == 1) return true;
        if (b.getShort(0) != log.start) return false;
        if (b.remaining() == 2) return true;
        if (b.get(2) != 2) return false;
        if (log == Log.LEDGER) return b.remaining() < 61;
        if (b.remaining() < 63) return true;
        int size = b.getInt(59);
        return size > 0 && size <= MAX_PAYLOAD && b.remaining() < 69 + size;
    }

    boolean source(State s) {
        return header.generation() == s.source() && header.origin().equals(s.sourceOrigin())
                && frames.size() == s.count() && crc(raw) == s.checksum();
    }

    boolean target(State s) {
        return sealedAtEnd && header.generation() == s.target() && header.origin().equals(s.op())
                && frames.size() == s.targetCount() && crc(raw) == s.targetCrc();
    }
}

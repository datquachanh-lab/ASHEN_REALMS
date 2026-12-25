package com.ashenrealms.rpg.character.recovery;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.race.Race;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;
import java.util.UUID;
import java.util.zip.CRC32;

final class RecoveryFormat {
    static final UUID ZERO = new UUID(0, 0);
    static final int HEADER = 41, FOOTER = 45, STATE = 76, MAX_PAYLOAD = 65536;
    static final short COMMIT = (short) 0x5aa5;

    enum Log {
        CHARACTER("character_recovery.log", 0x41524352, 0x41524353, 0xc0dec0de, 0xa55a),
        LEDGER("character_recovery_applied.log", 0x4152434c, 0x41524c53, 0xc0dec0df, 0xa55b);

        final String file;
        final int magic, stateMagic, footer;
        final short start;
        Log(String file, int magic, int stateMagic, int footer, int start) {
            this.file = file;
            this.magic = magic;
            this.stateMagic = stateMagic;
            this.footer = footer;
            this.start = (short) start;
        }
    }

    static final class Invalid extends IOException {
        Invalid(String message) { super(message); }
    }

    static void require(boolean ok, String reason) throws Invalid {
        if (!ok) throw new Invalid(reason);
    }

    static int crc(byte[] bytes) { return crc(bytes, 0, bytes.length); }

    static int crc(byte[] bytes, int start, int length) {
        var crc = new CRC32();
        crc.update(bytes, start, length);
        return (int) crc.getValue();
    }

    static UUID uuid(ByteBuffer b) { return new UUID(b.getLong(), b.getLong()); }
    static void put(ByteBuffer b, UUID u) { b.putLong(u.getMostSignificantBits()).putLong(u.getLeastSignificantBits()); }

    record Header(long generation, UUID origin, long created) {
        byte[] encode(Log log) {
            var b = ByteBuffer.allocate(HEADER);
            b.putInt(log.magic).put((byte) 2).putLong(generation);
            put(b, origin);
            b.putLong(created).putInt(crc(b.array(), 4, 33));
            return b.array();
        }

        static Header read(Log log, byte[] raw) throws Invalid {
            var b = ByteBuffer.wrap(raw);
            require(raw.length >= HEADER && b.getInt() == log.magic && b.get() == 2, "Unsupported/legacy recovery format");
            require(b.getInt(37) == crc(raw, 4, 33), "header_crc32");
            var h = new Header(b.getLong(), uuid(b), b.getLong());
            require(h.generation >= 1 && (h.generation == 1) == h.origin.equals(ZERO), "generation/origin");
            return h;
        }
    }

    record State(UUID op, UUID sourceOrigin, int phase, long source, int count, int checksum,
                 long target, int targetCount, int targetCrc) {
        State phase(int next) { return new State(op, sourceOrigin, next, source, count, checksum, target, targetCount, targetCrc); }

        byte[] encode(Log log) {
            var b = ByteBuffer.allocate(STATE);
            b.putInt(log.stateMagic).put((byte) 2);
            put(b, op);
            put(b, sourceOrigin);
            b.put((byte) phase).putLong(source).putInt(count).putInt(checksum).putLong(target).putInt(targetCount).putInt(targetCrc);
            b.putInt(crc(b.array(), 4, 66)).putShort(COMMIT);
            return b.array();
        }

        static State read(Log log, byte[] raw) throws Invalid {
            var b = ByteBuffer.wrap(raw);
            require(raw.length == STATE && b.getInt() == log.stateMagic && b.get() == 2, "state magic/version/size");
            require(b.getInt(70) == crc(raw, 4, 66) && b.getShort(74) == COMMIT, "state checksum/commit");
            var s = new State(uuid(b), uuid(b), b.get(), b.getLong(), b.getInt(), b.getInt(), b.getLong(), b.getInt(), b.getInt());
            require(!s.op.equals(ZERO) && !s.sourceOrigin.equals(s.op) && (s.source == 1) == s.sourceOrigin.equals(ZERO)
                    && s.source >= 1 && s.source < Long.MAX_VALUE && s.target == s.source + 1
                    && s.phase >= 1 && s.phase <= 6 && s.count >= 0 && s.targetCount >= 0, "state fields");
            return s;
        }

        byte[] footer(Log log) {
            var b = ByteBuffer.allocate(FOOTER);
            b.putInt(log.footer).put((byte) 2);
            put(b, op);
            b.putLong(source).putLong(target).putInt(targetCount).putInt(crc(b.array(), 4, 37));
            return b.array();
        }
    }

    record Frame(UUID id, long sequence, UUID character, long updated, long written, int payloadCrc,
                 CharacterData data, byte[] raw) {
        boolean matches(Frame f) {
            return id.equals(f.id) && character.equals(f.character) && updated == f.updated && payloadCrc == f.payloadCrc;
        }

        byte[] ledger(long now) {
            var b = ByteBuffer.allocate(61);
            b.putShort(Log.LEDGER.start).put((byte) 2);
            put(b, id);
            put(b, character);
            b.putLong(updated).putLong(now).putInt(payloadCrc).putInt(crc(b.array(), 2, 53)).putShort(COMMIT);
            return b.array();
        }
    }

    static byte[] character(UUID id, long sequence, CharacterData data, long now) throws Invalid {
        byte[] payload = payload(data);
        require(payload.length <= MAX_PAYLOAD && sequence > 0, "payload length or sequence");
        var b = ByteBuffer.allocate(69 + payload.length);
        b.putShort(Log.CHARACTER.start).put((byte) 2);
        put(b, id);
        b.putLong(sequence);
        put(b, data.getUuid());
        b.putLong(data.getUpdatedAt()).putLong(now).putInt(payload.length).put(payload);
        b.putInt(crc(b.array(), 2, b.position() - 2)).putShort(COMMIT);
        return b.array();
    }

    static Frame frame(Log log, byte[] raw, int offset) throws Invalid {
        var b = ByteBuffer.wrap(raw, offset, raw.length - offset).slice();
        require(b.remaining() >= 3 && b.getShort() == log.start && b.get() == 2, "record magic/version");
        boolean character = log == Log.CHARACTER;
        require(b.capacity() >= (character ? 63 : 61), "incomplete frame");
        UUID id = uuid(b);
        long sequence = character ? b.getLong() : 0;
        UUID player = uuid(b);
        long updated = b.getLong(), written = b.getLong();
        int payloadCrc;
        CharacterData data = null;
        if (character) {
            int length = b.getInt();
            require(length > 0 && length <= MAX_PAYLOAD, "payload length");
            require(b.remaining() >= length + 6, "incomplete frame");
            byte[] payload = new byte[length];
            b.get(payload);
            payloadCrc = crc(payload);
            data = decode(payload);
            require(data.getUuid().equals(player) && updated == data.getUpdatedAt() && sequence > 0, "record identity/sequence");
        } else {
            payloadCrc = b.getInt();
        }
        int checksum = crc(raw, offset + 2, b.position() - 2);
        require(b.getInt() == checksum && b.getShort() == COMMIT, "record checksum/commit");
        return new Frame(id, sequence, player, updated, written, payloadCrc, data, Arrays.copyOfRange(raw, offset, offset + b.position()));
    }

    private static final String[] KEYS = {"uuid","username","race","player_class","level","xp","current_floor","gold",
            "guild_id","tutorial_completed","created_at","updated_at"};

    private static String escape(String value) {
        return value == null ? "\\0" : value.replace("\\", "\\\\").replace("\n","\\n").replace("\r","\\r")
                .replace("=","\\=").replace("\0","\\0");
    }

    static byte[] payload(CharacterData d) throws Invalid {
        require(d.getCreatedAt() > 0 && !"\0".equals(d.getGuildId()), "unrepresentable canonical payload");
        String[] values = {d.getUuid().toString(), escape(d.getUsername()), d.getRace() == null ? "\\0" : d.getRace().name(),
                d.getPlayerClass() == null ? "\\0" : d.getPlayerClass().name(), Integer.toString(d.getLevel()),
                Long.toString(d.getXp()), Integer.toString(d.getCurrentFloor()), Long.toString(d.getGold()),
                escape(d.getGuildId()), d.isTutorialCompleted() ? "1" : "0", Long.toString(d.getCreatedAt()), Long.toString(d.getUpdatedAt())};
        var text = new StringBuilder();
        for (int i = 0; i < KEYS.length; i++) text.append(KEYS[i]).append('=').append(values[i]).append('\n');
        if (d.generation()>0) text.append("identity_v1=").append(d.generation()).append('\n');
        String canonical = text.toString();
        require(StandardCharsets.UTF_8.newEncoder().canEncode(canonical), "invalid Unicode");
        return canonical.getBytes(StandardCharsets.UTF_8);
    }

    private static String unescape(String s) throws Invalid {
        var out = new StringBuilder();
        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            if (c != '\\') { out.append(c); continue; }
            require(++i < s.length(), "incomplete escape");
            out.append(switch (s.charAt(i)) {
                case '\\', '=' -> s.charAt(i);
                case 'n' -> '\n';
                case 'r' -> '\r';
                case '0' -> '\0';
                default -> throw new Invalid("unknown escape");
            });
        }
        return out.toString();
    }

    private static CharacterData decode(byte[] bytes) throws Invalid {
        String[] v = new String(bytes, StandardCharsets.UTF_8).split("\n", -1);
        boolean scoped = v.length == 14 && v[12].startsWith("identity_v1=") && v[13].isEmpty();
        require(scoped || (v.length == 13 && v[12].isEmpty()), "canonical field count");
        for (int i = 0; i < KEYS.length; i++) {
            String prefix = KEYS[i] + "=";
            require(v[i].startsWith(prefix), "canonical field " + KEYS[i]);
            v[i] = v[i].substring(prefix.length());
        }
        try {
            var d = new CharacterData(UUID.fromString(v[0]), unescape(v[1]), v[2].equals("\\0") ? null : Race.valueOf(v[2]),
                    v[3].equals("\\0") ? null : PlayerClass.valueOf(v[3]), Integer.parseInt(v[4]), Long.parseLong(v[5]),
                    Integer.parseInt(v[6]), Long.parseLong(v[7]), v[8].equals("\\0") ? null : unescape(v[8]), v[9].equals("1"),
                    Long.parseLong(v[10]), Long.parseLong(v[11]));
            if (scoped) d.withIdentity(Long.parseLong(v[12].substring("identity_v1=".length())),null);
            require(Arrays.equals(bytes, payload(d)), "noncanonical payload");
            return d;
        } catch (IllegalArgumentException ex) { throw new Invalid("invalid canonical field: " + ex.getMessage()); }
    }
}

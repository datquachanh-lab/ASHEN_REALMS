package com.ashenrealms.rpg.character.recovery;

import com.ashenrealms.rpg.database.V1InitialSchemaMigration;
import org.junit.jupiter.api.*;
import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.file.*;
import java.sql.*;
import java.util.*;
import java.util.logging.Level;

import static com.ashenrealms.rpg.character.recovery.RecoveryFormat.*;
import static org.junit.jupiter.api.Assertions.*;

class RecoveryReplayTest extends RecoveryFixture {
    private CharacterRecoveryLog recovery;
    private AppliedRecoveryLedger ledger;
    private Connection db;

    @BeforeEach void initialize() throws Exception {
        db = new org.sqlite.JDBC().connect("jdbc:sqlite:" + dir.resolve("game.db"),new Properties());
        new V1InitialSchemaMigration().migrate(db);
        sql("CREATE TABLE audit(level INTEGER)");
        sql("CREATE TRIGGER ai AFTER INSERT ON players BEGIN INSERT INTO audit VALUES(new.level); END");
        sql("CREATE TRIGGER au AFTER UPDATE ON players BEGIN INSERT INTO audit VALUES(new.level); END");
        reopen();
    }
    @AfterEach void close() throws Exception { if (db != null) db.close(); }

    void reopen() throws IOException {
        session = new HashMap<>();
        recovery = new CharacterRecoveryLog(store(Log.CHARACTER));
        ledger = new AppliedRecoveryLedger(store(Log.LEDGER));
    }
    void sql(String sql) throws SQLException { try (var s = db.createStatement()) { s.execute(sql); } }
    List<Integer> writes() throws SQLException {
        var values = new ArrayList<Integer>();
        try (var s = db.createStatement(); var r = s.executeQuery("SELECT level FROM audit ORDER BY rowid")) {
            while (r.next()) values.add(r.getInt(1));
        }
        return values;
    }
    void replay() throws Exception { recovery.replay(db,ledger); }
    void append(byte[]... frames) throws IOException { Files.write(recovery.store.main,join(frames),StandardOpenOption.APPEND); }
    void addLedger(Frame f) throws IOException { ledger.append(f); }
    List<Frame> ledgerRows() throws IOException { return ledger.store.active().image().frames(); }
    static byte[] broken(byte[] input) { byte[] bytes = input.clone(); bytes[bytes.length-4] ^= 1; return bytes; }

    @Test void t13_1_invalidCrcIsQuarantined() throws Exception {
        byte[] corrupt = broken(entry(Log.CHARACTER,1));
        append(corrupt);
        assertThrows(IOException.class,this::replay);
        forensic(recovery.store.main,corrupt);
        assertEquals(List.of(),writes());
    }

    @Test void t14_1_partialTailReplaysPrefix() throws Exception {
        append(entry(Log.CHARACTER,1),entry(Log.CHARACTER,2),Arrays.copyOf(entry(Log.CHARACTER,3),46));
        replay();
        assertEquals(List.of(1,2),writes());
        logged(Level.WARNING,"EOF");
        assertEquals(2,ledgerRows().size());
    }

    @Test void t15_a_repeatedReplay() throws Exception {
        append(entry(Log.CHARACTER,1));
        replay();
        replay();
        assertEquals(List.of(1),writes());
        assertEquals(1,ledgerRows().size());
    }

    @Test void t15_b_tiedAndDecreasingSequence() throws Exception {
        for (int invalid : List.of(5,4)) {
            Files.write(recovery.store.main,file(Log.CHARACTER,2,first,entry(Log.CHARACTER,5),entry(Log.CHARACTER,invalid)));
            assertThrows(IOException.class,this::replay);
            assertFalse(blobs(recovery.store.main).isEmpty());
            logged(Level.SEVERE,"sequence order");
            assertTrue(writes().isEmpty());
        }
    }

    @Test void t15_c_preserveSequenceAndSidecarAcrossCompaction() throws Exception {
        Path main = recovery.store.main;
        byte[] fifth = entry(Log.CHARACTER,5);
        Files.write(main,file(Log.CHARACTER,2,first,entry(Log.CHARACTER,4),fifth));
        Files.delete(recovery.store.sibling(".seq"));
        addLedger(record(4,4,2004));
        reopen();
        recovery.compactApplied(ledger);
        assertArrayEquals(fifth,recovery.store.active().image().frames().getFirst().raw());
        assertTrue(recovery.export(data(6,3000)).recoveryExportSucceeded());
        assertEquals(6,recovery.store.active().image().frames().getLast().sequence());
        replay();
        assertEquals(List.of(5,6),writes());
        reopen();
        assertTrue(recovery.export(data(7,4000)).recoveryExportSucceeded());
        assertEquals(7,recovery.store.active().image().frames().getFirst().sequence());
        Path sidecar = Path.of(main + ".seq");
        byte[] valid = Files.readAllBytes(sidecar);
        assertEquals(19,valid.length);
        Path tmp = Path.of(sidecar + ".tmp");
        Files.write(tmp,new byte[]{42});
        reopen();
        assertFalse(Files.exists(tmp));
        for (int at : List.of(0,4,12,13,18)) {
            byte[] corrupt = valid.clone(); corrupt[at] ^= 1;
            Files.write(sidecar,corrupt);
            Files.write(tmp,valid);
            assertThrows(IOException.class,this::reopen);
            forensic(sidecar,corrupt);
            assertTrue(Files.exists(tmp));
        }
        Files.write(sidecar,Arrays.copyOf(valid,18));
        assertThrows(IOException.class,this::reopen);
        var b = ByteBuffer.wrap(valid); b.putLong(5,-1); b.putInt(13,crc(valid,4,9));
        Files.write(sidecar,valid);
        assertThrows(IOException.class,this::reopen);
        b.putLong(5,Long.MAX_VALUE); b.putInt(13,crc(valid,4,9));
        Files.write(sidecar,valid);
        reopen();
        byte[] unchanged = Files.readAllBytes(main);
        assertFalse(recovery.export(data(8,4500)).recoveryExportSucceeded());
        assertArrayEquals(unchanged,Files.readAllBytes(main));
        logged(Level.SEVERE,"[DATA_RECOVERY_UNSAFE]");
    }

    @Test void t18_1_exportFailureFlagsAffectedUuid() throws Exception {
        io.denied = recovery.store.main;
        assertFalse(recovery.export(data(3,3000)).recoveryExportSucceeded());
        logged(Level.SEVERE,"[DATA_RECOVERY_UNSAFE]");
        logged(Level.SEVERE,player.toString());
        io.denied = null;
        var ambiguous = data(3,3000);
        ambiguous.setGuildId("\0");
        assertFalse(recovery.export(ambiguous).recoveryExportSucceeded());
        assertTrue(recovery.store.active().image().frames().isEmpty());
    }

    @Test void t19_1_cleanupRequiresCommit() throws Exception {
        append(entry(Log.CHARACTER,1));
        sql("CREATE TABLE parent(id INTEGER PRIMARY KEY)");
        sql("CREATE TABLE child(id INTEGER REFERENCES parent(id) DEFERRABLE INITIALLY DEFERRED)");
        sql("PRAGMA foreign_keys=ON");
        sql("CREATE TRIGGER fail_commit AFTER INSERT ON players BEGIN INSERT INTO child VALUES(42); END");
        byte[] source = Files.readAllBytes(recovery.store.main);
        assertThrows(SQLException.class,this::replay);
        assertEquals(List.of(),writes());
        assertArrayEquals(source,Files.readAllBytes(recovery.store.main));
        assertTrue(ledgerRows().isEmpty());
        sql("DROP TRIGGER fail_commit");
        replay();
        assertEquals(List.of(1),writes());
        assertTrue(recovery.store.active().image().frames().isEmpty());
    }

    void commitWindow(String boundary, int ledgerAtCrash, int restarts) throws Exception {
        append(entry(Log.CHARACTER,1));
        io.crash = boundary;
        assertThrows(IOException.class,this::replay);
        assertEquals(List.of(1),writes());
        assertEquals(ledgerAtCrash,ledgerRows().size());
        assertEquals(1,recovery.store.active().image().frames().size());
        for (int i = 0; i < restarts; i++) {
            db.close();
            db = new org.sqlite.JDBC().connect("jdbc:sqlite:" + dir.resolve("game.db"),new Properties());
            reopen();
            replay();
            assertEquals(List.of(1),writes());
            assertEquals(1,ledgerRows().size());
            assertTrue(recovery.store.active().image().frames().isEmpty());
        }
    }
    @Test void t28_a_1_commitBeforeLedger() throws Exception { commitWindow("after-sqlite-commit",0,1); }
    @Test void t28_b_1_ledgerBeforeCleanup() throws Exception { commitWindow("after-ledger-append",1,1); }
    @Test void t28_c_1_successiveRestarts() throws Exception { commitWindow("after-sqlite-commit",0,3); }

    @Test void t29_1_equalTimestampDifferentPayload() throws Exception {
        append(record(1,10,5000).raw()); replay();
        var other = record(2,12,5000);
        append(other.raw());
        assertThrows(IOException.class,this::replay);
        assertEquals(List.of(10),writes());
        forensic(recovery.store.main,other.raw());
        assertEquals(1,recovery.store.active().image().frames().size());
    }

    @Test void t30_a_salvageOnlyVerifiedThirdFrame() throws Exception {
        byte[] corrupt = broken(entry(Log.CHARACTER,2));
        append(entry(Log.CHARACTER,1),corrupt,entry(Log.CHARACTER,3));
        replay();
        assertEquals(List.of(1,3),writes());
        forensic(recovery.store.main,corrupt);
        assertEquals(2,ledgerRows().size());
    }

    void invalidRescan(byte[] candidate) throws Exception {
        Files.write(recovery.store.main,file(Log.CHARACTER,1,ZERO,entry(Log.CHARACTER,1),broken(entry(Log.CHARACTER,2)),candidate));
        assertThrows(IOException.class,this::replay);
        forensic(recovery.store.main,candidate);
        assertTrue(writes().isEmpty());
    }
    @Test void t30_n1_noiseMarker() throws Exception { invalidRescan(new byte[]{(byte)0xa5,0x5a,99,1}); }
    @Test void t30_n2_crcValidIdentityMismatch() throws Exception {
        byte[] wrong = entry(Log.CHARACTER,3);
        wrong[42] ^= 1;
        ByteBuffer.wrap(wrong).putInt(wrong.length-6,crc(wrong,2,wrong.length-8));
        invalidRescan(wrong);
    }
    @Test void t30_n3_invalidPayloadOrSequence() throws Exception {
        invalidRescan(entry(Log.CHARACTER,1));
        byte[] wrong = entry(Log.CHARACTER,3);
        String payload = new String(wrong,63,wrong.length-69,java.nio.charset.StandardCharsets.UTF_8);
        byte[] replacement = payload.replace("created_at=1000","created_at=0000").getBytes(java.nio.charset.StandardCharsets.UTF_8);
        System.arraycopy(replacement,0,wrong,63,replacement.length);
        ByteBuffer.wrap(wrong).putInt(wrong.length-6,crc(wrong,2,wrong.length-8));
        invalidRescan(wrong);
    }

    @Test void t37_1_identicalLedgerDuplicates() throws Exception {
        var f = record(1,4,2000);
        addLedger(f); addLedger(f);
        ledger.compact();
        logged(Level.WARNING,"Duplicate");
        assertEquals(1,ledgerRows().size());
        assertTrue(ledgerRows().getFirst().matches(f));
    }
    @Test void t37_2_conflictingLedgerEntries() throws Exception {
        var f = record(1,4,2000);
        append(f.raw()); addLedger(f);
        Frame other = record(1,5,2000);
        addLedger(other);
        assertThrows(IOException.class,this::replay);
        forensic(ledger.store.main,other.ledger(clock.millis()));
        assertTrue(writes().isEmpty());
    }
    @Test void t37_3_orderIndependentLedgerAndClockAnomaly() throws Exception {
        var one = record(1,1,2000); var two = record(2,2,3000);
        append(one.raw(),two.raw()); addLedger(two); addLedger(one);
        replay();
        assertTrue(writes().isEmpty());
        append(record(3,3,4000).raw(),record(4,4,3500).raw());
        assertThrows(IOException.class,this::replay);
        forensic(recovery.store.main,record(4,4,3500).raw());
        assertTrue(writes().isEmpty());
        for (long[] times : List.of(new long[]{311000,311001},new long[]{5000,311000},
                new long[]{999,1000},new long[]{5000,-295001})) {
            byte[] anomalous = character(UUID.randomUUID(),1,data(1,times[0]),times[1]);
            Files.write(recovery.store.main,file(Log.CHARACTER,1,ZERO,anomalous));
            assertThrows(IOException.class,this::replay);
            forensic(recovery.store.main,anomalous);
            assertTrue(writes().isEmpty());
        }
    }
    @Test void t37_4_orphanLedgerEntrySurvivesCleanup() throws Exception {
        append(entry(Log.CHARACTER,1)); replay(); records.clear(); reopen(); replay();
        assertEquals(1,ledgerRows().size());
        assertTrue(records.stream().noneMatch(r -> r.getLevel().intValue() >= Level.WARNING.intValue()));
    }
    @Test void t38_f1_compactedLedgerLookupByIdentity() throws Exception {
        Frame one = record(1,1,2000), two = record(2,2,3000);
        addLedger(two); addLedger(one); ledger.compact();
        append(one.raw(),two.raw()); reopen(); replay();
        assertTrue(writes().isEmpty());
        assertTrue(recovery.store.active().image().frames().isEmpty());
        assertEquals(List.of(two.id(),one.id()),ledgerRows().stream().map(Frame::id).toList());
    }

    @Test void t38_f2_compactedLedgerConflictsWithSource() throws Exception {
        addLedger(record(1,5,2000)); ledger.compact();
        Frame other = record(1,6,2000);
        append(other.raw());
        assertThrows(IOException.class,this::replay);
        forensic(recovery.store.main,other.raw());
        assertTrue(writes().isEmpty());
    }

    @Test void t38_f3_compactedLedgerMiddleCorruption() throws Exception {
        for (int i = 1; i <= 3; i++) addLedger(record(i,i,2000 + i));
        ledger.compact();
        byte[] bytes = Files.readAllBytes(ledger.store.main);
        bytes[HEADER + 61 + 55] ^= 1;
        Files.write(ledger.store.main,bytes);
        append(entry(Log.CHARACTER,1));
        assertThrows(IOException.class,this::replay);
        forensic(ledger.store.main,Arrays.copyOfRange(bytes,HEADER + 61,bytes.length));
        assertTrue(writes().isEmpty());
    }

    @Test void t37_5_partialTailAndCorruptMiddle() throws Exception {
        append(entry(Log.CHARACTER,1));
        io.crash = "after-sqlite-commit";
        assertThrows(IOException.class,this::replay);
        Files.write(ledger.store.main,Arrays.copyOf(entry(Log.LEDGER,1),31),StandardOpenOption.APPEND);
        replay();
        logged(Level.WARNING,"EOF");
        assertEquals(List.of(1),writes());
        byte[] corrupt = broken(entry(Log.LEDGER,2));
        Files.write(ledger.store.main,join(corrupt,entry(Log.LEDGER,3)),StandardOpenOption.APPEND);
        assertThrows(IOException.class,this::replay);
        logged(Level.SEVERE,"Quarantine");
        assertFalse(blobs(ledger.store.main).isEmpty());
        assertEquals(List.of(1),writes());
    }
}

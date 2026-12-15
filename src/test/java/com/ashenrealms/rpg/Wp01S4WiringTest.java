package com.ashenrealms.rpg;

import com.ashenrealms.rpg.character.*;
import com.ashenrealms.rpg.character.recovery.CharacterRecoveryLog;
import com.ashenrealms.rpg.database.*;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.resources.*;
import com.ashenrealms.rpg.stats.*;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.channels.*;
import java.nio.file.*;
import java.sql.*;
import java.time.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;
import java.util.logging.*;
import java.util.zip.CRC32;

import static com.ashenrealms.rpg.database.DatabaseManager.ShutdownState.*;
import static java.util.concurrent.TimeUnit.SECONDS;
import static org.junit.jupiter.api.Assertions.*;

@Timeout(25)
class Wp01S4WiringTest {
    @TempDir Path dir;
    final UUID a = new UUID(0,1), b = new UUID(0,2), c = new UUID(0,3);
    final CharacterRepository characters = new CharacterRepository();
    final ResourceRepository resources = new ResourceRepository();
    final StatManager stats = new StatManager(StatConfig.defaults(), RaceModifierRegistry.blueprintDefaults(),
            ClassModifierRegistry.blueprintDefaults());
    final Logger logger = Logger.getAnonymousLogger();
    final List<LogRecord> logs = new CopyOnWriteArrayList<>();
    DatabaseManager db;
    CharacterManager chars;
    ResourceManager res;

    @BeforeEach void start() throws Exception {
        logger.setUseParentHandlers(false);
        logger.addHandler(new Handler() {
            public void publish(LogRecord r) { logs.add(r); }
            public void flush() {}
            public void close() {}
        });
        startDatabase();
        chars = openCharacters(dir);
        res = resourceManager(3000);
        assertEquals(41,Files.size(mainFile()));
        assertFalse(Files.exists(dir.resolve("character_recovery.log.compact.state")));
        sql("CREATE TABLE audit(id TEXT, lvl INTEGER)");
        sql("CREATE TRIGGER record_write AFTER UPDATE ON players BEGIN INSERT INTO audit VALUES(new.uuid,new.level); END");
    }

    void startDatabase() throws SQLException {
        db = new DatabaseManager(dir.resolve("game.db").toFile(),logger);
        db.initialize();
    }

    CharacterManager openCharacters(Path folder) throws Exception {
        return CharacterManager.open(db,characters,ProgressionRuleConfig.defaults(),logger,folder);
    }

    ResourceManager resourceManager(long now) {
        return new ResourceManager(ResourceMaxChangePolicy.CLAMP_CURRENT,db,resources,logger,
                Clock.fixed(Instant.ofEpochMilli(now), ZoneOffset.UTC), RetryPolicy.defaults(),
                new ResourceRecoveryLog(dir.resolve("resource_recovery.log"),logger));
    }

    @AfterEach void close() { if (db != null) db.shutdown(); }
    Path mainFile() { return dir.resolve("character_recovery.log"); }
    Path ledgerFile() { return dir.resolve("character_recovery_applied.log"); }
    void sql(String sql) throws SQLException {
        db.executeSyncWithTimeout(conn -> { try (var s = conn.createStatement()) { s.execute(sql); } return null; },1000);
    }
    int scalar(String sql) throws SQLException {
        return db.executeSyncWithTimeout(conn -> {
            try (var s = conn.createStatement(); var rows = s.executeQuery(sql)) {
                assertTrue(rows.next()); return rows.getInt(1);
            }
        },1000);
    }
    CharacterData data(UUID id, String name, int level, long updated) {
        var d = CharacterData.createNew(id,name,Race.HUMAN,1,1);
        d.setLevel(level); d.setUpdatedAt(updated);
        return d;
    }
    void insert(CharacterData d) throws SQLException {
        boolean inserted = db.executeSyncWithTimeout(conn -> characters.insert(conn,d),1000);
        assertTrue(inserted);
    }
    CharacterData row(UUID id) throws SQLException {
        return db.executeSyncWithTimeout(conn -> characters.findByUuid(conn,id).orElseThrow(),1000);
    }
    void load(CharacterData d) {
        chars.loadPlayer(d.getUuid(),d.getUsername()).join().orElseThrow();
    }
    void failCharacter(UUID id) throws SQLException {
        sql("CREATE TRIGGER refuse_player BEFORE UPDATE ON players WHEN new.uuid='"+id+
                "' BEGIN SELECT RAISE(ABORT,'injected character write failure'); END");
    }
    void failResources() throws SQLException {
        sql("CREATE TRIGGER refuse_resources BEFORE INSERT ON character_resources BEGIN SELECT RAISE(ABORT,'resource write failure'); END");
    }
    ShutdownResult stop() {
        return PluginShutdown.stop(() -> {},db,res::flushForShutdown,chars::flushForShutdown,logger,2000,250,250);
    }
    void dirtyResource(UUID id) throws SQLException {
        var d = row(id);
        var max = stats.recalculate(d);
        res.loadOrInitializeAsync(id,max,true).join();
        assertEquals(ResourceOperationResult.SUCCESS,res.consume(id,ResourceType.HP,7));
        assertTrue(res.isDirty(id));
    }
    void assertExported(ShutdownResult result, boolean exported) {
        assertTrue(result.workerTerminatedCleanly()); assertTrue(result.connectionClosedCleanly());
        assertFalse(result.isClean()); assertFalse(result.flushSucceeded());
        assertEquals(exported,result.recoveryExportSucceeded());
        assertEquals(TERMINATED,db.getShutdownState());
        assertSame(result,db.shutdown());
    }
    void ledger(UUID... ids) throws IOException {
        // ARCL is append-only here. Read the character UUID in each 61-byte record.
        byte[] raw = Files.readAllBytes(ledgerFile());
        assertEquals(41+61*ids.length,raw.length);
        var bytes = ByteBuffer.wrap(raw);
        for (int i=0; i<ids.length; i++) {
            bytes.position(41+61*i+19);
            assertEquals(ids[i],new UUID(bytes.getLong(),bytes.getLong()));
        }
    }
    void assertQuarantined(Path source) throws IOException {
        try (var entries = Files.list(source.getParent())) {
            var events = entries.filter(p -> p.getFileName().toString().startsWith(source.getFileName()+".quarantine.")
                    && p.toString().endsWith(".events.log")).toList();
            assertFalse(events.isEmpty());
            for (var event : events) {
                assertFalse(Files.readString(event).isBlank());
                assertTrue(Files.size(Path.of(event.toString().replace(".events.log",""))) > 0);
            }
        }
        assertTrue(logs.stream().anyMatch(r -> r.getLevel()==Level.SEVERE && r.getMessage().contains("Quarantine")));
    }
    void append(CharacterData d) throws IOException {
        assertTrue(new CharacterRecoveryLog(dir,logger).export(d).recoveryExportSucceeded());
    }
    void assertCleaned() throws IOException {
        assertEquals(41+45,Files.size(mainFile()),"compacted header + footer, zero ARCR frames");
    }

    @Test void t05_1_bothFailuresPreserveState() throws Exception {
        var d = data(a,"a",3,1000); insert(d); load(d); dirtyResource(a);
        failCharacter(a); failResources();
        assertExported(stop(),true);
        assertTrue(chars.getCached(a).isPresent()); assertTrue(res.isDirty(a));
        assertTrue(Files.size(mainFile())>41);
        assertTrue(Files.readString(dir.resolve("resource_recovery.log")).contains(a.toString()));
    }

    @Test void t09_1_restartRestoresOnlyNewerResources() throws Exception {
        res = resourceManager(1000);
        for (UUID id : List.of(a,b)) {
            var d=data(id,id.toString(),1,100); insert(d); dirtyResource(id);
        }
        // Rows predate the snapshots collected by this shutdown.
        sql("UPDATE character_resources SET updated_at=900");
        double expected=res.getCurrent(a,ResourceType.HP);
        failResources(); assertExported(stop(),true);
        startDatabase(); sql("DROP TRIGGER refuse_resources");
        sql("UPDATE character_resources SET updated_at=2000,current_hp=2 WHERE uuid='"+b+"'");
        res=resourceManager(4000); res.restoreShutdownSnapshots(); res.restoreShutdownSnapshots();
        for (UUID id : List.of(a,b)) res.loadOrInitializeAsync(id,stats.recalculate(row(id)),true).join();
        assertEquals(expected,res.getCurrent(a,ResourceType.HP));
        assertEquals(2,res.getCurrent(b,ResourceType.HP));
        assertEquals(2000,scalar("SELECT updated_at FROM character_resources WHERE uuid='"+b+"'"));
    }

    @Test void t10_1_cancelTimerBeforeDrain() throws Exception {
        var d=data(a,"a",1,1); insert(d); load(d); dirtyResource(a);
        var started=new CountDownLatch(1); var release=new CountDownLatch(1);
        var blocker=db.runAsync(conn -> { started.countDown(); await(release); });
        await(started);
        var submissions=new AtomicInteger();
        var timer=new AtomicReference<Runnable>(() -> { submissions.incrementAndGet(); res.flushDirtyAsync(); });
        timer.get().run();
        var loading=chars.loadPlayer(a,"a"); var unloading=chars.unloadPlayer(a);
        var cancelled=new CountDownLatch(1);
        var stopped=CompletableFuture.supplyAsync(() -> PluginShutdown.stop(() -> {
            timer.set(null); cancelled.countDown();
        },db,res::flushForShutdown,chars::flushForShutdown,logger,3000,100,100));
        try {
            await(cancelled);
            long end=System.nanoTime()+SECONDS.toNanos(2);
            while (db.getShutdownState()!=DRAINING && System.nanoTime()<end) Thread.onSpinWait();
            assertEquals(DRAINING,db.getShutdownState());
            for (int i=0; i<10; i++) { Runnable tick=timer.get(); if(tick!=null) tick.run(); }
        } finally { release.countDown(); }
        assertTrue(stopped.get(4,SECONDS).isClean());
        CompletableFuture.allOf(blocker,loading,unloading).get(1,SECONDS);
        assertEquals(1,submissions.get());
    }
    private static void await(CountDownLatch latch) {
        try { assertTrue(latch.await(4,SECONDS)); }
        catch (InterruptedException ex) { throw new AssertionError(ex); }
    }

    @Test void t11_1_failedCharacterFlushReplayedBeforeLoad() throws Exception {
        var d=data(a,"a",15,1000); d.setXp(420); insert(d); load(d);
        sql("UPDATE players SET level=1,xp=0"); failCharacter(a);
        assertExported(stop(),true);
        startDatabase(); sql("DROP TRIGGER refuse_player"); chars=openCharacters(dir);
        var restored=chars.loadPlayer(a,"a").join().orElseThrow();
        assertEquals(15,restored.getLevel()); assertEquals(420,row(a).getXp());
        ledger(a); assertCleaned();
    }

    @Test void t12_1_survivingWorkerIsSoleCloseOwner() throws Exception {
        var d=data(a,"a",6,1000); insert(d); load(d); sql("UPDATE players SET level=2");
        dirtyResource(a); sql("DELETE FROM audit");
        sql("CREATE TRIGGER resource_write AFTER UPDATE ON character_resources BEGIN INSERT INTO audit VALUES(new.uuid,-1); END");
        sql("CREATE TRIGGER resource_insert AFTER INSERT ON character_resources BEGIN INSERT INTO audit VALUES(new.uuid,-1); END");
        var started=new CountDownLatch(1); var release=new CountDownLatch(1);
        var completed=new AtomicBoolean(); var coordinatorCloses=new AtomicInteger();
        var workerCloses=new AtomicInteger(); var snapshots=new AtomicInteger();
        db.setConnectionCloseActionForTest(conn -> {
            if (Thread.currentThread().getName().equals(DatabaseManager.WORKER_THREAD_NAME)) workerCloses.incrementAndGet();
            else coordinatorCloses.incrementAndGet();
            conn.close();
        });
        var work=db.runAsync(conn -> {
            started.countDown();
            while (release.getCount()!=0) {
                try { if (!release.await(5,SECONDS)) throw new AssertionError("worker not released"); }
                catch (InterruptedException ignored) { /* already-admitted operation survives force drain */ }
            }
            assertEquals(6,chars.getCached(a).orElseThrow().getLevel());
            assertTrue(res.isDirty(a));
            assertTrue(characters.findByUuid(conn,a).isPresent());
            completed.set(true);
        });
        await(started);
        try {
            var result=PluginShutdown.stop(() -> {},db,() -> { snapshots.incrementAndGet(); return res.flushForShutdown(); },
                    () -> { snapshots.incrementAndGet(); return chars.flushForShutdown(); },logger,35,35,35);
            assertFalse(result.workerTerminatedCleanly()); assertFalse(result.recoveryExportSucceeded());
            assertFalse(result.connectionClosedCleanly()); assertEquals(SHUTDOWN_INCOMPLETE,db.getShutdownState());
            assertEquals(0,snapshots.get()); assertEquals(0,coordinatorCloses.get()); assertFalse(completed.get());
            assertEquals(41,Files.size(mainFile()));
            assertTrue(db.isOwnershipHeld());
            var other=new DatabaseManager(dir.resolve("game.db").toFile(),logger);
            try { assertThrows(SQLException.class,other::initialize); } finally { other.shutdown(); }
            try (var channel=FileChannel.open(dir.resolve("game.db.lock"),StandardOpenOption.WRITE)) {
                assertThrows(OverlappingFileLockException.class,channel::tryLock);
            }
            assertTrue(logs.stream().anyMatch(r -> r.getLevel()==Level.SEVERE && r.getMessage().contains("[DATA_RECOVERY_UNSAFE]")));
        } finally { release.countDown(); }
        work.get(2,SECONDS);
        assertTrue(completed.get()); assertEquals(1,workerCloses.get()); assertFalse(db.isOwnershipHeld());
        startDatabase();
        assertEquals(0,scalar("SELECT count(*) FROM audit"),"final character and resource writes");
        assertEquals(3000,scalar("SELECT updated_at FROM character_resources"));
    }

    private static byte[] canonicalPayload(byte[] singleRecordLog) {
        int frame = 41;
        int payloadLength = ByteBuffer.wrap(singleRecordLog).getInt(frame + 59);
        assertEquals(frame + 69 + payloadLength, singleRecordLog.length);
        return Arrays.copyOfRange(singleRecordLog, frame + 63, frame + 63 + payloadLength);
    }

    private void verifyMatchingSnapshot(CharacterData snapshot) throws Exception {
        Path reference = Files.createDirectory(dir.resolve("sqlite-reference"));
        assertTrue(new CharacterRecoveryLog(reference,logger).export(row(a)).recoveryExportSucceeded());
        byte[] expected = canonicalPayload(Files.readAllBytes(reference.resolve(mainFile().getFileName())));
        byte[] actual = canonicalPayload(Files.readAllBytes(mainFile()));
        assertArrayEquals(expected,actual,"All twelve canonical fields, including updated_at");
        openCharacters(dir);
        assertEquals(0,scalar("SELECT count(*) FROM audit"));
        assertEquals(snapshot.getUpdatedAt(),row(a).getUpdatedAt());
        assertEquals(snapshot.getLevel(),row(a).getLevel());
        ledger(a);
        assertCleaned();
    }

    @Test void t16_a_identicalSnapshotAt2000() throws Exception {
        var snapshot = data(a,"SameSnapshot",12,2000);
        insert(snapshot);
        append(snapshot.copy());
        verifyMatchingSnapshot(snapshot);
    }

    @Test void t17_b_distinctWriteTimeWithIdenticalPayloadAt1000() throws Exception {
        var snapshot = data(a,"WrittenLater",15,1000);
        insert(snapshot);
        append(snapshot.copy());
        // A valid historical frame written at 1250. Only write-time metadata and its frame CRC change.
        byte[] raw = Files.readAllBytes(mainFile());
        ByteBuffer frame = ByteBuffer.wrap(raw);
        int firstFrame = 41;
        frame.putLong(firstFrame + 51,1250L);
        CRC32 checksum = new CRC32();
        checksum.update(raw,firstFrame + 2,raw.length - firstFrame - 8);
        frame.putInt(raw.length - 6,(int)checksum.getValue());
        Files.write(mainFile(),raw);
        verifyMatchingSnapshot(snapshot);
    }

    @Test void t16_b_olderPayloadQuarantined() throws Exception {
        insert(data(a,"a",2,2000)); append(data(a,"a",1,1000));
        byte[] source=Files.readAllBytes(mainFile());
        assertThrows(SQLException.class,() -> openCharacters(dir));
        assertArrayEquals(source,Files.readAllBytes(mainFile())); assertQuarantined(mainFile());
        assertEquals(2000,row(a).getUpdatedAt()); assertEquals(2,row(a).getLevel());
        assertEquals(0,scalar("SELECT count(*) FROM audit")); ledger();
    }
    @Test void t17_a_newerPayloadHeuristicallyApplied() throws Exception {
        insert(data(a,"a",1,1000)); append(data(a,"a",12,2000)); openCharacters(dir);
        assertEquals(2000,row(a).getUpdatedAt()); assertEquals(12,row(a).getLevel());
        assertEquals(1,scalar("SELECT count(*) FROM audit")); ledger(a); assertCleaned();
    }

    @Test void t17_c_appliedLedgerHitNeverReadsPlayers() throws Exception {
        insert(data(a,"a",1,1000)); append(data(a,"a",2,2000));
        Path crash=Files.createDirectory(dir.resolve("ledger-before-cleanup"));
        Files.copy(mainFile(),crash.resolve(mainFile().getFileName()));
        openCharacters(dir);
        Files.copy(ledgerFile(),crash.resolve(ledgerFile().getFileName()));
        sql("DELETE FROM audit");
        sql("CREATE TEMP VIEW players AS SELECT * FROM nonexistent_replay_read_sentinel");
        assertThrows(SQLException.class,() -> scalar("SELECT count(*) FROM players"));
        openCharacters(crash);
        sql("DROP VIEW temp.players");
        assertEquals(0,scalar("SELECT count(*) FROM audit"));
        assertEquals(86,Files.size(crash.resolve(mainFile().getFileName())));
    }
    @Test void t17_d_clockAnomalyBlocksReplay() throws Exception {
        insert(data(a,"a",1,1000)); append(data(a,"a",15,System.currentTimeMillis()+SECONDS.toMillis(600)));
        assertThrows(SQLException.class,() -> openCharacters(dir));
        assertQuarantined(mainFile()); assertEquals(1,row(a).getLevel());
        assertEquals(0,scalar("SELECT count(*) FROM audit")); ledger();
    }

    void partial(boolean exportFails) throws Exception {
        int lvl=10;
        for(UUID id : List.of(a,b,c)) {
            var d=data(id,id.toString(),++lvl,1000);
            insert(d); load(d);
        }
        dirtyResource(a); sql("UPDATE players SET level=1"); sql("DELETE FROM audit"); failCharacter(c);
        if(exportFails) {
            // Portable IOException on both Windows and POSIX, even with administrator privileges.
            Files.move(mainFile(),dir.resolve("original-arcr")); Files.createDirectory(mainFile());
        }
        assertExported(stop(),!exportFails);
        assertFalse(res.hasActiveEntry(a));
        for(UUID id : List.of(a,b,c)) assertTrue(chars.getCached(id).isPresent());
        if(exportFails) {
            assertTrue(logs.stream().anyMatch(r -> r.getLevel()==Level.SEVERE && r.getMessage().contains("[DATA_RECOVERY_UNSAFE]")
                    && List.of(a,b,c).stream().allMatch(id -> r.getMessage().contains(id.toString()))));
        }
        startDatabase();
        assertEquals(2,scalar("SELECT count(*) FROM audit"));
        assertEquals(11,row(a).getLevel()); assertEquals(12,row(b).getLevel()); assertEquals(1,row(c).getLevel());
        sql("DROP TRIGGER refuse_player"); sql("DELETE FROM audit");
    }
    void repairedPartial() throws Exception {
        partial(false); openCharacters(dir);
        assertEquals(1,scalar("SELECT count(*) FROM audit"));
        assertEquals(1,scalar("SELECT count(*) FROM audit WHERE id='"+c+"'"));
        assertEquals(13,row(c).getLevel()); ledger(a,b,c); assertCleaned();
    }
    @Test void t31_a_resourcesClearedAndCharacterExported() throws Exception { repairedPartial(); }
    @Test void t31_b_resourcesClearedButCharacterExportFailed() throws Exception { partial(true); }
    @Test void t36_a_partialRowsReplayOnlyC() throws Exception { repairedPartial(); }
    @Test void t36_b_ambiguousCRemainsForReview() throws Exception {
        partial(false); sql("UPDATE players SET updated_at="+(System.currentTimeMillis()+60000)+" WHERE uuid='"+c+"'");
        sql("DELETE FROM audit"); byte[] source=Files.readAllBytes(mainFile());
        assertThrows(SQLException.class,() -> openCharacters(dir)); assertQuarantined(mainFile());
        assertEquals(0,scalar("SELECT count(*) FROM audit")); assertEquals(1,row(c).getLevel());
        ledger(a,b); assertArrayEquals(source,Files.readAllBytes(mainFile()));
    }
    @Test void t36_c_partialRowsAndExportIoFailure() throws Exception { partial(true); }
}

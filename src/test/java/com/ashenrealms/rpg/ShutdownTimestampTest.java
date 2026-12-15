package com.ashenrealms.rpg;

import com.ashenrealms.rpg.character.*;
import com.ashenrealms.rpg.database.*;
import com.ashenrealms.rpg.race.Race;
import org.junit.jupiter.api.io.TempDir;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import java.nio.file.*;
import java.time.*;
import java.util.UUID;
import java.util.logging.Logger;
import static org.junit.jupiter.api.Assertions.*;

class ShutdownTimestampTest {
    @TempDir Path dir;
    static final class SteppingClock extends Clock {
        final long step;
        int reads;
        SteppingClock(long step){this.step=step;}
        public ZoneId getZone(){return ZoneOffset.UTC;}
        public Clock withZone(ZoneId zone){return this;}
        public Instant instant(){return Instant.ofEpochMilli(millis());}
        public long millis(){return 10000L + step * reads++;}
    }

    @ParameterizedTest @ValueSource(longs={0,1,500})
    void onlyFailedRowReplays(long delta) throws Exception {
        Logger logger=Logger.getAnonymousLogger();
        var clock=new SteppingClock(delta);
        var repository=new CharacterRepository(clock);
        var file=dir.resolve("fixture.db").toFile();
        var db=new DatabaseManager(file, DatabaseManager.identityMigrations(),logger);
        var saved=new UUID(0,1);
        var rejected=new UUID(0,2);
        try {
            db.initialize();
            var cm=CharacterManager.open(db,repository,null,logger,dir);
            for(var id:java.util.List.of(saved,rejected)){
                var row=CharacterData.createNew(id,"QA"+id.getLeastSignificantBits(),Race.HUMAN,1,1);
                row.setLevel(11);row.setUpdatedAt(1000);
                assertTrue(db.forCharacter(id,c->repository.insert(c,row)).join());
                assertEquals(1,cm.loadPlayer(id,row.getUsername()).join().orElseThrow().generation());
            }
            db.executeSyncWithTimeout(c->{
                try(var s=c.createStatement()){
                    s.execute("CREATE TRIGGER reject_one BEFORE UPDATE ON players WHEN new.uuid='"+rejected+"' BEGIN SELECT RAISE(ABORT,'fixture'); END");
                }return null;
            },2000);
            clock.reads=0;
            var result=PluginShutdown.stop(()->{},db,ShutdownResult.FlushResult::persisted,
                    cm::flushForShutdown,logger,2000,250,250);
            assertTrue(result.recoveryExportSucceeded());
        } finally {db.shutdown();}
        var next=new DatabaseManager(file,DatabaseManager.identityMigrations(),logger);
        try {
            next.initialize();
            long first=next.executeSyncWithTimeout(c->repository.findByUuid(c,saved).orElseThrow().getUpdatedAt(),2000);
            long other=next.executeSyncWithTimeout(c->repository.findByUuid(c,rejected).orElseThrow().getUpdatedAt(),2000);
            byte[] original=Files.readAllBytes(dir.resolve("character_recovery.log"));
            long stamp=java.nio.ByteBuffer.wrap(original).getLong(41+43);
            System.out.printf("step=%d reads=%d saved=%d rejected=%d export=%d%n",delta,clock.reads,first,other,stamp);
            assertEquals(1000,other);
            assertEquals(10000,stamp);
            next.executeSyncWithTimeout(c->{
                try(var s=c.createStatement()){
                    s.execute("DROP TRIGGER reject_one");
                    s.execute("CREATE TABLE seen(id TEXT)");
                    s.execute("CREATE TRIGGER audit_update AFTER UPDATE ON players BEGIN INSERT INTO seen VALUES(new.uuid); END");
                }return null;
            },2000);
            CharacterManager.open(next,repository,null,logger,dir);
            assertEquals(stamp,first);
            assertEquals(stamp,(long)next.executeSyncWithTimeout(c->repository.findByUuid(c,rejected).orElseThrow().getUpdatedAt(),2000));
            assertEquals(rejected.toString(),next.executeSyncWithTimeout(c->{
                try(var s=c.createStatement();var rows=s.executeQuery("SELECT group_concat(id) FROM seen")){
                    assertTrue(rows.next());return rows.getString(1);
                }
            },2000));
        } finally {next.shutdown();}
    }
}

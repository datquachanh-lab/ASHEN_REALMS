package com.ashenrealms.rpg.database;

import java.nio.file.Path;
import java.util.*;
import java.util.concurrent.CompletionException;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

class HuntMessageReceiptTest {
    final ValtheraHuntShareTest fixture=new ValtheraHuntShareTest();
    @BeforeEach void open(@TempDir Path dir)throws Exception { fixture.open(dir); }
    @AfterEach void close(){fixture.close();}

    @Test void sharesAreThePersistedAmountsAndReplayIsSilent(){
        var hunt=fixture.wolf();
        var group=List.of(fixture.peer(1),fixture.peer(2));
        var paid=fixture.service.settleWithShares(hunt,null,group).join();
        assertTrue(hunt.matches(paid.finisher()));
        assertTrue(paid.finisher().creditedNow());
        assertEquals(2,paid.shares().size());
        var recipients=new HashSet<UUID>();
        for(var share:paid.shares()){
            assertTrue(recipients.add(share.recipient()));
            assertEquals(1,share.generation());
            var entries=fixture.service.huntHistory(share.recipient(),share.generation()).join();
            assertEquals(1,entries.size());
            var entry=entries.getFirst();
            assertEquals(hunt.encounter(),entry.encounter());
            assertTrue(entry.shared());
            assertEquals(entry.xp(),share.xp());
            assertEquals(0,entry.gold());
            assertTrue(entry.materials().isEmpty());
        }
        assertEquals(Set.of(fixture.ids.get(1),fixture.ids.get(2)),recipients);
        var personal=fixture.service.huntHistory(hunt.owner(),1).join().getFirst();
        assertEquals(personal.gold(),paid.finisher().gold());
        assertEquals(personal.xp(),paid.finisher().xp());
        assertEquals(personal.materials(),paid.finisher().materials());
        var replay=fixture.service.settleWithShares(hunt,null,List.of(fixture.peer(3))).join();
        assertFalse(replay.finisher().creditedNow());
        assertTrue(replay.shares().isEmpty());
        assertEquals(0,fixture.xp(3));
    }

    @Test void noNoticeWhenOwnerReceiptRollsBackAfterShare() throws java.sql.SQLException {
        fixture.f.db.executeSync(c->{
            try(var s=c.createStatement()){
                s.execute("CREATE TEMP TRIGGER reject_owner BEFORE INSERT ON item_tx_ledger WHEN NEW.action='VALTHERA_MATERIALS_V1' BEGIN SELECT RAISE(ABORT,'reject owner'); END");
            }
            return null;
        });
        var sent=new AtomicInteger();
        var task=fixture.service.settleWithShares(fixture.wolf(),null,List.of(fixture.peer(1)))
                .thenAccept(paid->sent.incrementAndGet());
        assertTrue(assertThrows(CompletionException.class,task::join).getCause().toString().contains("reject owner"));
        assertEquals(0,sent.get());
        assertEquals(0,fixture.xp(1));
        assertTrue(fixture.service.huntHistory(fixture.ids.get(1),1).join().isEmpty());
    }
}

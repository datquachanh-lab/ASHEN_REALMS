package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.character.GuildManager;
import com.ashenrealms.rpg.character.GuildManager.*;
import java.nio.file.Path;
import java.util.UUID;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;
import static com.ashenrealms.rpg.character.GuildManager.Closure.*;
import static com.ashenrealms.rpg.character.GuildVault.Result.APPLIED;

class GuildClosureTest {
    final ValtheraGuildTest fixture=new ValtheraGuildTest();
    Member a,b;
    Guild guild;
    GuildManager service;

    @BeforeEach void init(@TempDir Path dir)throws Exception{
        fixture.init(dir);
        service=fixture.service;
        a=fixture.a;b=fixture.b;
        assertTrue(service.create(a,"Dawn").join());
        guild=GuildManager.parse(fixture.row(a).getGuildId());
    }
    @AfterEach void close(){fixture.close();}

    @Test void sameNameNewGuildCannotBeClosedFromOldPreview(){
        assertEquals(READY,service.inspectClosure(a,guild).join());
        assertEquals(1,service.list(a).join().size());
        assertTrue(service.leave(a,guild).join());
        assertTrue(service.create(a,"Dawn").join());
        assertFalse(service.leave(a,guild).join());
        assertEquals(UNVERIFIED,service.inspectClosure(a,guild).join());
        assertEquals(1,service.list(a).join().size());
    }
    @Test void newMemberAfterPreviewPreventsClosure(){
        var offer=service.invite(a,b,5);
        assertEquals(READY,service.inspectClosure(a,guild).join());
        assertTrue(service.accept(b,offer,6).join());
        assertEquals(UNVERIFIED,service.inspectClosure(b,guild).join());
        assertFalse(service.leave(a,guild).join());
        assertEquals(MEMBERS,service.inspectClosure(a,guild).join());
        assertEquals(2,service.list(a).join().size());
        assertTrue(service.leave(b,guild).join());
        assertEquals(READY,service.inspectClosure(a,guild).join());
    }
    @Test void depositAfterPreviewPreservesStockAndReceipt(){
        var vault=service.vault();
        var id="stone_t3";
        fixture.f.db.forGeneration(a.id(),a.generation(),c->{
            fixture.f.wallet.credit(c,a.id(),id,4);return null;
        }).join();
        var tx=UUID.randomUUID();
        assertEquals(READY,service.inspectClosure(a,guild).join());
        assertEquals(APPLIED,vault.move(tx,guild,a,a,true,id,4).join());
        assertFalse(service.leave(a,guild).join());
        assertEquals(STOCK,service.inspectClosure(a,guild).join());
        assertEquals(4L,vault.view(guild,a).join().get(id));
        assertEquals(tx,vault.history(guild,a,tx).join().getFirst().tx());
        assertEquals(APPLIED,vault.move(UUID.randomUUID(),guild,a,a,false,id,4).join());
        assertEquals(READY,service.inspectClosure(a,guild).join());
        assertTrue(service.leave(a,guild).join());
    }
    @Test void reconnectInvalidatesOldSession(){
        assertEquals(READY,service.inspectClosure(a,guild).join());
        fixture.f.manager.unloadPlayer(a.id(),a.session().sessionEpoch()).join();
        var next=fixture.load(0);
        assertEquals(UNVERIFIED,service.inspectClosure(a,guild).join());
        assertFalse(service.leave(a,guild).join());
        assertEquals(READY,service.inspectClosure(next,guild).join());
    }
}

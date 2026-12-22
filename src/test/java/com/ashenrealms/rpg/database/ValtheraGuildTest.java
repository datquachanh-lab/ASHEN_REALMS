package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.character.*;
import com.ashenrealms.rpg.character.GuildManager.Member;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;
import java.nio.file.Path;
import java.util.*;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraGuildTest {
    final ValtheraHuntShareTest fixture=new ValtheraHuntShareTest();
    final GenerationIdentityTest f=fixture.f;
    GuildManager service;
    Member a,b,c;
    Member load(int i){
        var id=fixture.ids.get(i);
        var session=f.manager.sessions().beginSession(id);
        var row=f.manager.loadPlayer(id,"QA"+i,session.sessionEpoch()).join().orElseThrow();
        return new Member(session,row.generation());
    }
    @BeforeEach void init(@TempDir Path dir)throws Exception{
        fixture.open(dir);service=new GuildManager(f.db,f.manager);a=load(0);b=load(1);c=load(2);
    }
    @AfterEach void close(){fixture.close();}
    CharacterData row(Member m){return f.manager.getCached(m.id()).orElseThrow();}
    @Test void reputationRequiresCurrentMembershipAndGeneration(){
        assertTrue(service.create(a,"ThấtGiới").join());
        var guild=GuildManager.parse(row(a).getGuildId());
        assertTrue(service.accept(b,service.invite(a,b,1),2).join());
        var sheet=service.reputation(b,guild).join();
        assertEquals(2,sheet.members());
        assertEquals(2,sheet.unpledged());
        assertTrue(sheet.factions().isEmpty());
        f.manager.unloadPlayer(b.id(),b.session().sessionEpoch()).join();
        assertEquals(sheet,service.reputation(a,guild).join());
        assertThrows(java.util.concurrent.CompletionException.class,()->service.reputation(b,guild).join());
        b=load(1);
        assertThrows(java.util.concurrent.CompletionException.class,()->service.reputation(c,guild).join());
        assertThrows(java.util.concurrent.CompletionException.class,()->service.reputation(new Member(b.session(),2),guild).join());
        assertTrue(service.leave(b).join());
        assertThrows(java.util.concurrent.CompletionException.class,()->service.reputation(b,guild).join());
        assertEquals(1,service.reputation(a,guild).join().members());
        f.manager.sessions().beginSession(a.id());
        assertThrows(java.util.concurrent.CompletionException.class,()->service.reputation(a,guild).join());
    }
    @Test void membershipSurvivesStaleSnapshotsAndBlocksReset()throws Exception{
        var old=row(b);
        assertTrue(service.create(a,"BìnhMinh").join());
        assertFalse(service.create(b,"bi\u0300nhminh").join());
        var offer=service.invite(a,b,1);
        assertNotNull(offer);
        assertFalse(service.accept(c,offer,2).join());
        assertTrue(service.accept(b,offer,3).join());
        var joined=row(b);
        assertEquals(row(a).getGuildId(),joined.getGuildId());
        assertNotNull(joined.getGuildId());
        f.db.supplyAsync(conn->f.players.updateBatch(conn,List.of(old))).join();
        assertEquals(2,service.list(a).join().size());
        assertFalse(service.leave(a).join());
        assertNull(service.invite(b,c,4));
        assertTrue(service.leave(b).join());
        assertFalse(service.accept(b,offer,6).join());
        assertTrue(f.db.forGeneration(b.id(),1,conn->f.players.update(conn,joined)).join());
        assertTrue(service.list(b).join().isEmpty());
        f.manager.unloadPlayer(a.id(),a.session().sessionEpoch()).join();
        var review=f.manager.reviewReset(a.id(),1).join();
        assertTrue(review.guildMember());assertTrue(review.blocked());
        var failure=assertThrows(java.util.concurrent.CompletionException.class,
                ()->f.manager.resetConfirmed(a.id(),1,review).join());
        assertEquals("Unresolved RPG ownership",failure.getCause().getMessage());
        assertEquals(5,f.scalar("SELECT count(*) FROM players"));
    }
    @Test void recycledNameHasDifferentAuthority(){
        assertTrue(service.create(a,"Aurora").join());
        var saved=row(a).getGuildId();
        var offer=service.invite(a,b,1);
        assertTrue(service.leave(a).join());
        assertTrue(service.create(a,"Aurora").join());
        assertNotEquals(saved,row(a).getGuildId());
        assertFalse(service.accept(b,offer,9).join());
        assertFalse(service.accept(c,service.invite(a,c,Integer.MAX_VALUE),Integer.MIN_VALUE+599).join());
    }
    @Test void expiredSessionAndLegacy(){
        assertNull(GuildManager.clean("A:B"));assertNull(GuildManager.clean("§6ABC"));
        assertNull(GuildManager.parse("legacy"));
        assertTrue(service.create(a,"Dawn").join());
        var offer=service.invite(a,b,4);
        f.manager.unloadPlayer(b.id(),b.session().sessionEpoch()).join();
        var next=load(1);
        assertFalse(service.accept(next,offer,6).join());
        assertFalse(service.accept(b,offer,6).join());
        assertNull(row(next).getGuildId());
    }
}

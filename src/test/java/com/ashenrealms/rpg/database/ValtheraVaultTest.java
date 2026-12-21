package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.character.*;
import com.ashenrealms.rpg.character.GuildManager.*;
import static com.ashenrealms.rpg.character.GuildVault.Result.*;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;
import java.nio.file.Path;
import java.util.*;
import java.util.concurrent.CompletionException;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraVaultTest {
    final ValtheraGuildTest x=new ValtheraGuildTest();
    GuildVault vault;
    Guild guild;
    Member boss,b,c;
    static final String ID="stone_t3";
    @BeforeEach void open(@TempDir Path dir)throws Exception{
        x.init(dir);
        vault=x.service.vault();boss=x.a;b=x.b;c=x.c;
        assertTrue(x.service.create(boss,"Dawn").join());
        guild=GuildManager.parse(x.row(boss).getGuildId());
        for(var m:List.of(b,c))assertTrue(x.service.accept(m,x.service.invite(boss,m,1),2).join());
        fund(b,10);
    }
    void fund(Member m,long qty){
        x.f.db.forGeneration(m.id(),m.generation(),db->{x.f.wallet.credit(db,m.id(),ID,qty);return null;}).join();
    }
    long balance(Member m){
        return x.f.db.forGeneration(m.id(),m.generation(),db->x.f.wallet.getBalance(db,m.id(),ID)).join();
    }
    @AfterEach void close(){x.close();}
    void offline(Member m){x.f.manager.unloadPlayer(m.id(),m.session().sessionEpoch()).join();}
    @Test void personalHistoryAndFounderLookupAreReadOnly()throws Exception{
        var deposit=UUID.randomUUID();var give=UUID.randomUUID();
        assertEquals(APPLIED,vault.move(deposit,guild,b,b,true,ID,9).join());
        assertEquals(APPLIED,vault.move(give,guild,boss,c,false,ID,7).join());
        var contribution=List.of(new GuildVault.Entry(deposit,true,ID,9));
        var award=List.of(new GuildVault.Entry(give,false,ID,7));
        assertEquals(contribution,vault.history(guild,b,null).join());
        assertEquals(award,vault.history(guild,c,null).join());
        assertEquals(award,vault.history(guild,boss,give).join());
        assertEquals(contribution,vault.history(guild,boss,deposit).join());
        assertTrue(vault.history(guild,boss,null).join().isEmpty());
        assertTrue(vault.history(guild,c,deposit).join().isEmpty());
        assertTrue(vault.history(guild,b,give).join().isEmpty());
        assertEquals(Map.of(ID,2L),vault.view(guild,c).join());
        assertEquals(1,balance(b));assertEquals(7,balance(c));
        assertEquals(2,x.f.scalar("SELECT COUNT(*) FROM item_tx_ledger"));
    }
    @Test void historyRejectsExpiredSessionAndReusedGuildName(){
        var tx=UUID.randomUUID();
        assertEquals(APPLIED,vault.move(tx,guild,b,b,true,ID,1).join());
        assertEquals(APPLIED,vault.move(UUID.randomUUID(),guild,boss,b,false,ID,1).join());
        offline(b);
        var fresh=x.load(1);
        assertThrows(CompletionException.class,()->vault.history(guild,b,tx).join());
        assertTrue(x.service.leave(fresh).join());
        assertThrows(CompletionException.class,()->vault.history(guild,fresh,tx).join());
        assertTrue(x.service.leave(c).join());assertTrue(x.service.leave(boss).join());
        assertTrue(x.service.create(boss,"Dawn").join());
        var next=GuildManager.parse(x.row(boss).getGuildId());
        assertTrue(x.service.accept(fresh,x.service.invite(boss,fresh,3),4).join());
        assertTrue(vault.history(next,boss,tx).join().isEmpty());
        assertTrue(vault.history(next,fresh,null).join().isEmpty());
    }
    @Test void pageSurvivesNewContributionButDoesNotDelegateBrowsingToFounder(){
        var ids=new ArrayList<UUID>();
        for(int i=0;i<7;i++){
            ids.addFirst(UUID.randomUUID());
            assertEquals(APPLIED,vault.move(ids.getFirst(),guild,b,b,true,ID,1).join());
        }
        var page=vault.historyPage(guild,b,null,null).join();
        assertEquals(ids.subList(0,5),page.entries().stream().map(GuildVault.Entry::tx).toList());
        assertEquals(ids.get(4),page.before());
        assertEquals(APPLIED,vault.move(UUID.randomUUID(),guild,b,b,true,ID,1).join());
        assertThrows(CompletionException.class,()->vault.historyPage(guild,boss,null,page.before()).join());
        assertThrows(CompletionException.class,()->vault.historyPage(guild,c,null,page.before()).join());
        assertEquals(1,vault.history(guild,boss,page.before()).join().size());
        var tail=vault.historyPage(guild,b,null,page.before()).join();
        assertEquals(ids.subList(5,7),tail.entries().stream().map(GuildVault.Entry::tx).toList());
        assertNull(tail.before());
        assertEquals(Map.of(ID,8L),vault.view(guild,c).join());
    }
    @Test void boundedHistoryRetainsExactLookup(){
        var ids=new ArrayList<UUID>();
        for(int i=0;i<6;i++){
            ids.add(UUID.randomUUID());
            assertEquals(APPLIED,vault.move(ids.get(i),guild,b,b,true,ID,1).join());
        }
        Collections.reverse(ids);
        assertEquals(ids.subList(0,5),vault.history(guild,b,null).join().stream().map(GuildVault.Entry::tx).toList());
        assertEquals(1,vault.history(guild,b,ids.get(5)).join().size());
    }
    @Test void offlineRemovalKeepsDonationsAndPreventsReplay(){
        assertEquals(APPLIED,vault.move(UUID.randomUUID(),guild,b,b,true,ID,8).join());
        assertNull(x.service.previewRemoval(boss,"QA1",1).join());
        offline(b);
        assertNull(x.service.previewRemoval(c,"QA1",2).join());
        assertNull(x.service.previewRemoval(boss,"QA0",2).join());
        var r=x.service.previewRemoval(boss,"qa1",3).join();
        assertEquals(b.id(),r.target());
        assertFalse(x.service.removeOffline(c,r,r.token().toString(),4).join());
        assertFalse(x.service.removeOffline(boss,r,"invalid",4).join());
        assertTrue(x.service.removeOffline(boss,r,r.token().toString(),5).join());
        assertFalse(x.service.removeOffline(boss,r,r.token().toString(),6).join());
        assertEquals(2,balance(b));
        assertEquals(Map.of(ID,8L),vault.view(guild,c).join());
        assertEquals(2,x.service.list(boss).join().size());
        assertNull(x.row(x.load(1)).getGuildId());
    }
    @Test void interveningVisitRetiresOfflineAuthority(){
        offline(b);
        var r=x.service.previewRemoval(boss,"QA1",8).join();
        offline(x.load(1));
        assertFalse(x.service.removeOffline(boss,r,r.token().toString(),9).join());
        assertEquals(3,x.service.list(boss).join().size());
    }
    @Test void leaderLogoutAndTimeoutInvalidateRemoval(){
        offline(b);
        var expired=x.service.previewRemoval(boss,"QA1",Integer.MAX_VALUE).join();
        assertFalse(x.service.removeOffline(boss,expired,expired.token().toString(),Integer.MIN_VALUE+399).join());
        var r=x.service.previewRemoval(boss,"QA1",1).join();
        offline(boss);
        assertFalse(x.service.removeOffline(boss,r,r.token().toString(),2).join());
        assertFalse(x.service.removeOffline(x.load(0),r,r.token().toString(),3).join());
        assertEquals(3,x.service.list(c).join().size());
    }
    @Test void ambiguousOfflineNameRejected(){
        offline(b);offline(c);
        var session=x.f.manager.sessions().beginSession(c.id());
        x.f.manager.loadPlayer(c.id(),"qa1",session.sessionEpoch()).join().orElseThrow();
        x.f.manager.unloadPlayer(c.id(),session.sessionEpoch()).join();
        assertNull(x.service.previewRemoval(boss,"QA1",7).join());
    }
    @Test void exactReplayAndSimultaneousAllocation()throws Exception{
        var id=UUID.randomUUID();
        var first=vault.move(id,guild,b,b,true,ID,9);
        var replay=vault.move(id,guild,b,b,true,ID,9);
        assertEquals(APPLIED,first.join());assertEquals(REPLAY,replay.join());
        assertThrows(CompletionException.class,()->vault.move(id,guild,b,b,true,ID,1).join());
        assertEquals(1,balance(b));
        assertEquals(Map.of(ID,9L),vault.view(guild,c).join());
        var give=vault.move(UUID.randomUUID(),guild,boss,c,false,ID,7);
        var other=vault.move(UUID.randomUUID(),guild,boss,b,false,ID,7);
        assertEquals(APPLIED,give.join());assertEquals(INSUFFICIENT,other.join());
        assertEquals(7,balance(c));assertEquals(1,balance(b));assertEquals(0,balance(boss));
        assertEquals(2,x.f.scalar("SELECT COUNT(*) FROM item_tx_ledger WHERE state='DELIVERED' AND action='GUILD_RESERVE_V1'"));
        assertTrue(x.service.leave(b).join());assertTrue(x.service.leave(c).join());
        assertFalse(x.service.leave(boss).join());
        assertEquals(DENIED,vault.move(UUID.randomUUID(),guild,boss,b,false,ID,1).join());
        assertEquals(APPLIED,vault.move(UUID.randomUUID(),guild,boss,boss,false,ID,2).join());
        assertEquals(2,balance(boss));
        assertTrue(x.service.leave(boss).join());
        assertTrue(x.service.create(boss,"Dawn").join());
        assertThrows(CompletionException.class,()->vault.view(guild,boss).join());
    }
    @Test void failureAfterDebitRollsBackBothBalances()throws Exception{
        x.f.db.executeSync(db->{try(var s=db.createStatement()){
            s.execute("CREATE TEMP TRIGGER reject_reserve BEFORE UPDATE ON item_tx_ledger WHEN NEW.action='GUILD_RESERVE_V1' BEGIN SELECT RAISE(ABORT,'test abort'); END");
        }return null;});
        var err=assertThrows(CompletionException.class,()->vault.move(UUID.randomUUID(),guild,b,b,true,ID,5).join());
        assertTrue(err.getCause().toString().contains("test abort"),err.toString());
        assertEquals(10,balance(b));assertTrue(vault.view(guild,boss).join().isEmpty());
        assertEquals(0,x.f.scalar("SELECT COUNT(*) FROM item_tx_ledger"));
    }
    @Test void rejectImpersonationUnknownMaterialsOldLifeAndOverflow(){
        for(String id:List.of("gold","stone_t8","stone_t0","mat_floor_15","guild/"+guild.nonce()+"/"+ID,"seal","greatsword"))
            assertFalse(GuildVault.allowed(id));
        assertEquals(DENIED,vault.move(UUID.randomUUID(),guild,boss,b,true,ID,5).join());
        assertEquals(DENIED,vault.move(UUID.randomUUID(),guild,b,c,false,ID,5).join());
        var stale=new Member(b.session(),2);
        assertThrows(CompletionException.class,()->vault.move(UUID.randomUUID(),guild,stale,stale,true,ID,5).join());
        assertEquals(APPLIED,vault.move(UUID.randomUUID(),guild,b,b,true,ID,10).join());
        fund(c,Long.MAX_VALUE);
        assertEquals(LIMIT,vault.move(UUID.randomUUID(),guild,boss,c,false,ID,1).join());
        assertEquals(Map.of(ID,10L),vault.view(guild,boss).join());
        assertEquals(Long.MAX_VALUE,balance(c));
    }
}

package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.character.AuctionManager;
import com.ashenrealms.rpg.character.AuctionManager.*;
import com.ashenrealms.rpg.character.GuildManager.Member;
import com.ashenrealms.rpg.combat.SessionKey;
import java.nio.file.Path;
import java.util.UUID;
import java.util.concurrent.CompletionException;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;
import static com.ashenrealms.rpg.character.AuctionManager.QuoteState.*;

class AuctionQuoteTest {
    final ValtheraTradeTest fixture=new ValtheraTradeTest();
    AuctionManager market;
    Member owner,buyer,other;
    Lot lot;
    Lot fresh(int count,long price){
        return new Lot(UUID.randomUUID(),owner.id(),1,"stone_t3",count,price,123);
    }
    @BeforeEach void init(@TempDir Path dir)throws Exception{
        fixture.open(dir);
        market=new AuctionManager(fixture.x.f.db,fixture.x.f.manager);
        owner=fixture.x.a;buyer=fixture.x.b;other=fixture.x.c;
        lot=fresh(3,120);
    }
    @AfterEach void close(){fixture.close();}
    @Test void previewNeverDebitsOrReserves()throws Exception{
        assertEquals(new Quote(READY,0,10),market.quote(owner,lot,true).join());
        assertEquals(0,fixture.x.f.scalar("SELECT count(*) FROM item_tx_ledger"));
        assertEquals(0,fixture.x.f.scalar("SELECT count(*) FROM auction_listings"));
        assertEquals(Result.LISTED,market.list(owner,lot).join());
        assertEquals(new Quote(READY,0,7),market.quote(owner,lot,false).join());
        assertEquals(new Quote(READY,150,0),market.quote(buyer,lot,false).join());
        assertEquals(new Quote(SHORT_GOLD,0,0),market.quote(other,lot,false).join());
        assertEquals(1,fixture.x.f.scalar("SELECT count(*) FROM item_tx_ledger"));
        assertEquals(7,fixture.stones(owner));
        assertEquals(0,fixture.stones(buyer));
        assertEquals(Result.RETURNED,market.cancel(owner,lot).join());
        assertEquals(CLOSED,market.quote(buyer,lot,false).join().state());
        assertEquals(Result.UNAVAILABLE,market.buy(buyer,lot).join());
        assertEquals(10,fixture.stones(owner));
    }
    @Test void twoQuotesOneSale()throws Exception{
        fixture.x.f.manager.creditGoldAsync(other.id(),150).join();
        assertEquals(Result.LISTED,market.list(owner,lot).join());
        for(var m:java.util.List.of(buyer,other))assertEquals(READY,market.quote(m,lot,false).join().state());
        assertEquals(Result.BOUGHT,market.buy(other,lot).join());
        assertEquals(CLOSED,market.quote(buyer,lot,false).join().state());
        assertEquals(Result.UNAVAILABLE,market.buy(buyer,lot).join());
        assertEquals(150,market.wallet(buyer).join().gold());
        assertEquals(30,market.wallet(other).join().gold());
        assertEquals(120,market.wallet(owner).join().gold());
        assertEquals(3,fixture.stones(other));
        assertEquals(3,fixture.x.f.scalar("SELECT count(*) FROM item_tx_ledger"));
    }
    @Test void insufficientAndLimit(){
        assertEquals(SHORT_STOCK,market.quote(owner,fresh(11,25),true).join().state());
        for(int i=0;i<10;i++)assertEquals(Result.LISTED,market.list(owner,fresh(1,12)).join());
        assertEquals(FULL,market.quote(owner,lot,true).join().state());
    }
    @Test void rejectsInvalidQuoteIdentity(){
        assertThrows(CompletionException.class,()->market.quote(buyer,lot,true).join());
        assertEquals(Result.LISTED,market.list(owner,lot).join());
        assertThrows(CompletionException.class,()->market.quote(new Member(buyer.session(),2),lot,false).join());
        var old=new Member(new SessionKey(buyer.id(),buyer.session().sessionEpoch()+1),1);
        assertThrows(CompletionException.class,()->market.quote(old,lot,false).join());
        var altered=new Lot(lot.id(),owner.id(),1,lot.asset(),lot.count(),1,lot.created());
        assertThrows(CompletionException.class,()->market.quote(buyer,altered,false).join());
    }
}

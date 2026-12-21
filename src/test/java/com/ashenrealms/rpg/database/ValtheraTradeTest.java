package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.character.TradeManager;
import com.ashenrealms.rpg.character.TradeManager.*;
import static com.ashenrealms.rpg.character.TradeManager.Result.*;
import com.ashenrealms.rpg.character.GuildManager.Member;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;
import java.nio.file.Path;
import java.util.*;
import java.util.concurrent.CompletionException;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraTradeTest {
    final ValtheraGuildTest x=new ValtheraGuildTest();
    TradeManager trades;
    Offer offer;
    @BeforeEach void open(@TempDir Path dir)throws Exception{
        x.init(dir);
        trades=new TradeManager(x.f.db,x.f.manager);
        x.f.db.forGeneration(x.a.id(),1,c->{x.f.wallet.credit(c,x.a.id(),"stone_t3",10);return null;}).join();
        x.f.manager.creditGoldAsync(x.b.id(),150).join();
        offer=new Offer(UUID.randomUUID(),x.a,x.b,new Leg("stone_t3",2),new Leg("gold",150),8);
    }
    @AfterEach void close(){x.close();}
    Agreement both(Offer o){
        var a=new Agreement(o);
        assertFalse(a.confirm(o.left(),o.id(),9));
        assertTrue(a.confirm(o.right(),o.id(),10));
        return a;
    }
    long stones(Member m){
        return x.f.db.forGeneration(m.id(),1,c->x.f.wallet.getBalance(c,m.id(),"stone_t3")).join();
    }
    void check(int count,long left,long right)throws Exception{
        assertEquals(count,x.f.scalar("SELECT count(*) FROM item_tx_ledger"));
        assertEquals(left,stones(x.a));assertEquals(right,stones(x.b));
        assertEquals(right*75,x.row(x.a).getGold());assertEquals(left*75-600,x.row(x.b).getGold());
        for(var m:List.of(x.a,x.b))assertEquals(x.row(m).getGold(),x.f.db.forGeneration(m.id(),1,c->x.f.players.findGold(c,m.id()).orElseThrow()).join());
    }
    @Test void statementsArePrivateAndFollowTheCharacterAcrossSessions()throws Exception{
        assertEquals(APPLIED,trades.settle(both(offer),10).join());
        var left=List.of(new TradeManager.Statement(offer.id(),offer.give(),offer.receive()));
        var right=List.of(new TradeManager.Statement(offer.id(),offer.receive(),offer.give()));
        for(UUID id:new UUID[]{null,offer.id()}){
            assertEquals(left,trades.history(x.a,id).join());
            assertEquals(right,trades.history(x.b,id).join());
            assertTrue(trades.history(x.c,id).join().isEmpty());
        }
        assertTrue(trades.history(x.a,UUID.randomUUID()).join().isEmpty());
        x.f.manager.unloadPlayer(x.a.id(),x.a.session().sessionEpoch()).join();
        var relog=x.load(0);
        assertNotEquals(x.a.session(),relog.session());
        assertThrows(CompletionException.class,()->trades.history(x.a,offer.id()).join());
        assertThrows(CompletionException.class,()->trades.history(new Member(relog.session(),2),null).join());
        assertEquals(left,trades.history(relog,offer.id()).join());
        check(2,8,2);
    }
    @Test void aSingleValidReceiptIsNotProofOfExchange()throws Exception{
        String payload=new com.google.gson.Gson().toJson(offer);
        x.f.db.forGeneration(x.a.id(),1,c->{
            assertTrue(x.f.ledger.recordPendingDelivery(c,offer.receipt(x.a),x.a.id(),"DIRECT_TRADE_V1",payload,offer.id().toString()));
            return x.f.ledger.markDelivered(c,offer.receipt(x.a));
        }).join();
        assertThrows(CompletionException.class,()->trades.history(x.a,null).join());
        assertThrows(CompletionException.class,()->trades.history(x.a,offer.id()).join());
        assertTrue(trades.history(x.c,offer.id()).join().isEmpty());
        check(1,10,0);
    }
    @Test void exactLookupReachesBeyondWindowAndHistoryKeepsFiveNewest()throws Exception{
        var ids=new ArrayList<UUID>();
        for(int i=0;i<66;i++){
            Offer next=i%2==0?new Offer(UUID.randomUUID(),x.a,x.b,offer.give(),offer.receive(),8)
                    :new Offer(UUID.randomUUID(),x.b,x.a,offer.give(),offer.receive(),8);
            assertEquals(APPLIED,trades.settle(both(next),10).join());
            ids.addFirst(next.id());
        }
        assertEquals(ids.subList(0,5),trades.history(x.a,null).join().stream().map(TradeManager.Statement::id).toList());
        assertEquals(ids.getLast(),trades.history(x.a,ids.getLast()).join().getFirst().id());
        check(132,10,0);
    }
    @Test void twoConfirmationsOneSettlement()throws Exception{
        var a=both(offer);
        var first=trades.settle(a,10);var second=trades.settle(a,10);
        assertEquals(APPLIED,first.join());assertEquals(REPLAY,second.join());
        var other=new Offer(offer.id(),x.a,x.c,offer.give(),offer.receive(),8);
        assertThrows(CompletionException.class,()->trades.settle(both(other),10).join());
        assertEquals(INSUFFICIENT,trades.settle(both(new Offer(UUID.randomUUID(),x.a,x.b,offer.give(),offer.receive(),8)),10).join());
        check(2,8,2);
    }
    @Test void noConsentTimeoutCancelOrDisconnect()throws Exception{
        var a=new Agreement(offer);
        assertFalse(a.confirm(x.a,offer.id(),8));assertFalse(a.confirm(x.a,offer.id(),9));
        assertFalse(a.confirm(x.b,UUID.randomUUID(),10));assertFalse(a.confirm(x.c,offer.id(),11));
        assertEquals(DENIED,trades.settle(a,11).join());
        assertEquals(DENIED,trades.settle(both(offer),608).join());
        var closed=both(offer);closed.cancel();assertEquals(DENIED,trades.settle(closed,12).join());
        check(0,10,0);
        x.f.manager.unloadPlayer(x.b.id(),x.b.session().sessionEpoch()).join();
        x.load(1);
        assertEquals(DENIED,trades.settle(both(offer),14).join());
        check(0,10,0);
    }
    @Test void failureOnSecondReceiptRollsBackBoth()throws Exception{
        x.f.db.executeSync(c->{try(var s=c.createStatement()){
            s.execute("CREATE TEMP TRIGGER reject_trade BEFORE INSERT ON item_tx_ledger WHEN NEW.owner_uuid='"+x.b.id()+"' BEGIN SELECT RAISE(ABORT,'second leg'); END");
        }return null;});
        var ex=assertThrows(CompletionException.class,()->trades.settle(both(offer),10).join());
        assertTrue(ex.getCause().toString().contains("second leg"),ex.toString());
        check(0,10,0);
    }
    @Test void onlyCurrenciesAndCurrentLives(){
        for(String asset:List.of("seal","guild/abc/stone_t3","T3_WEAPON","mat_floor_15"))
            assertThrows(IllegalArgumentException.class,()->new Leg(asset,2));
        assertThrows(IllegalArgumentException.class,()->new Leg("gold",-1));
        assertThrows(IllegalArgumentException.class,()->new Offer(UUID.randomUUID(),x.a,x.b,offer.give(),offer.give(),8));
        var stale=new Offer(UUID.randomUUID(),new Member(x.a.session(),2),x.b,offer.give(),offer.receive(),8);
        assertThrows(CompletionException.class,()->trades.settle(both(stale),10).join());
    }
}

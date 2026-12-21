package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.character.AuctionManager;
import com.ashenrealms.rpg.character.AuctionManager.Lot;
import static com.ashenrealms.rpg.character.AuctionManager.Result.*;
import com.ashenrealms.rpg.character.GuildManager.Member;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;
import java.nio.file.Path;
import java.util.*;
import java.util.concurrent.CompletionException;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraAuctionTest {
    final ValtheraTradeTest x=new ValtheraTradeTest();
    AuctionManager market;
    Member seller,b,c;
    Lot lot;
    @BeforeEach void init(@TempDir Path dir)throws Exception{
        x.open(dir);
        market=new AuctionManager(x.x.f.db,x.x.f.manager);
        seller=x.x.a;b=x.x.b;c=x.x.c;
        x.x.f.manager.creditGoldAsync(c.id(),150).join();
        lot=new Lot(UUID.randomUUID(),seller.id(),1,"stone_t3",3,120,123);
        assertEquals(LISTED,market.list(seller,lot).join());
        assertEquals(7,x.stones(seller));
    }
    @AfterEach void close(){x.close();}
    @Test void unrelatedTradesDoNotHideAnOlderLotAndCursorIsPrivate()throws Exception{
        var ids=new ArrayList<UUID>();
        for(int i=0;i<66;i++){
            var offer=new com.ashenrealms.rpg.character.TradeManager.Offer(UUID.randomUUID(),
                    i%2==0?seller:b,i%2==0?b:seller,x.offer.give(),x.offer.receive(),8);
            assertEquals(com.ashenrealms.rpg.character.TradeManager.Result.APPLIED,x.trades.settle(x.both(offer),10).join());
            ids.addFirst(offer.id());
        }
        var first=market.historyPage(seller,null,null).join();
        assertTrue(first.entries().isEmpty());
        assertNotNull(first.before());
        assertThrows(CompletionException.class,()->market.historyPage(b,null,first.before()).join());
        assertThrows(CompletionException.class,()->market.historyPage(seller,null,UUID.randomUUID()).join());
        var second=market.historyPage(seller,null,first.before()).join();
        assertEquals(List.of(lot.id()),second.entries().stream().map(AuctionManager.Statement::id).toList());
        assertNull(second.before());
        var found=new ArrayList<UUID>();
        UUID cursor=null;
        do{
            var page=x.trades.historyPage(seller,null,cursor).join();
            assertTrue(page.entries().size()<=5);
            page.entries().forEach(row->found.add(row.id()));
            cursor=page.before();
            assertTrue(found.size()<=66);
            if(cursor!=null)assertFalse(page.entries().isEmpty());
        }while(cursor!=null);
        assertEquals(ids,found);
        assertEquals(7,x.stones(seller));
        assertEquals(133,x.x.f.scalar("SELECT count(*) FROM item_tx_ledger"));
    }
    @Test void walletTracksOnlyAvailablePersonalAssetsAndSettledGold(){
        var held=new AuctionManager.Stock("stone_t3",7);
        assertEquals(new AuctionManager.Wallet(0,List.of(held)),market.wallet(seller).join());
        assertEquals(new AuctionManager.Wallet(150,List.of()),market.wallet(b).join());
        assertEquals(BOUGHT,market.buy(b,lot).join());
        assertEquals(new AuctionManager.Wallet(120,List.of(held)),market.wallet(seller).join());
        assertEquals(new AuctionManager.Wallet(30,List.of(new AuctionManager.Stock("stone_t3",3))),market.wallet(b).join());
        assertEquals(new AuctionManager.Wallet(150,List.of()),market.wallet(c).join());
    }
    @Test void walletExcludesGuildAndRejectsWrongGenerationOrExpiredSession(){
        x.x.f.db.forGeneration(seller.id(),1,db->{
            x.x.f.wallet.credit(db,seller.id(),"guild/"+UUID.randomUUID()+"/stone_t3",17);
            x.x.f.wallet.credit(db,seller.id(),"mat_floor_14",10001);
            return null;
        }).join();
        var stock=market.wallet(seller).join().stock();
        assertEquals(List.of(new AuctionManager.Stock("mat_floor_14",10001),new AuctionManager.Stock("stone_t3",7)),stock);
        assertThrows(UnsupportedOperationException.class,stock::clear);
        assertEquals(RETURNED,market.cancel(seller,lot).join());
        assertEquals(10,market.wallet(seller).join().stock().getLast().quantity());
        assertThrows(CompletionException.class,()->market.wallet(new Member(seller.session(),2)).join());
        x.x.f.manager.unloadPlayer(seller.id(),seller.session().sessionEpoch()).join();
        assertThrows(CompletionException.class,()->market.wallet(seller).join());
    }
    private Lot post(String asset,int count,long price,long time){
        var entry=new Lot(UUID.randomUUID(),seller.id(),1,asset,count,price,time);
        assertEquals(LISTED,market.list(seller,entry).join());
        return entry;
    }
    @Test void catalogueComparesFractionalPricesAndChargesWholeLot(){
        var small=post("stone_t3",2,3,300);
        var bulk=post("stone_t3",3,4,100);
        var one=post("stone_t3",1,40,1);
        var page=market.catalogue(b,1,false,"stone_t3").join();
        assertEquals(List.of(bulk,small,one,lot),page.lots());
        assertFalse(page.more());
        assertEquals(BOUGHT,market.buy(b,page.lots().getFirst()).join());
        assertEquals(146,x.x.f.manager.getCached(b.id()).orElseThrow().getGold());
        assertEquals(3,x.stones(b));
        assertEquals(UNAVAILABLE,market.buy(c,bulk).join());
        assertEquals(0,x.stones(c));
        assertEquals(150,x.x.f.manager.getCached(c.id()).orElseThrow().getGold());
    }
    @Test void catalogueFiltersBeforePagingAndDoesNotOfferEmptyLastPage(){
        var ordered=new ArrayList<Lot>();
        for(int i=0;i<6;i++)ordered.add(post("stone_t3",1,10+i,200+i));
        x.x.f.db.forGeneration(seller.id(),1,db->{
            x.x.f.wallet.credit(db,seller.id(),"mat_floor_14",2);return null;
        }).join();
        var other=post("mat_floor_14",2,1,301);
        assertEquals(List.of(other),market.catalogue(b,1,false,"mat_floor_14").join().lots());
        assertTrue(market.catalogue(b,1,false,"mat_floor_01").join().lots().isEmpty());
        assertTrue(market.catalogue(b,1,true,"stone_t3").join().lots().isEmpty());
        var first=market.catalogue(seller,1,true,"stone_t3").join();
        assertEquals(ordered,first.lots());assertTrue(first.more());
        var second=market.catalogue(b,2,false,"stone_t3").join();
        assertEquals(List.of(lot),second.lots());assertFalse(second.more());
        assertEquals(RETURNED,market.cancel(seller,lot).join());
        assertFalse(market.catalogue(b,1,false,"stone_t3").join().more());
        assertEquals(other,market.browse(b,1,false).join().getFirst());
    }
    @Test void catalogueRejectsUnknownAssetInvalidPageAndStaleViewer(){
        for(String invalid:List.of("stone_t%","mat_floor_1","mat_floor_15","stone_t3/3","gold",""))
            assertThrows(IllegalArgumentException.class,()->market.catalogue(b,1,false,invalid));
        for(int invalid:List.of(-1,0,10001))
            assertThrows(IllegalArgumentException.class,()->market.catalogue(b,invalid,false,"stone_t3"));
        x.x.f.manager.unloadPlayer(b.id(),b.session().sessionEpoch()).join();
        assertThrows(CompletionException.class,()->market.catalogue(b,1,false,"stone_t3").join());
    }
    @Test void historyShowsPrivateSaleAfterRejoinAndRejectsOldEpoch()throws Exception{
        assertEquals(AuctionManager.Status.OPEN,market.history(seller,lot.id()).join().getFirst().status());
        assertTrue(market.history(b,lot.id()).join().isEmpty());
        x.x.f.manager.unloadPlayer(seller.id(),seller.session().sessionEpoch()).join();
        assertEquals(BOUGHT,market.buy(b,lot).join());
        var back=x.x.load(0);
        assertThrows(CompletionException.class,()->market.history(seller,null).join());
        assertThrows(CompletionException.class,()->market.history(new Member(back.session(),2),lot.id()).join());
        for(UUID key:new UUID[]{null,lot.id()}){
            assertEquals(List.of(new AuctionManager.Statement(lot.id(),lot.asset(),3,120,AuctionManager.Status.SOLD)),market.history(back,key).join());
            assertEquals(List.of(new AuctionManager.Statement(lot.id(),lot.asset(),3,120,AuctionManager.Status.BOUGHT)),market.history(b,key).join());
            assertTrue(market.history(c,key).join().isEmpty());
        }
        assertEquals(7,x.stones(back));assertEquals(3,x.stones(b));
        assertEquals(120,x.x.row(back).getGold());assertEquals(30,x.x.row(b).getGold());
        assertEquals(3,x.x.f.scalar("SELECT count(*) FROM item_tx_ledger"));
    }
    @Test void aClosedListingBelongsToOnlyOnePage(){
        var ids=new ArrayList<UUID>();
        assertEquals(RETURNED,market.cancel(seller,lot).join());
        ids.add(lot.id());
        for(int i=0;i<6;i++){
            var next=new Lot(UUID.randomUUID(),seller.id(),1,"stone_t3",1,100,123);
            assertEquals(LISTED,market.list(seller,next).join());
            assertEquals(RETURNED,market.cancel(seller,next).join());
            ids.addFirst(next.id());
        }
        var first=market.historyPage(seller,null,null).join();
        assertEquals(ids.subList(0,5),first.entries().stream().map(AuctionManager.Statement::id).toList());
        var last=market.historyPage(seller,null,first.before()).join();
        assertEquals(ids.subList(5,7),last.entries().stream().map(AuctionManager.Statement::id).toList());
        assertNull(last.before());
        assertEquals(10,x.stones(seller));
    }
    @Test void historyCollapsesPairsAndCanReadOlderReturns()throws Exception{
        assertEquals(RETURNED,market.cancel(seller,lot).join());
        var ids=new ArrayList<UUID>();
        for(int i=0;i<34;i++){
            var l=new Lot(UUID.randomUUID(),seller.id(),1,lot.asset(),1,20,124+i);
            assertEquals(LISTED,market.list(seller,l).join());
            assertEquals(RETURNED,market.cancel(seller,l).join());
            ids.addFirst(l.id());
        }
        var recent=market.history(seller,null).join();
        assertEquals(ids.subList(0,5),recent.stream().map(AuctionManager.Statement::id).toList());
        assertTrue(recent.stream().allMatch(r->r.status()==AuctionManager.Status.RETURNED));
        assertEquals(AuctionManager.Status.RETURNED,market.history(seller,lot.id()).join().getFirst().status());
        assertEquals(10,x.stones(seller));
    }
    @Test void historyRejectsConflictingOrMissingReserve()throws Exception{
        x.x.f.db.executeSync(db->{try(var s=db.createStatement()){
            assertEquals(1,s.executeUpdate("UPDATE auction_listings SET price=1"));
        }return null;});
        assertThrows(CompletionException.class,()->market.history(seller,null).join());
        x.x.f.db.executeSync(db->{try(var s=db.createStatement()){
            assertEquals(1,s.executeUpdate("DELETE FROM auction_listings"));
        }return null;});
        assertThrows(CompletionException.class,()->market.history(seller,lot.id()).join());
        assertTrue(market.history(b,lot.id()).join().isEmpty());
        assertEquals(7,x.stones(seller));
    }
    @Test void offlineSellerTwoBuyersAndOriginalGeneration()throws Exception{
        assertEquals(List.of(lot),market.browse(b,1,false).join());
        assertTrue(market.browse(b,1,true).join().isEmpty());
        assertEquals(DENIED,market.buy(seller,lot).join());
        assertEquals(DENIED,market.cancel(c,lot).join());
        x.x.f.manager.unloadPlayer(seller.id(),seller.session().sessionEpoch()).join();
        var review=x.x.f.manager.reviewReset(seller.id(),1).join();
        assertTrue(review.blocked());assertEquals(1,review.offers());
        var first=market.buy(b,lot);var second=market.buy(c,lot);
        assertEquals(BOUGHT,first.join());assertEquals(UNAVAILABLE,second.join());
        assertEquals(3,x.stones(b));assertEquals(0,x.stones(c));
        assertEquals(30,x.x.row(b).getGold());assertEquals(150,x.x.row(c).getGold());
        var back=x.x.load(0);
        assertEquals(120,x.x.row(back).getGold());
        assertEquals(REPLAY,market.list(back,lot).join());
        assertEquals(UNAVAILABLE,market.cancel(back,lot).join());
        assertEquals(7,x.stones(back));assertEquals(3,x.x.f.scalar("SELECT count(*) FROM item_tx_ledger"));
    }
    @Test void cancelAndPriceCannotBeReplayed(){
        var tampered=new Lot(lot.id(),seller.id(),1,lot.asset(),lot.count(),1,lot.created());
        assertThrows(CompletionException.class,()->market.buy(b,tampered).join());
        assertEquals(RETURNED,market.cancel(seller,lot).join());
        assertEquals(UNAVAILABLE,market.cancel(seller,lot).join());
        assertEquals(UNAVAILABLE,market.buy(b,lot).join());
        assertEquals(10,x.stones(seller));assertEquals(0,x.stones(b));
    }
    @Test void abortAtBuyerReceiptPreservesLotAndGold()throws Exception{
        x.x.f.db.executeSync(db->{try(var s=db.createStatement()){
            s.execute("CREATE TEMP TRIGGER fail_auction BEFORE INSERT ON item_tx_ledger WHEN NEW.action='AH_BUY_V1' BEGIN SELECT RAISE(ABORT,'auction fault'); END");
        }return null;});
        var err=assertThrows(CompletionException.class,()->market.buy(b,lot).join());
        assertTrue(err.getCause().toString().contains("auction fault"),err.toString());
        assertEquals(150,x.x.row(b).getGold());assertEquals(0,x.x.row(seller).getGold());
        assertEquals(150,x.x.f.scalar("SELECT gold FROM players WHERE uuid='"+b.id()+"'"));
        assertEquals(0,x.x.f.scalar("SELECT gold FROM players WHERE uuid='"+seller.id()+"'"));
        assertEquals(7,x.stones(seller));assertEquals(0,x.stones(b));
        assertEquals(List.of(lot),market.browse(seller,1,true).join());
        assertEquals(1,x.x.f.scalar("SELECT count(*) FROM item_tx_ledger"));
    }
    @Test void insufficientAndStale(){
        var big=new Lot(UUID.randomUUID(),seller.id(),1,"stone_t3",8,500,124);
        assertEquals(INSUFFICIENT,market.list(seller,big).join());
        assertEquals(RETURNED,market.cancel(seller,lot).join());
        assertEquals(LISTED,market.list(seller,big).join());
        assertEquals(INSUFFICIENT,market.buy(b,big).join());
        assertEquals(2,x.stones(seller));
        assertThrows(CompletionException.class,()->market.buy(new Member(b.session(),2),big).join());
        assertEquals(RETURNED,market.cancel(seller,big).join());
        assertEquals(10,x.stones(seller));
    }
}

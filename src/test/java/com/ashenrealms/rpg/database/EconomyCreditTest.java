package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.character.*;
import java.nio.file.Path;
import java.sql.SQLException;
import java.util.*;
import java.util.concurrent.CompletionException;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

class EconomyCreditTest {
    private final ValtheraTradeTest trade=new ValtheraTradeTest();
    private final ValtheraGuildTest team=trade.x;
    private final GenerationIdentityTest f=team.f;

    @BeforeEach void open(@TempDir Path dir)throws Exception { trade.open(dir); }
    @AfterEach void close(){trade.close();}

    // A successful SQL statement need not have inserted anything. Only this temporary connection is affected.
    private void ignoreCredits()throws Exception {
        f.db.executeSync(c->{
            try(var stmt=c.createStatement()){
                stmt.execute("CREATE TEMP TRIGGER skip_credit BEFORE INSERT ON material_balances BEGIN SELECT RAISE(IGNORE); END");
            }
            return null;
        });
    }
    private void rejected(Runnable action){
        var error=assertThrows(CompletionException.class,action::run);
        assertInstanceOf(SQLException.class,error.getCause());
        assertFalse(f.db.requiresReconciliation());
    }
    @Test void ignoredTradeCreditCannotConsumeTheSellersStones()throws Exception {
        ignoreCredits();
        rejected(()->trade.trades.settle(trade.both(trade.offer),10).join());
        trade.check(0,10,0);
    }
    @Test void ignoredPurchaseCreditPreservesListingAndBothGoldBalances()throws Exception {
        var market=new AuctionManager(f.db,f.manager);
        var lot=new AuctionManager.Lot(UUID.randomUUID(),team.a.id(),1,"stone_t3",3,120,123);
        assertEquals(AuctionManager.Result.LISTED,market.list(team.a,lot).join());
        ignoreCredits();
        rejected(()->market.buy(team.b,lot).join());
        assertEquals(List.of(lot),market.browse(team.b,1,false).join());
        assertEquals(7,trade.stones(team.a));
        assertEquals(0,trade.stones(team.b));
        assertEquals(0,market.wallet(team.a).join().gold());
        assertEquals(150,market.wallet(team.b).join().gold());
        assertEquals(1,f.scalar("SELECT count(*) FROM item_tx_ledger"));
    }
    @Test void ignoredGuildDepositDoesNotConsumePersonalFunds()throws Exception {
        assertTrue(team.service.create(team.a,"Dawn").join());
        var guild=GuildManager.parse(team.row(team.a).getGuildId());
        assertNotNull(guild);
        ignoreCredits();
        rejected(()->team.service.vault().move(UUID.randomUUID(),guild,team.a,team.a,true,"stone_t3",2).join());
        trade.check(0,10,0);
        assertEquals(0,f.scalar("SELECT count(*) FROM material_balances WHERE material_id LIKE 'guild/%'"));
    }
    @Test void quantityCannotBePromotedToReal()throws Exception {
        var id=team.a.id();
        f.db.forGeneration(id,1,c->{f.wallet.credit(c,id,"stone_t3",Long.MAX_VALUE-10);return null;}).join();
        rejected(()->f.db.forGeneration(id,1,c->{f.wallet.credit(c,id,"stone_t3",1);return null;}).join());
        assertEquals(Long.MAX_VALUE,trade.stones(team.a));
        assertEquals(0,f.scalar("SELECT count(*) FROM material_balances WHERE typeof(quantity)<>'integer'"));
    }
    @Test void goldCannotBePromotedToReal()throws Exception {
        var id=team.b.id();
        assertEquals(Long.MAX_VALUE,f.manager.creditGoldAsync(id,Long.MAX_VALUE-150).join().newGold());
        assertEquals(CharacterManager.GoldMutationStatus.DATABASE_ERROR,f.manager.creditGoldAsync(id,1).join().status());
        assertEquals(Long.MAX_VALUE,team.row(team.b).getGold());
        assertEquals(0,f.scalar("SELECT count(*) FROM players WHERE typeof(gold)<>'integer'"));
    }
}

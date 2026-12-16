package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.crafting.CraftingRecipe;
import com.ashenrealms.rpg.database.*;
import com.ashenrealms.rpg.items.Rarity;
import com.ashenrealms.rpg.items.Tier;
import com.ashenrealms.rpg.race.Race;
import java.nio.file.Path;
import java.util.UUID;
import java.util.logging.Logger;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

class CraftingCostTest {
    @TempDir Path dir;
    private DatabaseManager db;
    private final UUID id = UUID.randomUUID();
    private final CraftingRecipe recipe = new CraftingRecipe("r","tpl",Tier.T1,Rarity.COMMON,"a",4,"b",2,150);
    private final CharacterRepository characters = new CharacterRepository();

    @BeforeEach void open() throws Exception {
        db = new DatabaseManager(dir.resolve("cost.db").toFile(), DatabaseManager.identityMigrations(), Logger.getAnonymousLogger());
        db.initialize();
        assertTrue(db.forCharacter(id,c -> characters.insert(c, CharacterData.createNew(id,"Tester",Race.HUMAN,1,123))).join());
    }

    @AfterEach void close() { db.shutdown(); }

    @Test void zeroWalletIsNotAnUnknownCharacter() {
        assertEquals(new CraftingBalances(0,0,0), db.supplyAsync(c -> CraftingBalances.read(c,id,1,recipe)).join().orElseThrow());
        assertTrue(db.supplyAsync(c -> CraftingBalances.read(c,UUID.randomUUID(),1,recipe)).join().isEmpty());
        assertTrue(db.supplyAsync(c -> CraftingBalances.read(c,id,0,recipe)).join().isEmpty());
        assertTrue(db.supplyAsync(c -> CraftingBalances.read(c,id,2,recipe)).join().isEmpty());
    }

    @Test void readsOnlyCurrentOwnerAndDoesNotSpend() {
        var wallet = new MaterialWalletRepository();
        UUID other = UUID.randomUUID();
        db.forCharacter(other,c -> {
            characters.insert(c, CharacterData.createNew(other,"Other",Race.HUMAN,1,123));
            wallet.credit(c,other,"b",9);
            return null;
        }).join();
        db.forGeneration(id,1,c -> {
            characters.creditGold(c,id,90,456).orElseThrow();
            wallet.credit(c,id,"a",3);
            return null;
        }).join();
        for (int i=0;i<2;i++)
            assertEquals(new CraftingBalances(90,3,0), db.supplyAsync(c -> CraftingBalances.read(c,id,1,recipe)).join().orElseThrow());
        db.forGeneration(id,1,c -> {
            wallet.credit(c,id,"b",2);
            return null;
        }).join();
        assertEquals(new CraftingBalances(90,3,2), db.supplyAsync(c -> CraftingBalances.read(c,id,1,recipe)).join().orElseThrow());
    }

    @Test void shortagesAndSurplusAreExact() {
        assertEquals("Vàng 90/150 • thiếu 60", BlacksmithGui.costLine("Vàng",90,150));
        assertEquals("A 4/4 • đủ", BlacksmithGui.costLine("A",4,4));
        assertEquals("B 3/2 • đủ", BlacksmithGui.costLine("B",3,2));
        assertEquals("Vàng 0/0 • đủ", BlacksmithGui.costLine("Vàng",0,0));
    }

    private java.util.List<String> price(BlacksmithGui.SessionState state) {
        return BlacksmithGui.priceLines(recipe,"Sắt","Đá",state).stream()
                .map(net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer.plainText()::serialize)
                .toList();
    }

    @Test void selectedRecipeShowsOneWalletSnapshotWithoutSpending() {
        var state = new BlacksmithGui.SessionState();
        assertNull(state.startPriceRead());
        BlacksmithGui.applyContentSelection(state,"recipe:r");
        var request = state.startPriceRead();
        assertNotNull(request);
        assertTrue(price(state).getLast().startsWith("Đang kiểm tra"));
        db.forGeneration(id,1,c -> {
            characters.creditGold(c,id,90,1234).orElseThrow();
            var wallet = new MaterialWalletRepository();
            wallet.credit(c,id,"a",5);
            wallet.credit(c,id,"b",1);
            return null;
        }).join();
        var snapshot = db.supplyAsync(c -> CraftingBalances.read(c,id,1,recipe)).join().orElseThrow();
        assertTrue(state.finishPriceRead(request,snapshot));
        assertTrue(price(state).containsAll(java.util.List.of("Sắt 5/4 • đủ","Đá 1/2 • thiếu 1","Vàng 90/150 • thiếu 60")));
        assertFalse(state.finishPriceRead(request,null));
        assertEquals(snapshot,db.supplyAsync(c -> CraftingBalances.read(c,id,1,recipe)).join().orElseThrow());
    }

    @Test void rapidReselectionDoesNotPublishOldBalancesOrClearANewerRead() {
        var state = new BlacksmithGui.SessionState();
        state.setSelectedRecipeId("r");
        Object first = state.startPriceRead();
        state.setSelectedRecipeId("other");
        assertNull(state.startPriceRead());
        state.setSelectedRecipeId("r");
        assertNull(state.startPriceRead());
        var old = new CraftingBalances(1000,20,20);
        assertFalse(state.finishPriceRead(first,old));
        var latest = state.startPriceRead();
        assertNotNull(latest);
        assertFalse(state.finishPriceRead(first,old));
        assertNull(state.startPriceRead());
        assertTrue(state.finishPriceRead(latest,null));
        assertTrue(price(state).getLast().startsWith("Chưa đọc"));
        assertFalse(price(state).toString().contains("1000"));
        assertFalse(price(state).toString().contains("thiếu"));
    }

    @Test void tabChangePaymentAndNewSessionInvalidateEarlierSnapshot() {
        var state = new BlacksmithGui.SessionState();
        state.setSelectedRecipeId("r");
        var first = state.startPriceRead();
        var old = new CraftingBalances(150,4,2);
        state.setActiveTab(BlacksmithGui.Tab.REPAIR);
        assertFalse(state.finishPriceRead(first,old));
        assertNull(state.startPriceRead());
        state.setActiveTab(BlacksmithGui.Tab.CRAFT_T1);
        var second = state.startPriceRead();
        UUID tx = UUID.randomUUID();
        state.beginAction(tx);
        assertFalse(state.finishPriceRead(second,old));
        assertNull(state.startPriceRead());
        assertTrue(state.acceptFeedback(state,tx));
        var third = state.startPriceRead();
        var other = new BlacksmithGui.SessionState();
        other.setSelectedRecipeId("r");
        assertFalse(other.finishPriceRead(third,old));
        assertTrue(state.finishPriceRead(third,new CraftingBalances(0,0,0)));
        assertTrue(price(state).contains("Vàng 0/150 • thiếu 150"));
    }
}

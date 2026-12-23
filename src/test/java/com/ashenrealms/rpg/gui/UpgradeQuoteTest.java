package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.crafting.*;
import com.ashenrealms.rpg.database.*;
import com.ashenrealms.rpg.items.*;
import com.ashenrealms.rpg.race.Race;
import java.nio.file.Path;
import java.time.Clock;
import java.util.UUID;
import java.util.logging.Logger;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

class UpgradeQuoteTest {
    @Test void sharedTargetPityMatchesCommittedRolls(@TempDir Path dir) throws Exception {
        var cfg = Path.of("src/main/resources/config");
        var registry = ItemConfigLoader.loadFromPaths(cfg.resolve("items.yml"),cfg.resolve("runes.yml"));
        var config = CraftingConfigLoader.loadEnhancement(cfg.resolve("enhancement.yml"));
        var id = UUID.randomUUID();
        var sword = ItemInstance.createNew(UUID.randomUUID(),id,
                registry.requireTemplate("wpn_vanguard_greatsword"),Rarity.COMMON).issuedFor(1);
        var ring = ItemInstance.createNew(UUID.randomUUID(),id,
                registry.requireTemplate("acc_ashen_ring"),Rarity.COMMON).issuedFor(1);
        var db = new DatabaseManager(dir.resolve("quote.db").toFile(),DatabaseManager.identityMigrations(),
                Logger.getAnonymousLogger());
        db.initialize();
        try {
            var players = new CharacterRepository();
            var items = new ItemInstanceRepository();
            var wallet = new MaterialWalletRepository();
            var pity = new PityRepository();
            var tx = new TransactionCoordinator(db,null,players,items,wallet,new ItemTransactionLedger(),
                    pity,null,null,Clock.systemUTC());
            var engine = new TierUpgradeEngine(tx,registry,config,()->.99);
            assertTrue(db.forCharacter(id,c->players.insert(c,CharacterData.createNew(id,"Smith",Race.HUMAN,1,123))).join());
            db.forGeneration(id,1,c->{
                items.insert(c,sword);
                items.insert(c,ring);
                players.creditGold(c,id,800,456).orElseThrow();
                wallet.credit(c,id,"stone_t1",8);
                pity.incrementFailCount(c,id,Tier.T3);
                return null;
            }).join();
            for (int i=0;i<3;i++) {
                assertEquals(new UpgradeQuote(800-200*i,8-2*i,i),
                        db.supplyAsync(c->UpgradeQuote.read(c,id,1,ring,"stone_t1")).join().orElseThrow());
                var miss=engine.upgrade(UUID.randomUUID(),id,sword.instanceId(),i).join();
                assertEquals(TransactionCoordinator.TxStatus.COMMITTED_DELIVERED,miss.status());
                assertEquals(Tier.T1,miss.updatedItem().tier());
            }
            db.supplyAsync(c->{
                assertTrue(UpgradeQuote.read(c,id,1,sword,"stone_t1").isEmpty());
                assertTrue(UpgradeQuote.read(c,id,2,ring,"stone_t1").isEmpty());
                assertTrue(UpgradeQuote.read(c,UUID.randomUUID(),1,ring,"stone_t1").isEmpty());
                assertTrue(UpgradeQuote.read(c,id,1,ring.withTier(Tier.T2),"stone_t2").isEmpty());
                return null;
            }).join();
            var quote=db.supplyAsync(c->UpgradeQuote.read(c,id,1,ring,"stone_t1")).join().orElseThrow();
            assertEquals(new UpgradeQuote(200,2,3),quote);
            var lore=BlacksmithGui.upgradePreview(ring,registry,config,quote).stream()
                    .map(PlainTextComponentSerializer.plainText()::serialize).toList();
            assertTrue(lore.stream().anyMatch(line->line.contains("100%")));
            assertTrue(lore.stream().anyMatch(line->line.contains("3/3")));
            assertFalse(lore.stream().anyMatch(line->line.contains("85%") || line.contains("Thất bại")));
            var hit=engine.upgrade(UUID.randomUUID(),id,ring.instanceId(),0).join();
            assertEquals(TransactionCoordinator.TxStatus.COMMITTED_DELIVERED,hit.status());
            assertEquals(Tier.T2,hit.updatedItem().tier());
            var latest=db.forGeneration(id,1,c->items.findById(c,sword.instanceId())).join().orElseThrow();
            assertEquals(new UpgradeQuote(0,0,0),
                    db.supplyAsync(c->UpgradeQuote.read(c,id,1,latest,"stone_t1")).join().orElseThrow());
            assertEquals(new UpgradeQuote(0,0,1),
                    db.supplyAsync(c->UpgradeQuote.read(c,id,1,hit.updatedItem(),"stone_t2")).join().orElseThrow());
        } finally { db.shutdown(); }
    }

    @Test void selectionAndSpendingInvalidateLateQuotes() {
        var state = new BlacksmithGui.SessionState();
        state.setActiveTab(BlacksmithGui.Tab.TIER_UPGRADE);
        assertNull(state.startPriceRead());
        BlacksmithGui.applyContentSelection(state,"item:a");
        var first = state.startPriceRead();
        assertNotNull(first);
        BlacksmithGui.applyContentSelection(state,"item:b");
        BlacksmithGui.applyContentSelection(state,"item:a");
        assertNull(state.startPriceRead());
        assertFalse(state.consumePriceRead(first));
        var next = state.startPriceRead();
        assertNotNull(next);
        assertFalse(state.consumePriceRead(first));
        assertTrue(state.consumePriceRead(next));
        var pending = state.startPriceRead();
        state.beginAction(UUID.randomUUID());
        assertFalse(state.consumePriceRead(pending));
        assertNull(state.startPriceRead());
    }
}

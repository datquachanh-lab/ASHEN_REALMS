package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.character.*;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.crafting.*;
import com.ashenrealms.rpg.gui.StarterSelection;
import com.ashenrealms.rpg.items.*;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.world.valthera.*;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.EnumSource;
import static org.junit.jupiter.api.Assertions.*;
import static com.ashenrealms.rpg.crafting.TransactionCoordinator.TxStatus.*;

class EarnedWeaponTest {
    @TempDir Path dir;
    final GenerationIdentityTest f=new GenerationIdentityTest();

    @AfterEach void close(){f.close();}

    @ParameterizedTest @EnumSource(PlayerClass.class)
    void fromEmptyWalletToDeliveredWeapon(PlayerClass job) throws Exception {
        var cfg=Path.of("src/main/resources/config");
        var items=ItemConfigLoader.loadFromPaths(cfg.resolve("items.yml"),cfg.resolve("runes.yml"));
        var recipes=CraftingConfigLoader.loadRecipes(cfg.resolve("recipes.yml"));
        var recipe=StarterSelection.quote(job,items,recipes);
        var rules=Valthera.load(Files.writeString(dir.resolve("valthera-layout.yml"),"world: floor_01_valthera\nterrain: v4\n"));
        assertTrue(rules.atlas().terrainV4());
        f.dir=dir;
        f.open();
        var id=f.u;
        var epoch=f.manager.sessions().beginSession(id).sessionEpoch();
        assertTrue(f.manager.loadPlayer(id,"QA",epoch).join().isEmpty());
        assertTrue(f.manager.selectRace(id,"QA",Race.HUMAN).join().isSuccess());
        assertTrue(f.manager.selectGender(id,1,epoch,CharacterGender.MALE).join());
        assertEquals(SelectionResult.TUTORIAL_NOT_COMPLETED,f.manager.selectClass(id,job).join());
        var training=f.manager.completeValtheraTraining(id,1,epoch,false).join();
        assertTrue(training.completed());
        assertFalse(training.awarded());
        assertTrue(f.manager.selectClass(id,job).join().isSuccess());
        var forge=new DualMaterialCraftingEngine(f.coordinator(),items,recipes);
        balance(recipe,0,0,0);
        assertEquals(REJECTED_INSUFFICIENT_RESOURCES,
                forge.craft(UUID.randomUUID(),id,recipe.id(),Tier.T1,(owner,row)->fail()).join().status());
        assertEquals(0,f.scalar("SELECT count(*) FROM item_instances"));
        var loot=new ValtheraLoot(f.db,rules,f.manager);
        var hunt=new PineHarvest(rules,121);
        long gold=0,a=0,b=0;
        Set<UUID> receipts=new HashSet<>();
        while(gold<recipe.goldCost() || a<recipe.materialAAmount() || b<recipe.materialBAmount()){
            assertTrue(receipts.size()<500,"No affordable weapon in first zone");
            var kill=hunt.next(id,f.row().getLevel());
            var reward=hunt.settle(loot,kill);
            assertTrue(reward.creditedNow());
            assertTrue(receipts.add(reward.receipt()));
            gold+=reward.gold();
            a+=reward.materials().getOrDefault(recipe.materialAId(),0);
            b+=reward.materials().getOrDefault(recipe.materialBId(),0);
            if(receipts.size()==1)assertFalse(loot.settleHunt(kill,null,List.of()).join().creditedNow());
            balance(recipe,gold,a,b);
        }
        assertEquals(receipts.size(),new PineHarvest(rules,121).estimate(recipe));
        long remaining=gold-recipe.goldCost();
        long leftA=a-recipe.materialAAmount(),leftB=b-recipe.materialBAmount();
        UUID tx=UUID.randomUUID();
        var count=new AtomicInteger();
        var result=forge.craft(tx,id,recipe.id(),Tier.T1,(owner,row)->{
            assertEquals(id,owner);
            assertEquals(1,row.generation());
            assertEquals(tx,row.txId());
            return count.incrementAndGet()==1;
        }).join();
        assertEquals(COMMITTED_DELIVERED,result.status());
        assertEquals(1,count.get());
        var item=result.updatedItem();
        assertEquals(recipe.templateId(),item.templateId());
        assertEquals(Tier.T1,item.tier());
        assertEquals(1,item.generation());
        assertTrue(item.isOwnedBy(id));
        balance(recipe,remaining,leftA,leftB);
        f.manager.unloadPlayer(id,epoch).join();
        f.restart();
        assertEquals(job,f.row().getPlayerClass());
        balance(recipe,remaining,leftA,leftB);
        forge=new DualMaterialCraftingEngine(f.coordinator(),items,recipes);
        assertEquals(IDEMPOTENT_REPLAY,forge.craft(tx,id,recipe.id(),Tier.T1,(owner,row)->fail()).join().status());
        balance(recipe,remaining,leftA,leftB);
        assertTrue(receipts.add(tx));
        f.db.forGeneration(id,1,c->{
            assertEquals(List.of(item),f.items.findByOwner(c,id));
            for(var key:receipts){
                var entry=f.ledger.findByTxId(c,key).orElseThrow();
                assertTrue(entry.intact());
                assertEquals(id,entry.ownerUuid());
                assertEquals(1,entry.generation());
                assertEquals(ItemTransactionLedger.TxState.DELIVERED,entry.state());
                assertNull(entry.attempt());
            }
            return true;
        }).join();
        assertEquals(receipts.size(),f.scalar("SELECT count(*) FROM item_tx_ledger"));
        int[] sample=new int[4096];
        int shortGold=0,shortA=0,shortB=0;
        for(int i=0;i<sample.length;i++){
            var run=new PineHarvest(rules,i);
            sample[i]=run.estimate(recipe,true);
            if(run.missingGold())shortGold++;
            if(run.missingA())shortA++;
            if(run.missingB())shortB++;
            assertEquals(sample[i]>27,run.missingGold() || run.missingA() || run.missingB());
        }
        System.out.printf("GAPS121 %s gold=%d %s=%d %s=%d%n",job.name(),shortGold,
                recipe.materialAId(),shortA,recipe.materialBId(),shortB);
        Arrays.sort(sample);
        System.out.printf("PINE121 %s %s price=%d kills=%d gold=%d a=%d b=%d level=%d p50=%d p90=%d max=%d%n",
                job.name(),recipe.templateId(),recipe.goldCost(),receipts.size()-1,gold,a,b,f.row().getLevel(),
                sample[2047],sample[3686],sample[4095]);
    }

    private void balance(CraftingRecipe recipe,long gold,long a,long b) {
        f.db.forGeneration(f.u,1,c->{
            assertEquals(gold,f.players.findGold(c,f.u).orElseThrow());
            assertEquals(a,f.wallet.getBalance(c,f.u,recipe.materialAId()));
            assertEquals(b,f.wallet.getBalance(c,f.u,recipe.materialBId()));
            return true;
        }).join();
    }
}

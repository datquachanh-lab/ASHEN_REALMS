package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.crafting.*;
import com.ashenrealms.rpg.database.*;
import com.ashenrealms.rpg.items.*;
import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.race.Race;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.nio.file.Path;
import java.util.*;
import java.util.logging.Logger;
import static org.junit.jupiter.api.Assertions.*;

class FusionBudgetTest {
    final UUID id=UUID.randomUUID();
    final EnhancementConfig config=CraftingConfigLoader.loadEnhancement(Path.of("src/main/resources/config/enhancement.yml"));
    FusionBudgetTest() throws Exception {}
    ItemInstance item(UUID owner,long generation,Tier tier) {
        return new ItemInstance(UUID.randomUUID(),owner,"test",Rarity.COMMON,tier,DurabilityState.full(100),
                0,0,SocketState.EMPTY,generation);
    }
    String text(Tier t,long gold,long source,ItemInstance... items) {
        return FusionBudget.describe(id,1,List.of(items),t,config,new CraftingBalances(gold,source,2))
                .stream().map(PlainTextComponentSerializer.plainText()::serialize).toList().toString();
    }
    @Test void departureCountsFutureTransitionsButNeverClaimsTravelIsLocked(){
        for(int f=1;f<=6;f++){
            Tier t=Tier.fromValue(f);
            var rule=config.findUpgradeRule(t).orElseThrow();
            var a=item(id,1,t);
            var b=item(id,1,Tier.T1);
            var worn=List.of(a,b,b,item(id,1,Tier.T7),item(id,2,t),item(UUID.randomUUID(),1,t),
                    item(id,1,t).withDurability(a.durability().withDamage(100)));
            long need=rule.stoneCost()*2;
            var low=new com.ashenrealms.rpg.world.valthera.ValtheraJournal.ForgeBudget(rule,"stone_t"+f,need-1);
            var msg=FusionBudget.departure(f,id,1,worn,low).toString();
            assertTrue(msg.contains("Thiếu 1 đá "+t)&&msg.contains("/ashen hunt"));
            assertEquals(f>1,msg.contains("1 món cần nâng các bậc trước"));
            assertEquals(f==6,msg.contains("Aetherion"));
            var exact=new com.ashenrealms.rpg.world.valthera.ValtheraJournal.ForgeBudget(rule,"stone_t"+f,need);
            var ready=FusionBudget.departure(f,id,1,worn,exact).toString();
            assertTrue(ready.contains("Giữ lại "+need+" viên"));
            assertFalse(ready.contains("Thiếu"));
            assertTrue(FusionBudget.departure(f,id,1,List.of(item(id,1,Tier.T7)),low).isEmpty());
            assertTrue(FusionBudget.departure(f+1,id,1,worn,low).isEmpty());
            assertTrue(FusionBudget.departure(f,id,1,worn,null).isEmpty());
        }
    }

    @Test void exactOrOneShortAcrossEveryFusionTier(){
        for(var t:Tier.values()){
            if(t.isMax())continue;
            var one=item(id,1,t);
            var two=item(id,1,t);
            long need=2*config.findUpgradeRule(t).orElseThrow().stoneCost();
            var exact=text(t,100,need+5,one,two);
            assertTrue(exact.contains("Giữ "+need+" đá")&&exact.contains("Sau ghép còn "+need+" đá"));
            assertFalse(exact.contains("thiếu"));
            var shortByOne=text(t,100,need+4,one,two);
            assertTrue(shortByOne.contains("Sẽ thiếu 1 đá "+t+" để nâng."));
            assertTrue(shortByOne.contains("/ashen hunt"));
        }
    }
    @Test void onlyCurrentEffectiveMatchingInstancesCountOnce(){
        var a=item(id,1,Tier.T5);
        var text=text(Tier.T5,100,10,a,a,item(id,2,Tier.T5),item(UUID.randomUUID(),1,Tier.T5),
                item(id,1,Tier.T4),item(id,1,Tier.T7),item(id,1,Tier.T5).withDurability(a.durability().withDamage(100)));
        assertTrue(text.contains("Giữ 6 đá")&&text.contains("Sẽ thiếu 1 đá"));
        assertFalse(text(Tier.T5,100,5,item(id,1,Tier.T1)).contains("Giữ"));
    }
    @Test void absentWalletIsNotZeroAndUnaffordableFusionIsNotProjected(){
        assertTrue(FusionBudget.describe(id,1,List.of(),Tier.T6,config,null).isEmpty());
        var absent=text(Tier.T6,99,4);
        assertTrue(absent.contains("Thiếu 1 vàng")&&absent.contains("Thiếu 1 đá T6"));
        assertFalse(absent.contains("Sau ghép"));
        assertFalse(text(Tier.T5,99,15).contains("Sau ghép"));
        assertTrue(text(Tier.T5,100,5).contains("T5 ×5 · T6 ×2"));
    }
    @Test void ignoresOldReadAfterSelectionReturnsToSameTierOrChangesTab(){
        var state=new BlacksmithGui.SessionState();
        state.setActiveTab(BlacksmithGui.Tab.STONE_FUSION);
        var old=state.startPriceRead();
        assertNotNull(old);
        state.setSelectedFusionSourceTier(Tier.T4);
        state.setSelectedFusionSourceTier(Tier.T1);
        assertNull(state.startPriceRead());
        var price=new CraftingBalances(111,3,4);
        assertFalse(state.finishPriceRead(old,price));
        var next=state.startPriceRead();
        assertNotNull(next);
        state.setActiveTab(BlacksmithGui.Tab.CRAFT_T1);
        assertFalse(state.finishPriceRead(next,price));
        state.setActiveTab(BlacksmithGui.Tab.STONE_FUSION);
        var late=state.startPriceRead();
        state.beginAction(UUID.randomUUID());
        assertFalse(state.finishPriceRead(late,price));
        assertNull(state.startPriceRead());
    }
    @Test void readsBothStoneBalancesForGenerationWithoutMutation(@TempDir Path dir) throws Exception {
        var db=new DatabaseManager(dir.resolve("stones.db").toFile(),DatabaseManager.identityMigrations(),Logger.getAnonymousLogger());
        db.initialize();
        try{
            var players=new CharacterRepository();
            var wallet=new MaterialWalletRepository();
            assertTrue(db.forCharacter(id,c->players.insert(c,CharacterData.createNew(id,"QA",Race.HUMAN,1,123))).join());
            db.forGeneration(id,1,c->{
                players.creditGold(c,id,200,234).orElseThrow();
                wallet.credit(c,id,"stone_t5",11);
                wallet.credit(c,id,"stone_t6",7);
                return null;
            }).join();
            for(int i=0;i<2;i++)
                assertEquals(new CraftingBalances(200,11,7),db.supplyAsync(c->CraftingBalances.read(c,id,1,"stone_t5","stone_t6")).join().orElseThrow());
            assertTrue(db.supplyAsync(c->CraftingBalances.read(c,id,2,"stone_t5","stone_t6")).join().isEmpty());
        }finally{db.shutdown();}
    }
}

package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.crafting.*;
import com.ashenrealms.rpg.items.*;
import com.ashenrealms.rpg.classes.PlayerClass;
import java.nio.file.*;
import java.util.*;

/** Disposable advanced profile. No real stack or client. No quest, seal or kill records seeded. */
public final class JournalFixture {
    static void check(boolean ok){if(!ok)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        Path dir=Files.createDirectory(Path.of("gate-input"));
        var x=new ValtheraJournalTest();
        x.open(dir);
        try{
            var f=x.f;
            var owner=x.actor;
            var cfg=Path.of("src/main/resources/config");
            var registry=ItemConfigLoader.loadFromPaths(cfg.resolve("items.yml"),cfg.resolve("runes.yml"));
            var recipes=CraftingConfigLoader.loadRecipes(cfg.resolve("recipes.yml"));
            var config=CraftingConfigLoader.loadEnhancement(cfg.resolve("enhancement.yml"));
            check(f.db.forGeneration(owner,1,c->{
                var data=f.players.findByUuid(c,owner).orElseThrow();
                data.setLevel(50);
                data.setGold(50000);
                for(int i=1;i<=14;i++)f.wallet.credit(c,owner,"mat_floor_"+String.format(Locale.ROOT,"%02d",i),50);
                for(int i=1;i<=6;i++)f.wallet.credit(c,owner,"stone_t"+i,10);
                return f.players.update(c,data)&&f.players.updateTutorialCompleted(c,owner,true)
                    &&f.players.updatePlayerClass(c,owner,PlayerClass.VANGUARD,false);
            }).join());
            var engine=new DualMaterialCraftingEngine(f.coordinator(),registry,recipes);
            var recipe=recipes.findByTemplateId("armor_ashen_helmet").orElseThrow();
            var craft=engine.craft(UUID.randomUUID(),owner,recipe.id(),Tier.T1,(id,tx)->id.equals(owner)).join();
            check(craft.status()==TransactionCoordinator.TxStatus.COMMITTED_DELIVERED);
            var up=new TierUpgradeEngine(f.coordinator(),registry,config,()->0);
            for(int i=1;i<=7;i++){
                var item=f.db.forGeneration(owner,1,c->f.items.findByOwner(c,owner).getFirst()).join();
                check(item.tier().getValue()==i&&item.revision()==i-1&&item.generation()==1);
                if(i<7)check(up.upgrade(UUID.randomUUID(),owner,item.instanceId(),item.revision()).join().status()
                    ==TransactionCoordinator.TxStatus.COMMITTED_DELIVERED);
            }
            Files.writeString(dir.resolve("owners.txt"),owner.toString(),StandardOpenOption.CREATE_NEW);
        }finally{x.close();}
    }
}

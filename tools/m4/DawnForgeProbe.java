package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.crafting.*;
import com.ashenrealms.rpg.items.*;
import com.ashenrealms.rpg.world.valthera.*;
import java.nio.file.*;
import java.util.*;
import static com.ashenrealms.rpg.database.OnboardingProbe.check;

public final class DawnForgeProbe {
    static final String SMITH="npc_world_01_blacksmith";
    static final String[] MOBS={"valthera_ash_boar","valthera_ashen_wolf"};
    static final Map<PlayerClass,String> WEAPONS=Map.of(
        PlayerClass.VANGUARD,"wpn_vanguard_greatsword",PlayerClass.ARCANIST,"wpn_arcanist_staff",
        PlayerClass.RANGER,"wpn_ranger_longbow",PlayerClass.WARDEN,"wpn_warden_tower_mace");
    public static void main(String[] args)throws Exception{
        var f=new GenerationIdentityTest();
        f.dir=Path.of(args[0]);
        f.open();
        try{
            var cfg=Path.of("src/main/resources/config");
            var registry=ItemConfigLoader.loadFromPaths(cfg.resolve("items.yml"),cfg.resolve("runes.yml"));
            var recipes=CraftingConfigLoader.loadRecipes(cfg.resolve("recipes.yml"));
            var enhancement=CraftingConfigLoader.loadEnhancement(cfg.resolve("enhancement.yml"));
            var craft=new DualMaterialCraftingEngine(f.coordinator(),registry,recipes);
            var upgrade=new TierUpgradeEngine(f.coordinator(),registry,enhancement,new SplittableRandom(71)::nextDouble);
            var rules=Valthera.load();
            var journal=new ValtheraJournal(f.db,rules,f.manager::syncCachedGold);
            var loot=new ValtheraLoot(f.db,rules,f.manager);
            var delivered=new HashSet<UUID>();
            for(String name:Files.readAllLines(f.dir.resolve("ids"))){
                var id=UUID.fromString(name);
                var epoch=f.manager.sessions().beginSession(id).sessionEpoch();
                var hero=f.manager.loadPlayer(id,"NewHero",epoch).join().orElseThrow();
                var template=WEAPONS.get(hero.getPlayerClass());
                int kills=0,attempts=0,meadow=0;
                ItemInstance item=null;
                while(true){
                    var stock=f.db.forGeneration(id,1,c->f.wallet.getAllBalances(c,id)).join();
                    if(item==null && kills>=8 && stock.getOrDefault("mat_floor_01",0L)>=4 && stock.getOrDefault("mat_floor_02",0L)>=2){
                        meadow=kills;
                        var quest=journal.visit(id,1,"npc_world_01_quest").join();
                        check(quest.completed()==2&&quest.award().gold()==300,"meadow");
                        var result=craft.craft(UUID.randomUUID(),id,"recipe_"+template,Tier.T1,
                            (who,receipt)->who.equals(id)&&delivered.add(who)).join();
                        check(result.status()==TransactionCoordinator.TxStatus.COMMITTED_DELIVERED,"craft "+result);
                        item=result.updatedItem();
                        check(item.templateId().equals(template)&&item.generation()==1&&item.ownerUuid().equals(id)
                            &&item.tier()==Tier.T1&&item.revision()==0,"initial weapon");
                        check(journal.visit(id,1,SMITH).join().completed()==2,"T1 cannot clear");
                        continue;
                    }
                    var current=f.manager.getCached(id).orElseThrow();
                    if(item!=null&&stock.getOrDefault("stone_t1",0L)>=2&&current.getGold()>=200){
                        var tx=upgrade.upgrade(UUID.randomUUID(),id,item.instanceId(),item.revision()).join();
                        check(tx.status()==TransactionCoordinator.TxStatus.COMMITTED_DELIVERED,"upgrade "+tx);
                        var next=tx.updatedItem();
                        check(next.instanceId().equals(item.instanceId())&&next.revision()==++attempts,"revision");
                        item=next;
                        var report=journal.visit(id,1,SMITH).join();
                        if(item.tier()==Tier.T2){
                            check(report.completed()==3&&report.award().gold()==300,"T2");
                            check(journal.visit(id,1,SMITH).join().award()==null,"repeat");
                            break;
                        }
                        check(report.completed()==2&&report.award()==null,"miss");
                        continue;
                    }
                    check(kills<600,"hunt ceiling "+template+" "+stock);
                    var kill=new ValtheraLoot.Kill(UUID.randomUUID(),id,1,MOBS[kills%2],3,current.getLevel());
                    check(loot.settle(kill).join().creditedNow(),"loot");
                    kills++;
                }
                f.manager.unloadPlayer(id,epoch).join();
                System.out.println("forge "+name+" "+template+" "+meadow+" "+kills+" "+attempts);
            }
            check(delivered.size()==56,"deliveries");
        }finally{f.close();}
    }
}

package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.crafting.*;
import com.ashenrealms.rpg.items.*;
import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.GuardianTrial.*;
import com.ashenrealms.rpg.world.valthera.ValtheraLoot.Kill;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.classes.PlayerClass;
import java.nio.file.*;
import java.util.*;

/** Offline V4 journey. No direct SQL grants. Synthetic encounters and one simulated inventory acknowledgement. */
public final class ClimbFixture {
    final ValtheraJournalTest test=new ValtheraJournalTest();
    final GenerationIdentityTest db=test.f;
    final Random spawn=new Random(91731);
    final Path cfg=Path.of("src/main/resources/config"),layout=Path.of("review/m4/terrain-v4");
    final Valthera rules=Valthera.load(layout.resolve("valthera-layout.yml"));
    final Sylvaris forest=new Sylvaris(layout);
    final Khazrund mine=new Khazrund(forest.book(),layout);
    final FrontierRoute route=new FrontierRoute(forest,mine,List.of(new Frontier(forest.book(),4,layout),
            new Frontier(forest.book(),5,layout),new Frontier(forest.book(),6,layout),new Frontier(forest.book(),7,layout)));
    final ItemRegistry registry=ItemConfigLoader.loadFromPaths(cfg.resolve("items.yml"),cfg.resolve("runes.yml"));
    final EnhancementConfig upgrades=CraftingConfigLoader.loadEnhancement(cfg.resolve("enhancement.yml"));
    final CraftingRecipe recipe=CraftingConfigLoader.loadRecipes(cfg.resolve("recipes.yml")).findByTemplateId("wpn_vanguard_greatsword").orElseThrow();
    ValtheraJournal journal;
    ValtheraLoot loot;
    UUID id,sword;
    int floor,n,attempts,ack;
    UpperHunts upper;
    HuntingAtlas.Floor atlas;
    ValtheraQuests q;
    ValtheraJournal.Visit visit;
    ClimbFixture()throws Exception{}
    static void check(boolean b,String m){if(!b)throw new AssertionError(m);}
    public static void main(String[] args)throws Exception{
        Path out=Files.createDirectory(Path.of(args[0],"run"));
        new ClimbFixture().run(out);
    }
    void bind(){
        journal=new ValtheraJournal(db.db,rules,db.manager::syncCachedGold);
        loot=new ValtheraLoot(db.db,rules,db.manager,forest,mine,route);
    }
    void run(Path dir)throws Exception{
        test.open(dir);
        try{
            id=test.actor;
            check(db.db.forGeneration(id,1,c->db.players.updateTutorialCompleted(c,id,true)
                    && db.players.updatePlayerClass(c,id,PlayerClass.VANGUARD,false)).join(),"training");
            check(db.row().getLevel()==1&&db.row().getXp()==0&&db.row().getGold()==0&&bag().isEmpty()&&item()==null,"not empty");
            bind();
            for(floor=1;floor<=7;floor++){
                upper=switch(floor){case 1->null;case 2->forest;case 3->mine;default->route.floor(floor);};
                atlas=upper==null?rules.atlas():upper.atlas();
                q=upper==null?rules.quests():upper.quests();
                check(atlas.terrainV4(),"layout");
                n=attempts=0;
                inspect();
                check(visit.completed()==0,"wrong floor");
                turn(1);
                var ordinary=q.objectives().getFirst();
                while(missing(ordinary)||visit.supplies().stream().anyMatch(s->s.available()<s.required())){
                    roam(missing(ordinary)?ordinary:null);
                    inspect();
                }
                turn(2);
                while(!forge())roam(null);
                inspect();
                check(visit.forgeCheck()==ValtheraJournal.ForgeCheck.READY,"proof");
                turn(3);
                var elite=q.objectives().get(1);
                while(missing(elite)){roam(elite);inspect();}
                var mini=q.objectives().get(2);
                while(missing(mini)){
                    var t=atlas.territories().stream().filter(a->mini.species().contains(a.mob())).findFirst().orElseThrow();
                    encounter(t.mob(),t.center());inspect();
                }
                turn(4);
                int goal=visit.requiredLevel();
                while(db.row().getLevel()<goal)roam(null);
                int level=db.row().getLevel();
                var member=new Member(new Life(new SessionKey(id,10+floor),1,UUID.randomUUID()),1,level);
                var trial=GuardianTrial.prepare(rules,journal,List.of(new Entry(member,new Valthera.Point(atlas.arena().x(),atlas.arena().z()))),upper,forest,route).join();
                UUID eid=UUID.randomUUID();
                trial.begin(eid,List.of(member));
                var boss=upper==null?rules.registry().get(atlas.guardian()):upper.guardian();
                var victory=trial.finish(new Kill(eid,id,1,boss.id(),boss.maxLevel(),level),member.life(),List.of(member)).getFirst();
                check(loot.guardian(victory).join().creditedNow()&&!loot.guardian(victory).join().creditedNow(),"boss receipt");
                n++;
                turn(5);
                check(visit.passageOpen(),"locked");
                var before=item();
                db.close();
                Path source=dir.resolve("fixture.db");
                for(String ext:List.of("-wal","-shm","-journal"))check(!Files.exists(dir.resolve("fixture.db"+ext)),"sidecar");
                Files.copy(source,dir.resolve("floor-"+floor+".db"));
                db.open();bind();inspect();
                check(visit.passageOpen()&&visit.completed()==5&&visit.firstGuardian()!=null&&before.equals(item()),"restart");
                System.out.println("climb-floor "+floor+" "+n+" "+db.row().getLevel()+" "+db.row().getGold()+" "+attempts+" "+before.revision());
            }
            check(ack==1&&journal.directory(id,1,forest,route).join().exits()==7,"final");
            System.out.println("climb-complete "+id+" "+sword);
        }finally{test.close();}
    }
    void inspect(){visit=journal.inspect(id,1,floor,forest,route).join();}
    boolean missing(ValtheraQuests.Objective obj){return visit.counts().get(obj.name())<obj.required();}
    void turn(int step){
        String npc=q.giver(step);
        visit=(switch(floor){
            case 1->journal.visit(id,1,npc);
            case 2->journal.visitForest(id,1,npc,forest);
            case 3->journal.visitMines(id,1,npc,forest,mine);
            default->journal.visitFrontier(id,1,npc,route,floor);
        }).join();
        check(visit.completed()==step&&visit.award()!=null,"turn "+floor+" "+step+" "+visit);
        inspect();
        System.out.println("climb-step "+floor+" "+step+" "+n+" "+visit.level()+" "+visit.gold());
    }
    void roam(ValtheraQuests.Objective obj){
        int lv=db.row().getLevel(),gap=100,chosen=-1,ties=0;
        for(int i=0;i<6;i++){
            var z=atlas.zones().get(i);
            if(obj!=null&&(obj.step()==2?Collections.disjoint(z.normal(),obj.species()):!obj.species().contains(z.elite())))continue;
            int d=Math.max(0,Math.max(atlas.low(i)-lv,lv-atlas.high(i)));
            if(d<gap){gap=d;ties=0;}
            if(d==gap&&spawn.nextInt(++ties)==0)chosen=i;
        }
        encounter(atlas.zones().get(chosen).roll(spawn),atlas.waypoint(chosen).orElseThrow());
    }
    void encounter(String mob,HuntingAtlas.Site s){
        if(++n>25000)throw new AssertionError("stalled "+floor+" "+visit+" "+bag());
        var p=new Valthera.Point(s.x()+.5,s.z()+.5);
        int ml=upper==null?rules.levelAt(rules.registry().get(mob),p,spawn):upper.level(upper.book().require(upper.worldName(),mob).mob(),p,spawn);
        var kill=new Kill(UUID.randomUUID(),id,1,mob,ml,db.row().getLevel());
        check(loot.settle(kill).join().creditedNow(),"settle");
        if(n%250==0){
            check(!loot.settle(kill).join().creditedNow(),"replay");
            System.out.println("climb-hunt "+floor+" "+n+" "+db.row().getLevel());
        }
    }
    Map<String,Long> bag(){return db.db.forGeneration(id,1,c->db.wallet.getAllBalances(c,id)).join();}
    ItemInstance item(){
        var all=db.db.forGeneration(id,1,c->db.items.findByOwner(c,id)).join();
        check(all.size()<=1,"duplicate");
        return all.isEmpty()?null:all.getFirst();
    }
    boolean forge()throws java.io.IOException{
        var bag=bag();
        if(sword==null){
            if(db.row().getGold()<recipe.goldCost()||bag.getOrDefault(recipe.materialAId(),0L)<recipe.materialAAmount()
                    ||bag.getOrDefault(recipe.materialBId(),0L)<recipe.materialBAmount())return false;
            var craft=new DualMaterialCraftingEngine(db.coordinator(),registry,CraftingConfigLoader.loadRecipes(cfg.resolve("recipes.yml")));
            var result=craft.craft(UUID.randomUUID(),id,recipe.id(),Tier.T1,(owner,tx)->owner.equals(id)&&++ack==1).join();
            check(result.status()==TransactionCoordinator.TxStatus.COMMITTED_DELIVERED,"craft "+result);
            sword=item().instanceId();
        }
        var current=item();
        check(sword.equals(current.instanceId())&&current.generation()==1&&current.isOwnedBy(id),"owner");
        if(current.tier().getValue()>=q.forgeTier())return true;
        var rule=upgrades.findUpgradeRule(current.tier()).orElseThrow();
        String key=registry.findStone(rule.stoneTier()).orElseThrow().id();
        if(db.row().getGold()<rule.goldCost()||bag.getOrDefault(key,0L)<rule.stoneCost())return false;
        var tx=new TierUpgradeEngine(db.coordinator(),registry,upgrades,Math::random)
                .upgrade(UUID.randomUUID(),id,sword,current.revision()).join();
        check(tx.status()==TransactionCoordinator.TxStatus.COMMITTED_DELIVERED,"upgrade "+tx);
        attempts++;
        var next=item();
        check(next.revision()==current.revision()+1&&sword.equals(next.instanceId()),"revision");
        return next.tier().getValue()>=q.forgeTier();
    }
}

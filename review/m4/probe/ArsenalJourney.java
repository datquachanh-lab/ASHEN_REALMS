package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.crafting.*;
import com.ashenrealms.rpg.items.*;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.GuardianTrial.*;
import com.ashenrealms.rpg.world.valthera.ValtheraLoot.Kill;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.classes.PlayerClass;
import java.nio.file.*;
import java.util.*;
import static com.ashenrealms.rpg.database.ClimbFixture.check;

/** Isolated Core journeys. Inventory acknowledgement and hunt outcomes are synthetic. */
public final class ArsenalJourney {
    final ClimbFixture s=new ClimbFixture();
    final GenerationIdentityTest db=s.db;
    final CraftingRecipeRegistry recipes=CraftingConfigLoader.loadRecipes(s.cfg.resolve("recipes.yml"));
    final Map<String,UUID> ids=new LinkedHashMap<>();
    final Set<UUID> acks=new HashSet<>();
    ArsenalJourney()throws Exception{}
    int unlock(CraftingRecipe r){
        return Math.max(s.registry.findMaterial(r.materialAId()).orElseThrow().floor(),
                s.registry.findMaterial(r.materialBId()).orElseThrow().floor());
    }
    Map<String,ItemInstance> items(){
        var result=new TreeMap<String,ItemInstance>();
        for(var i:db.db.forGeneration(s.id,1,c->db.items.findByOwner(c,s.id)).join()){
            check(i.isOwnedBy(s.id)&&i.generation()==1&&result.put(i.templateId(),i)==null,"ownership");
        }
        return result;
    }
    void craft(CraftingRecipe r){
        int start=s.n;
        for(;;){
            var bag=s.bag();
            if(db.row().getGold()>=r.goldCost()&&bag.getOrDefault(r.materialAId(),0L)>=r.materialAAmount()
                    &&bag.getOrDefault(r.materialBId(),0L)>=r.materialBAmount())break;
            check(s.n-start<500,"materials "+r+" "+bag);
            s.roam(null);
        }
        var cash=db.row().getGold();
        var expected=new HashMap<>(s.bag());
        expected.merge(r.materialAId(),-r.materialAAmount(),Long::sum);
        expected.merge(r.materialBId(),-r.materialBAmount(),Long::sum);
        expected.values().removeIf(v->v==0);
        var before=items();
        UUID tx=UUID.randomUUID();
        var result=new DualMaterialCraftingEngine(db.coordinator(),s.registry,recipes)
            .craft(tx,s.id,r.id(),Tier.T1,(owner,key)->owner.equals(s.id)&&acks.add(tx)).join();
        check(result.status()==TransactionCoordinator.TxStatus.COMMITTED_DELIVERED&&acks.contains(tx),"craft "+result);
        var after=items();
        var made=after.remove(r.templateId());
        check(made!=null&&made.tier()==Tier.T1&&made.revision()==0&&after.equals(before),"other items");
        check(!ids.containsValue(made.instanceId())&&ids.put(r.templateId(),made.instanceId())==null,"duplicate");
        var paid=new HashMap<>(s.bag());
        paid.values().removeIf(v->v==0);
        check(cash-r.goldCost()==db.row().getGold()&&paid.equals(expected),"payment");
        System.out.println("arsenal-craft "+s.id+" "+s.floor+" "+r.templateId()+" "+made.instanceId()+" "+tx+" "+r.goldCost()+" "+(s.n-start));
    }
    void upgrade(String main){
        for(;;){
            var before=items();
            var weapon=before.remove(main);
            if(weapon.tier().getValue()>=s.q.forgeTier())return;
            var rule=s.upgrades.findUpgradeRule(weapon.tier()).orElseThrow();
            var key=s.registry.findStone(rule.stoneTier()).orElseThrow().id();
            if(db.row().getGold()<rule.goldCost()||s.bag().getOrDefault(key,0L)<rule.stoneCost()){s.roam(null);continue;}
            var tx=new TierUpgradeEngine(db.coordinator(),s.registry,s.upgrades,Math::random)
                    .upgrade(UUID.randomUUID(),s.id,weapon.instanceId(),weapon.revision()).join();
            check(tx.status()==TransactionCoordinator.TxStatus.COMMITTED_DELIVERED,"upgrade "+tx);
            var after=items();
            var updated=after.remove(main);
            check(before.equals(after)&&updated.instanceId().equals(ids.get(main))&&updated.revision()==weapon.revision()+1,"bad revision");
        }
    }
    void run(Path dir,PlayerClass job)throws Exception{
        s.test.open(dir);
        try{
            s.id=s.test.actor;
            check(db.db.forGeneration(s.id,1,c->db.players.updateTutorialCompleted(c,s.id,true)
                    &&db.players.updatePlayerClass(c,s.id,job,false)).join(),"class");
            check(db.row().getLevel()==1&&db.row().getGold()==0&&items().isEmpty()&&s.bag().isEmpty(),"start");
            s.bind();
            var choices=recipes.getRecipes().values().stream().filter(r->r.templateId().startsWith("wpn_"+job.name().toLowerCase(Locale.ROOT)+"_")).toList();
            check(choices.size()==3&&choices.stream().filter(r->unlock(r)==1).count()==1,"recipes");
            var main=choices.stream().filter(r->unlock(r)==1).findFirst().orElseThrow().templateId();
            for(int f=1;f<=7;f++){
                s.floor=f;
                s.upper=switch(f){case 1->null;case 2->s.forest;case 3->s.mine;default->s.route.floor(f);};
                s.atlas=s.upper==null?s.rules.atlas():s.upper.atlas();
                s.q=s.upper==null?s.rules.quests():s.upper.quests();
                check(s.atlas.terrainV4(),"layout");
                s.n=0;s.inspect();check(s.visit.completed()==0,"quest");s.turn(1);
                var obj=s.q.objectives().getFirst();
                while(s.missing(obj)||s.visit.supplies().stream().anyMatch(a->a.available()<a.required())){
                    s.roam(s.missing(obj)?obj:null);s.inspect();
                }
                s.turn(2);
                for(var r:choices)if(unlock(r)==f)craft(r);
                upgrade(main);s.inspect();
                check(s.visit.forgeCheck()==ValtheraJournal.ForgeCheck.READY,"proof");
                s.turn(3);
                var elite=s.q.objectives().get(1);
                while(s.missing(elite)){s.roam(elite);s.inspect();}
                var mini=s.q.objectives().get(2);
                while(s.missing(mini)){
                    var t=s.atlas.territories().stream().filter(a->mini.species().contains(a.mob())).findFirst().orElseThrow();
                    s.encounter(t.mob(),t.center());s.inspect();
                }
                s.turn(4);
                while(db.row().getLevel()<s.visit.requiredLevel())s.roam(null);
                int level=db.row().getLevel();
                var member=new Member(new Life(new SessionKey(s.id,10+f),1,UUID.randomUUID()),1,level);
                var trial=GuardianTrial.prepare(s.rules,s.journal,List.of(new Entry(member,new Valthera.Point(s.atlas.arena().x(),s.atlas.arena().z()))),s.upper,s.forest,s.route).join();
                var eid=UUID.randomUUID();
                trial.begin(eid,List.of(member));
                var boss=s.upper==null?s.rules.registry().get(s.atlas.guardian()):s.upper.guardian();
                var victory=trial.finish(new Kill(eid,s.id,1,boss.id(),boss.maxLevel(),level),member.life(),List.of(member)).getFirst();
                check(s.loot.guardian(victory).join().creditedNow()&&!s.loot.guardian(victory).join().creditedNow(),"receipt");
                s.turn(5);
                var prev=items();
                var bag=s.bag();
                long gold=db.row().getGold();
                db.restart();s.bind();s.inspect();
                check(s.visit.passageOpen()&&s.visit.completed()==5&&items().equals(prev)&&bag.equals(s.bag())&&gold==db.row().getGold(),"restart");
                System.out.println("arsenal-floor "+job+" "+s.id+" "+f+" "+(s.n+1)+" "+level+" "+gold+" "+prev.size()+" "+prev.get(main).revision());
            }
            check(acks.size()==3&&ids.size()==3&&s.journal.directory(s.id,1,s.forest,s.route).join().exits()==7,"final");
        }finally{s.test.close();}
    }
    public static void main(String[] args)throws Exception{
        var root=Files.createDirectory(Path.of(args[0],"runs"));
        for(var job:PlayerClass.values())new ArsenalJourney().run(Files.createDirectory(root.resolve(job.name())),job);
    }
}

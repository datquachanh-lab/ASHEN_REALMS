package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.crafting.*;
import com.ashenrealms.rpg.items.*;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.world.HuntingAtlas;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.GuardianTrial.*;
import com.ashenrealms.rpg.world.valthera.ValtheraLoot.Kill;
import java.nio.file.*;
import java.util.*;
import static com.ashenrealms.rpg.database.ClimbFixture.check;

/** Two independent lives on one temporary V4 DB. Simulates proximity, attacks and inventory ACKs. */
public final class DuoClimb {
    final ClimbFixture c=new ClimbFixture();
    final GenerationIdentityTest f=c.db;
    final Hunter a=new Hunter(),b=new Hunter();
    final List<Hunter> pair=List.of(a,b);
    final CraftingRecipeRegistry recipes=CraftingConfigLoader.loadRecipes(c.cfg.resolve("recipes.yml"));
    int floor,hunts,eligible;
    DuoClimb() throws Exception {}
    final class Hunter {
        final UUID id=UUID.randomUUID();
        UUID sword;
        int acknowledgements;
        ValtheraJournal.Visit visit;
        void create(){
            var row=f.fresh(id);
            row.setPlayerClass(PlayerClass.VANGUARD);
            row.setTutorialCompleted(true);
            check(f.db.forCharacter(id,conn->f.players.insert(conn,row)).join(),"new character");
            var w=wallet();
            check(w.level()==1&&w.gold()==0&&w.xp()==0&&w.items().isEmpty(),"starting assets");
        }
        ValtheraLoot.HuntWallet wallet(){return c.loot.huntWallet(id,1).join();}
        int level(){return f.db.forGeneration(id,1,conn->f.players.findByUuid(conn,id).orElseThrow().getLevel()).join();}
        ItemInstance item(){
            var rows=f.db.forGeneration(id,1,conn->f.items.findByOwner(conn,id)).join();
            check(rows.size()==1,"personal sword count");
            var s=rows.getFirst();
            check(s.generation()==1&&s.isOwnedBy(id)&&(sword==null||sword.equals(s.instanceId())),"item identity");
            return s;
        }
        void inspect(){visit=c.journal.inspect(id,1,floor,c.forest,c.route).join();}
        void turn(int step){
            var npc=c.q.giver(step);
            visit=(switch(floor){
                case 1->c.journal.visit(id,1,npc);
                case 2->c.journal.visitForest(id,1,npc,c.forest);
                case 3->c.journal.visitMines(id,1,npc,c.forest,c.mine);
                default->c.journal.visitFrontier(id,1,npc,c.route,floor);
            }).join();
            check(visit.completed()==step&&visit.award()!=null,"personal turn-in "+floor+"/"+step);
            inspect();
        }
        void exits(int n){
            var d=c.journal.directory(id,1,c.forest,c.route).join();
            check(d.exits()==n&&d.proved(n+1)&&!d.proved(n+2),"wrong destination access");
        }
        boolean forge(){
            var w=wallet();
            var r=c.recipe;
            if(sword==null){
                if(w.gold()<r.goldCost()||w.items().getOrDefault(r.materialAId(),0L)<r.materialAAmount()
                        ||w.items().getOrDefault(r.materialBId(),0L)<r.materialBAmount())return false;
                var craft=new DualMaterialCraftingEngine(f.coordinator(),c.registry,recipes);
                var result=craft.craft(UUID.randomUUID(),id,r.id(),Tier.T1,(owner,tx)->owner.equals(id)&&++acknowledgements==1).join();
                check(result.status()==TransactionCoordinator.TxStatus.COMMITTED_DELIVERED,"craft");
                sword=item().instanceId();
                w=wallet();
            }
            var s=item();
            if(s.tier().getValue()>=c.q.forgeTier())return true;
            var rule=c.upgrades.findUpgradeRule(s.tier()).orElseThrow();
            String stone=c.registry.findStone(rule.stoneTier()).orElseThrow().id();
            if(w.gold()<rule.goldCost()||w.items().getOrDefault(stone,0L)<rule.stoneCost())return false;
            var result=new TierUpgradeEngine(f.coordinator(),c.registry,c.upgrades,Math::random)
                    .upgrade(UUID.randomUUID(),id,sword,s.revision()).join();
            var next=item();
            check(result.status()==TransactionCoordinator.TxStatus.COMMITTED_DELIVERED&&next.revision()==s.revision()+1,"upgrade");
            return next.tier().getValue()>=c.q.forgeTier();
        }
        void hunt(String mob,HuntingAtlas.Site s){
            if(++hunts>30000)throw new AssertionError("stalled on "+floor);
            var p=new Valthera.Point(s.x()+.5,s.z()+.5);
            int ml=c.upper==null?c.rules.levelAt(c.rules.registry().get(mob),p,c.spawn)
                    :c.upper.level(c.upper.book().require(c.upper.worldName(),mob).mob(),p,c.spawn);
            int lv=level();
            var other=this==a?b:a;
            int mate=other.level();
            var kill=new Kill(UUID.randomUUID(),id,1,mob,ml,lv);
            check(HuntShare.withinGround(c.atlas,p,p,0,true),"not on hunting ground");
            var peers=new ArrayList<HuntShare.Member>();
            if(HuntShare.nearby(lv,mate,0)){
                peers.add(new HuntShare.Member(other.id,1,mate));
                eligible++;
            }
            var reward=c.loot.settleHunt(kill,null,peers).join();
            check(reward.creditedNow(),"hunt");
            if(hunts%250==0)check(!c.loot.settleHunt(kill,null,peers).join().creditedNow(),"duplicate hunt");
        }
        void roam(ValtheraQuests.Objective objective){
            int lv=level(),best=100,index=-1,ties=0;
            for(int i=0;i<6;i++){
                var zone=c.atlas.zones().get(i);
                if(objective!=null&&(objective.step()==2?Collections.disjoint(zone.normal(),objective.species())
                        :!objective.species().contains(zone.elite())))continue;
                int delta=Math.max(0,Math.max(c.atlas.low(i)-lv,lv-c.atlas.high(i)));
                if(delta<best){best=delta;ties=0;}
                if(delta==best&&c.spawn.nextInt(++ties)==0)index=i;
            }
            hunt(c.atlas.zones().get(index).roll(c.spawn),c.atlas.waypoint(index).orElseThrow());
        }
        boolean advance(int step){
            if(step==3){
                if(forge())return true;
                roam(null);
                return false;
            }
            if(step==4&&visit.counts().get("mini")<c.q.objectives().get(2).required()
                    &&visit.counts().get("elite")>=c.q.objectives().get(1).required()){
                var t=c.atlas.territories().stream().filter(t0->c.q.objectives().get(2).species().contains(t0.mob())).findFirst().orElseThrow();
                hunt(t.mob(),t.center());
            }else{
                var obj=c.q.objectives().get(step==2?0:1);
                if(visit.counts().get(obj.name())<obj.required())roam(obj);
                else if(step==2&&visit.supplies().stream().anyMatch(s->s.available()<s.required()))roam(null);
                else return true;
            }
            inspect();
            return false;
        }
        Member enter(UUID world){return new Member(new Life(new SessionKey(id,10+floor),1,world),1,level());}
    }
    void boss(){
        var world=UUID.randomUUID();
        var arena=c.atlas.arena();
        var p=new Valthera.Point(arena.x(),arena.z());
        var one=a.enter(world);
        var two=b.enter(world);
        var members=List.of(one,two);
        var trial=GuardianTrial.prepare(c.rules,c.journal,List.of(new Entry(one,p),new Entry(two,p)),c.upper,c.forest,c.route).join();
        var eid=UUID.randomUUID();
        int hp=trial.hp(c.rules);
        trial.begin(eid,members,Math.ceilDiv(hp,100));
        check(trial.damage(eid,one,hp/2)&&trial.damage(eid,two,hp-hp/2-1),"damage");
        var boss=c.upper==null?c.rules.registry().get(c.atlas.guardian()):c.upper.guardian();
        var kill=new Kill(eid,a.id,1,boss.id(),boss.maxLevel(),one.level());
        var wins=trial.finish(kill,one.life(),members,1);
        check(wins.size()==2&&trial.finish(kill,one.life(),members,1).isEmpty(),"boss claims");
        var receipts=new HashSet<UUID>();
        for(var win:wins){
            var result=c.loot.guardian(win).join();
            check(result.creditedNow()&&receipts.add(result.receipt())&&!c.loot.guardian(win).join().creditedNow(),"guardian replay");
        }
        for(var h:pair){
            var rows=c.loot.guardianReceipts(h.id,1,eid).join();
            check(rows.size()==1&&rows.getFirst().floor()==floor&&receipts.remove(rows.getFirst().reward().receipt()),"owner proof");
            h.exits(floor-1);
        }
        a.turn(5);a.exits(floor);b.exits(floor-1);
        b.turn(5);b.exits(floor);
        System.out.println("duo-boss "+floor+" "+eid+" "+hp+" "+hunts+" "+eligible);
    }
    void run(Path dir)throws Exception{
        f.dir=dir;f.open();
        try{
            c.bind();
            for(var h:pair)h.create();
            for(floor=1;floor<=7;floor++){
                hunts=eligible=0;
                c.upper=switch(floor){case 1->null;case 2->c.forest;case 3->c.mine;default->c.route.floor(floor);};
                c.atlas=c.upper==null?c.rules.atlas():c.upper.atlas();
                c.q=c.upper==null?c.rules.quests():c.upper.quests();
                for(var h:pair){h.exits(floor-1);h.turn(1);}
                for(int step=2;step<=4;step++){
                    var active=new ArrayList<>(pair);
                    while(!active.isEmpty()){
                        for(var h:List.copyOf(active))if(h.advance(step))active.remove(h);
                    }
                    for(var h:pair)h.turn(step);
                }
                int target=a.visit.requiredLevel();
                check(target==b.visit.requiredLevel(),"level goal");
                while(a.level()<target||b.level()<target)
                    for(var h:pair)if(h.level()<target)h.roam(null);
                boss();
                var before=pair.stream().map(Hunter::wallet).toList();
                var swords=pair.stream().map(Hunter::item).toList();
                f.close();
                Files.copy(dir.resolve("fixture.db"),dir.resolve("floor-"+floor+".db"));
                f.open();c.bind();
                check(before.equals(pair.stream().map(Hunter::wallet).toList()),"persisted funds");
                check(swords.equals(pair.stream().map(Hunter::item).toList()),"persisted gear");
                for(var h:pair){
                    h.exits(floor);
                    check(h.acknowledgements==1&&h.item().tier().getValue()==Math.min(7,floor+1),"tier");
                    System.out.println("duo-player "+floor+" "+h.id+" "+h.sword+" "+h.level()+" "+h.wallet().gold());
                }
            }
        }finally{f.close();}
    }
    public static void main(String[] args)throws Exception{
        new DuoClimb().run(Files.createDirectory(Path.of(args[0],"run")));
    }
}

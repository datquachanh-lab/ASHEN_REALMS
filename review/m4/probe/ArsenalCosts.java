package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.crafting.*;
import com.ashenrealms.rpg.items.*;
import java.nio.file.*;
import java.util.*;
import static com.ashenrealms.rpg.database.ClimbFixture.check;
import static com.ashenrealms.rpg.crafting.TransactionCoordinator.TxStatus.*;

/** Branch an offline level-50 disposable test save. No grant, live custody or XP event. */
public final class ArsenalCosts {
    final ArsenalJourney a=new ArsenalJourney();
    final ClimbFixture s=a.s;
    final GenerationIdentityTest db=s.db;
    final EquipmentRepository slots=new EquipmentRepository();
    final Map<EquipmentSlot,String> names=new EnumMap<>(EquipmentSlot.class);
    int epoch;
    DeathDurability death;
    ArsenalCosts(Path path,UUID id)throws Exception{
        db.dir=path;s.id=id;s.floor=7;
    }
    WeaponCustody proof(EquipmentSlot slot,ItemInstance i){
        return new WeaponCustody(s.id,1,epoch,slot.isWeapon()?0:DeathDurability.Armor.index(slot),i.instanceId(),i.templateId(),i.revision());
    }
    void register(boolean first){
        epoch++;
        var gear=new EquipmentManager(s.registry);
        gear.bindGeneration(db.db::generation);
        var store=new WeaponTransactions(gear,slots,db.items,db.ledger,db.players,db.db);
        death=new DeathDurability(db.db,store,db.items,db.ledger);
        var current=a.items();
        for(var i:current.values()){
            var slot=s.registry.requireTemplate(i.templateId()).slot();
            if(slot.isWeapon()&&!i.tier().isMax())continue;
            check(names.put(slot,i.templateId())==null,"duplicate slot");
        }
        check(names.size()==7&&current.size()==9,"loadout");
        var row=row();
        db.db.forGeneration(s.id,1,c->{
            var expected=new EnumMap<EquipmentSlot,UUID>(EquipmentSlot.class);
            for(var slot:names.keySet()){
                var item=current.get(names.get(slot));
                expected.put(slot,item.instanceId());
                var p=proof(slot,item);
                death.requireHistory(c,p,item);
                if(first){
                    var bound=slot.isWeapon()?store.change(c,row,p,()->p,false):store.registerWorn(c,row,slot,p,()->p);
                    check(bound.equals(item),"registration");
                }
            }
            check(expected.equals(slots.findEquippedByOwner(c,s.id)),"stored slots");
            return true;
        }).join();
    }
    com.ashenrealms.rpg.character.CharacterData row(){
        return db.db.forGeneration(s.id,1,c->db.players.findByUuid(c,s.id).orElseThrow()).join();
    }
    void prepare(){
        var extras=a.recipes.getRecipes().values().stream().filter(r->!r.templateId().startsWith("wpn_")).toList();
        check(extras.size()==6&&a.items().size()==3,"recipes");
        for(var r:extras){
            var tx=UUID.randomUUID();
            var result=new DualMaterialCraftingEngine(db.coordinator(),s.registry,a.recipes).craft(tx,s.id,r.id(),Tier.T1,
                    (owner,receipt)->owner.equals(s.id)&&receipt.txId().equals(tx)&&a.acks.add(tx)).join();
            check(result.status()==COMMITTED_DELIVERED,"craft "+result);
        }
        check(s.n==0&&a.acks.size()==6,"grants");
        var service=new TierUpgradeEngine(db.coordinator(),s.registry,s.upgrades,Math::random);
        // One attempt per eligible piece per round, no stone fusion or extra hunting.
        for(int pass=0;pass<128;pass++){
            boolean progress=false;
            for(var r:extras){
                var i=a.items().get(r.templateId());
                if(i.tier().isMax())continue;
                var rule=s.upgrades.findUpgradeRule(i.tier()).orElseThrow();
                String key=s.registry.findStone(rule.stoneTier()).orElseThrow().id();
                if(s.bag().getOrDefault(key,0L)<rule.stoneCost()||row().getGold()-rule.goldCost()<630)continue;
                var tx=service.upgrade(UUID.randomUUID(),s.id,i.instanceId(),i.revision()).join();
                check(tx.status()==COMMITTED_DELIVERED,"upgrade "+tx);
                progress=true;
            }
            if(!progress)return;
        }
        throw new AssertionError("unexpected upgrade limit");
    }
    void damage(int n){
        var start=a.items();
        var w=start.get(names.get(EquipmentSlot.WEAPON));
        var worn=new ArrayList<DeathDurability.Armor>();
        for(var slot:names.keySet())if(slot.isWearable()){
            var i=start.get(names.get(slot));
            worn.add(new DeathDurability.Armor(slot,proof(slot,i),i.durability().current()));
        }
        var snap=new DeathDurability.Snapshot(s.id,1,epoch,UUID.randomUUID(),UUID.randomUUID(),"ENTITY_ATTACK",true,true,
                DeathDurability.State.EFFECTIVE,proof(EquipmentSlot.WEAPON,w),w.durability().current()).withArmor(worn);
        var receipt=death.submit(snap).join();
        check(receipt.deathId()==n&&receipt.equals(death.submit(snap).join()),"replay");
        var end=a.items();
        for(var i:start.values()){
            var expected=names.containsValue(i.templateId())?i.withDurability(i.durability().withDamage(10)).withNextRevision():i;
            check(expected.equals(end.get(i.templateId())),"damage");
        }
    }
    void repair(int missing){
        var engine=new EquipmentRepairService(db.coordinator(),s.upgrades);
        var prev=a.items();
        long cost=s.upgrades.getRepair().calculateCost(missing);
        long cash=row().getGold();
        for(String name:names.values()){
            var i=prev.get(name);
            var key=UUID.randomUUID();
            check(i.durability().max()-i.durability().current()==missing,"missing");
            check(engine.repair(key,s.id,i.instanceId(),i.revision()).join().status()==COMMITTED_DELIVERED,"repair");
            check(engine.repair(key,s.id,i.instanceId(),i.revision()).join().status()==IDEMPOTENT_REPLAY,"replay repair");
            prev.put(name,i.withDurability(i.durability().repairedFull()).withNextRevision());
        }
        check(cash-row().getGold()==7*cost&&a.items().equals(prev),"repair state");
    }
    void run(String mode)throws Exception{
        try{
            db.open();
            if(mode.equals("prepare"))prepare();
            register(mode.equals("prepare"));
            if(!mode.equals("prepare")){
                for(int n=1;n<=3;n++){
                    damage(n);
                    if(mode.equals("each"))repair(10);
                }
                if(mode.equals("batch"))repair(30);
            }
            var before=a.items();long cash=row().getGold();
            var wallet=s.bag();
            db.restart();names.clear();register(false);
            check(a.items().equals(before)&&cash==row().getGold()&&wallet.equals(s.bag()),"reopen");
            System.out.println("cost-ok "+mode+" "+s.id+" "+cash);
        }finally{db.close();}
    }
    public static void main(String[] args)throws Exception{
        for(String arg:Files.readAllLines(Path.of(args[0],"actors.txt"))){
            var pair=arg.split(" ");
            var dir=Path.of(args[0],pair[0]);
            for(var mode:List.of("prepare","each","batch")){
                var here=dir.resolve(mode);
                if(!mode.equals("prepare")){
                    Files.createDirectory(here);
                    check(!Files.exists(dir.resolve("prepare/fixture.db-wal")),"WAL");
                    Files.copy(dir.resolve("prepare/fixture.db"),here.resolve("fixture.db"));
                }
                new ArsenalCosts(here,UUID.fromString(pair[1])).run(mode);
            }
        }
    }
}

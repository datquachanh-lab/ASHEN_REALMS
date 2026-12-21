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

import com.ashenrealms.rpg.skills.*;
import static com.ashenrealms.rpg.database.LoadoutFixture.check;

/** Synthetic stacks, actual registration and database reload. No Paper inventory. */
public final class ClassKitFixture {
    final LoadoutFixture h=new LoadoutFixture();
    final GenerationIdentityTest db=h.db;
    final EquipmentRepository repo=new EquipmentRepository();
    final CraftingRecipeRegistry recipes=CraftingConfigLoader.loadRecipes(h.cfg.resolve("recipes.yml"));
    final PlayerClass job;
    final CraftingRecipe starter;
    final Map<EquipmentSlot,UUID> worn=new EnumMap<>(EquipmentSlot.class);
    EquipmentManager gear;
    int epoch;
    ClassKitFixture(PlayerClass job)throws Exception{
        this.job=job;
        var method=com.ashenrealms.rpg.gui.BlacksmithGui.class.getDeclaredMethod("starter",PlayerClass.class,ItemRegistry.class,CraftingRecipeRegistry.class);
        method.setAccessible(true);
        starter=(CraftingRecipe)((Optional<?>)method.invoke(null,job,h.registry,recipes)).orElseThrow();
    }
    public static void main(String[] args)throws Exception{
        for(var job:PlayerClass.values())new ClassKitFixture(job).run(Files.createDirectory(Path.of(args[0],job.name())));
    }
    WeaponCustody proof(EquipmentSlot slot,ItemInstance i){
        return new WeaponCustody(h.id,1,epoch,slot==EquipmentSlot.WEAPON?0:DeathDurability.Armor.index(slot),
                i.instanceId(),i.templateId(),i.revision());
    }
    void bind(){
        epoch++;
        h.bind();
        gear=new EquipmentManager(h.registry);
        gear.bindGeneration(db.db::generation);
        gear.bindWeaponGate((i,e)->i.instanceId().equals(worn.get(EquipmentSlot.WEAPON))&&(e==0||e==epoch));
    }
    void register(CraftingRecipe r)throws Exception{
        check(h.ensure(r,1,false),"craft");
        var i=h.items().get(r.templateId());
        var slot=h.registry.requireTemplate(r.templateId()).slot();
        var held=proof(slot,i);
        var row=db.row();
        var store=new WeaponTransactions(gear,repo,db.items,db.ledger,db.players,db.db);
        var saved=db.db.forGeneration(h.id,1,c->slot==EquipmentSlot.WEAPON?
            store.change(c,row,held,()->held,false):store.registerWorn(c,row,slot,held,()->held)).join();
        check(i.equals(saved)&&worn.put(slot,i.instanceId())==null,"registration");
        gear.equip(row,slot,saved);
    }
    boolean improve(CraftingRecipe r,int target,boolean defer)throws Exception{
        if(h.floor==1)register(r);
        var slot=h.registry.requireTemplate(r.templateId()).slot();
        check(gear.getLoadout(h.id).slots().get(slot).equals(h.items().get(r.templateId())),"before upgrade");
        boolean result=h.ensure(r,target,defer);
        gear.syncUpdatedItemInLoadout(h.id,h.items().get(r.templateId()));
        return result;
    }
    String verify(boolean restart)throws Exception{
        var row=db.row();
        var id=h.id;
        var items=h.items();
        check(worn.size()==5&&items.size()==5,"set");
        db.db.forGeneration(id,1,c->{
            check(repo.findEquippedByOwner(c,id).equals(worn),"stored slots");
            var store=new WeaponTransactions(gear,repo,db.items,db.ledger,db.players,db.db);
            var history=new DeathDurability(db.db,store,db.items,db.ledger);
            for(var i:items.values()){
                var slot=h.registry.requireTemplate(i.templateId()).slot();
                var held=proof(slot,i);
                check(held.id().equals(worn.get(slot))&&held.matchesEquipment(i,epoch,1),"piece");
                history.requireHistory(c,held,i);
            }
            if(restart)gear.loadFromDatabase(c,repo,db.items,id);
            return true;
        }).join();
        check(new HashSet<>(gear.getEffectiveLoadout(id).slots().values()).equals(new HashSet<>(items.values())),"effective");
        var actor=new SkillPorts.Actor(new Life(new SessionKey(id,epoch),1,UUID.randomUUID()),job.getId(),row.getRace().getId(),row.getLevel(),90,346,0,Map.of());
        var hit=new WeaponPowerBridge(gear,h.registry).resolve(actor,null);
        check(hit.state()==WeaponPowerBridge.WeaponState.EQUIPPED_VALID&&gear.forAttack(id,epoch+1).weapon().isEmpty(),"attack");
        var mods=new TreeMap<String,Double>();
        for(var m:new EquipmentStatProvider(gear).getStatModifiers(row))mods.merge(m.statType().name(),m.value(),Double::sum);
        check(!mods.isEmpty(),"stats");
        return starter.templateId()+" "+hit.weaponPower()+" "+mods.toString().replace(" ","");
    }
    void run(Path dir)throws Exception{
        h.test.open(dir);
        try{
            h.id=h.test.actor;
            check(db.db.forGeneration(h.id,1,c->db.players.updateTutorialCompleted(c,h.id,true)
                    && db.players.updatePlayerClass(c,h.id,job,false)).join(),"training");
            check(db.row().getLevel()==1&&db.row().getXp()==0&&db.row().getGold()==0&&h.bag().isEmpty()&&h.items().isEmpty(),"not empty");
            bind();
            for(h.floor=1;h.floor<=7;h.floor++){
                h.upper=switch(h.floor){case 1->null;case 2->h.forest;case 3->h.mine;default->h.route.floor(h.floor);};
                h.atlas=h.upper==null?h.rules.atlas():h.upper.atlas();
                h.q=h.upper==null?h.rules.quests():h.upper.quests();
                check(h.atlas.terrainV4(),"layout");
                h.n=h.attempts=0;
                h.inspect();
                check(h.visit.completed()==0,"wrong floor");
                h.turn(1);
                var ordinary=h.q.objectives().getFirst();
                while(h.missing(ordinary)||h.visit.supplies().stream().anyMatch(s->s.available()<s.required())){
                    h.roam(h.missing(ordinary)?ordinary:null);
                    h.inspect();
                }
                h.turn(2);
                improve(starter,h.q.forgeTier(),false);
                h.inspect();
                check(h.visit.forgeCheck()==ValtheraJournal.ForgeCheck.READY,"proof");
                h.turn(3);
                var elite=h.q.objectives().get(1);
                while(h.missing(elite)){h.roam(elite);h.inspect();}
                var mini=h.q.objectives().get(2);
                while(h.missing(mini)){
                    var t=h.atlas.territories().stream().filter(a->mini.species().contains(a.mob())).findFirst().orElseThrow();
                    h.encounter(t.mob(),t.center());h.inspect();
                }
                h.turn(4);
                int goal=h.visit.requiredLevel();
                while(db.row().getLevel()<goal)h.roam(null);
                int gate=h.n;
                var recipes=CraftingConfigLoader.loadRecipes(h.cfg.resolve("recipes.yml"));
                for(String slot:List.of("chestplate","leggings","helmet","boots")){
                    var armor=recipes.findByTemplateId("armor_ashen_"+slot).orElseThrow();
                    if(!improve(armor,Math.min(7,h.floor+1),h.floor==6))break;
                }
                check(h.items().size()==5,"missing slot");
                System.out.println("loadout-gate "+h.floor+" "+gate+" "+(h.n-gate));
                int level=db.row().getLevel();
                var member=new Member(new Life(new SessionKey(h.id,10+h.floor),1,UUID.randomUUID()),1,level);
                var trial=GuardianTrial.prepare(h.rules,h.journal,List.of(new Entry(member,new Valthera.Point(h.atlas.arena().x(),h.atlas.arena().z()))),h.upper,h.forest,h.route).join();
                UUID eid=UUID.randomUUID();
                trial.begin(eid,List.of(member));
                var boss=h.upper==null?h.rules.registry().get(h.atlas.guardian()):h.upper.guardian();
                var victory=trial.finish(new Kill(eid,h.id,1,boss.id(),boss.maxLevel(),level),member.life(),List.of(member)).getFirst();
                check(h.loot.guardian(victory).join().creditedNow()&&!h.loot.guardian(victory).join().creditedNow(),"boss receipt");
                h.n++;
                h.turn(5);
                check(h.visit.passageOpen(),"locked");
                var before=h.items();
                String result=verify(false);
                db.close();
                Path source=dir.resolve("fixture.db");
                for(String ext:List.of("-wal","-shm","-journal"))check(!Files.exists(dir.resolve("fixture.db"+ext)),"sidecar");
                Files.copy(source,dir.resolve("floor-"+h.floor+".db"));
                db.open();bind();h.inspect();
                check(result.equals(verify(true)),"reload mismatch");
                System.out.println("kit-result "+job+" "+h.floor+" "+result);
                check(h.visit.passageOpen()&&h.visit.completed()==5&&h.visit.firstGuardian()!=null&&before.equals(h.items()),"restart");
                System.out.println("loadout-floor "+h.floor+" "+h.n+" "+db.row().getLevel()+" "+db.row().getGold()+" "+h.attempts+" "+before.values().stream().mapToLong(ItemInstance::revision).sum());
            }
            check(h.ack==5&&h.items().values().stream().allMatch(i->i.tier()==Tier.T7)&&h.journal.directory(h.id,1,h.forest,h.route).join().exits()==7,"final");
            System.out.println("loadout-complete "+h.id+" "+h.items().get(starter.templateId()).instanceId());
        }finally{h.test.close();}
    }
}

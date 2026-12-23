package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.character.*;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.listeners.Training94;
import com.ashenrealms.rpg.crafting.*;
import com.ashenrealms.rpg.items.Tier;
import java.nio.file.*;
import java.util.*;
import static com.ashenrealms.rpg.character.SelectionResult.*;
import static com.ashenrealms.rpg.database.ClimbFixture.check;

public final class Arrival94 {
    public static void main(String[] args)throws Exception{
        for(var race:Race.values())for(var gender:CharacterGender.values())for(var job:PlayerClass.values()){
            String label=race+"-"+gender+"-"+job;
            System.out.println("START "+label);
            var s=new ClimbFixture();
            var f=s.db;
            f.dir=Files.createDirectory(Path.of(args[0],label));
            f.open();
            try{
                var id=f.u;
                s.id=id;
                var m=f.manager;
                var key=m.sessions().beginSession(id);
                long epoch=key.sessionEpoch();
                check(m.loadPlayer(id,"QA",epoch).join().isEmpty(),"new player");
                check(m.selectRace(id,"QA",race).join()==SUCCESS,"race");
                check(m.generation(id)==1 && m.getCached(id).orElseThrow().generation()==1,"identity");
                check(m.selectGender(id,1,epoch,gender).join(),"gender");
                check(m.selectClass(id,job).join()==TUTORIAL_NOT_COMPLETED,"early class");
                check(m.mayEnterTraining(id,1,epoch).join()&&!m.mayEnterDawnwatch(id,1,epoch).join(),"training gate");
                Training94.pair(key,(race.ordinal()+gender.ordinal()+job.ordinal())%2==0);
                check(m.completeValtheraTraining(id,1,epoch).join(),"completion");
                check(!m.completeValtheraTraining(id,1,epoch).join(),"replay");
                check(m.selectClass(id,job).join()==SUCCESS,"class");
                check(m.mayEnterDawnwatch(id,1,epoch).join()&&!m.mayEnterTraining(id,1,epoch).join(),"class gate");
                m.unloadPlayer(id,epoch).join();
                f.restart();
                var row=f.row();
                check(row.getRace()==race && row.getPlayerClass()==job && row.isTutorialCompleted()
                        && row.gender()==gender && row.generation()==1 && row.getLevel()==1 && row.getGold()==0
                        && row.getXp()==0 && s.bag().isEmpty() && s.item()==null,"initial state");
                s.bind();
                s.floor=1;s.atlas=s.rules.atlas();s.q=s.rules.quests();
                s.turn(1);
                var obj=s.q.objectives().getFirst();
                while(s.missing(obj)||s.visit.supplies().stream().anyMatch(q->q.available()<q.required())){
                    check(s.n<500,"collection");
                    s.roam(s.missing(obj)?obj:null);
                    s.inspect();
                }
                s.turn(2);
                var recipes=CraftingConfigLoader.loadRecipes(s.cfg.resolve("recipes.yml"));
                String template=switch(job){
                    case VANGUARD->"wpn_vanguard_greatsword";
                    case ARCANIST->"wpn_arcanist_staff";
                    case WARDEN->"wpn_warden_tower_mace";
                    case RANGER->"wpn_ranger_longbow";
                };
                var r=recipes.findByTemplateId(template).orElseThrow();
                while(f.row().getGold()<r.goldCost()||s.bag().getOrDefault(r.materialAId(),0L)<r.materialAAmount()
                        ||s.bag().getOrDefault(r.materialBId(),0L)<r.materialBAmount()){
                    check(s.n<500,"materials");s.roam(null);
                }
                long gold=f.row().getGold();
                var bag=s.bag();
                var engine=new DualMaterialCraftingEngine(f.coordinator(),s.registry,recipes);
                var tx=engine.craft(UUID.randomUUID(),id,r.id(),Tier.T1,(owner,k)->id.equals(owner)&&++s.ack==1).join();
                check(tx.status()==TransactionCoordinator.TxStatus.COMMITTED_DELIVERED && s.ack==1,"delivery");
                check(f.row().getGold()==gold-r.goldCost() && s.bag().getOrDefault(r.materialAId(),0L)==bag.get(r.materialAId())-r.materialAAmount()
                        && s.bag().getOrDefault(r.materialBId(),0L)==bag.get(r.materialBId())-r.materialBAmount(),"costs");
                var weapon=s.item();
                s.sword=weapon.instanceId();
                check(weapon.tier()==Tier.T1 && weapon.isOwnedBy(id) && weapon.templateId().equals(template),"craft");
                while(!s.forge()){check(s.n<500,"upgrade");s.roam(null);}
                s.turn(3);
                f.restart();
                var next=s.item();
                check(next.tier()==Tier.T2 && next.instanceId().equals(s.sword) && next.generation()==1
                        && next.revision()==weapon.revision()+s.attempts && next.isOwnedBy(id)
                        && f.row().gender()==gender && f.row().getPlayerClass()==job && f.row().getRace()==race,"persistence");
                System.out.println("ARRIVAL "+label+" "+s.n+" "+s.attempts+" "+next.revision()+" "+f.row().getGold());
            }finally{f.close();}
        }
    }
}

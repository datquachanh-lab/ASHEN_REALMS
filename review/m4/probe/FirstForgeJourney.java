package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.crafting.*;
import com.ashenrealms.rpg.items.Tier;
import com.ashenrealms.rpg.world.valthera.ValtheraJournal;
import java.nio.file.*;
import java.util.*;
import static com.ashenrealms.rpg.database.ClimbFixture.check;

/** M4 journal + loot settlements only. No grant, GUI, live kills or real inventory. */
public final class FirstForgeJourney {
    static void sample(Path root,Race race,PlayerClass job)throws Exception{
        var s=new ClimbFixture();
        var dir=Files.createDirectory(root.resolve(race+"-"+job));
        s.test.openRace(dir,race);
        try{
            var db=s.db;
            s.id=s.test.actor;
            s.spawn.setSeed(91731L+race.ordinal()*100+job.ordinal());
            check(db.db.forGeneration(s.id,1,c->db.players.updateTutorialCompleted(c,s.id,true)
                    && db.players.updatePlayerClass(c,s.id,job,false)).join(),"selection");
            check(db.row().getLevel()==1 && db.row().getXp()==0 && db.row().getGold()==0 && s.bag().isEmpty() && s.item()==null,"start");
            s.bind();
            s.floor=1;s.atlas=s.rules.atlas();s.q=s.rules.quests();
            check(s.atlas.terrainV4(),"layout");
            var recipes=CraftingConfigLoader.loadRecipes(s.cfg.resolve("recipes.yml"));
            String id=switch(job){
                case VANGUARD->"wpn_vanguard_greatsword";
                case ARCANIST->"wpn_arcanist_staff";
                case WARDEN->"wpn_warden_tower_mace";
                case RANGER->"wpn_ranger_longbow";
            };
            var r=recipes.findByTemplateId(id).orElseThrow();
            check(r.materialAId().equals("mat_floor_01") && r.materialBId().equals("mat_floor_02"),"materials");
            s.turn(1);
            long quest1=db.row().getGold();
            var obj=s.q.objectives().getFirst();
            while(s.missing(obj)||s.visit.supplies().stream().anyMatch(m->m.available()<m.required())){
                check(s.n<500,"collection");
                s.roam(s.missing(obj)?obj:null);s.inspect();
            }
            long before2=db.row().getGold();
            s.turn(2);
            check(s.journal.inspect(s.id,1,1,s.forest,s.route,s.upgrades,s.registry).join()
                    .forgeBudget().first()==ValtheraJournal.FirstForge.NEW,"new advice");
            int kills2=s.n;
            long after2=db.row().getGold();
            for(;;){
                var bag=s.bag();
                if(db.row().getGold()>=r.goldCost() && bag.getOrDefault(r.materialAId(),0L)>=r.materialAAmount()
                        && bag.getOrDefault(r.materialBId(),0L)>=r.materialBAmount())break;
                check(s.n<500,"forge deficit");
                s.roam(null);
            }
            long gold=db.row().getGold();
            var wallet=s.bag();
            var engine=new DualMaterialCraftingEngine(db.coordinator(),s.registry,recipes);
            UUID tx=UUID.randomUUID();
            var result=engine.craft(tx,s.id,r.id(),Tier.T1,(owner,key)->owner.equals(s.id)&&++s.ack==1).join();
            check(result.status()==TransactionCoordinator.TxStatus.COMMITTED_DELIVERED && s.ack==1,"commit "+result);
            var weapon=s.item();
            var paid=s.bag();
            check(weapon.generation()==1 && weapon.isOwnedBy(s.id) && weapon.templateId().equals(id) && weapon.tier()==Tier.T1,"identity");
            check(db.row().getGold()==gold-r.goldCost()
                    && wallet.get(r.materialAId())-paid.getOrDefault(r.materialAId(),0L)==r.materialAAmount()
                    && wallet.get(r.materialBId())-paid.getOrDefault(r.materialBId(),0L)==r.materialBAmount(),"price");
            s.inspect();check(s.q.forgeTier()==2 && s.visit.forgeCheck()==ValtheraJournal.ForgeCheck.NOT_PROVEN,"premature proof");
            db.restart();s.bind();s.inspect();
            check(s.visit.forgeCheck()==ValtheraJournal.ForgeCheck.NOT_PROVEN && weapon.equals(s.item())
                    && db.row().getGold()==gold-r.goldCost() && s.bag().equals(paid),"reopen");
            int kills1=s.n;
            s.sword=weapon.instanceId();
            int quotes=0;
            for(;;){
                var quote=s.journal.inspect(s.id,1,1,s.forest,s.route,s.upgrades,s.registry).join().forgeBudget();
                check(quote.first()==ValtheraJournal.FirstForge.RECORDED && quote.stones()==s.bag().getOrDefault(quote.stoneId(),0L),"owned advice");
                quotes++;
                if(s.forge())break;
                check(s.n<500,"upgrade deficit");
                s.roam(null);
            }
            db.restart();s.bind();s.inspect();
            var next=s.item();
            check(s.visit.forgeCheck()==ValtheraJournal.ForgeCheck.READY && next.instanceId().equals(s.sword)
                && next.tier()==Tier.T2 && next.revision()==weapon.revision()+s.attempts && next.generation()==1
                && next.isOwnedBy(s.id) && next.templateId().equals(id) && s.ack==1,"upgrade proof");
            check(s.journal.inspect(s.id,1,1,s.forest,s.route,s.upgrades,s.registry).join().forgeBudget()==null,"stale advice");
            System.out.println("forge-advice "+s.id+" "+quotes);
            s.turn(3);
            System.out.println("first-forge "+String.join(" ",race.name(),job.name(),id,""+quest1,""+before2,""+after2,
                ""+kills2,""+kills1,""+s.n,""+s.attempts,""+gold,""+r.goldCost(),""+r.materialAAmount(),""+r.materialBAmount(),
                ""+db.row().getGold(),""+s.id,""+weapon.instanceId(),""+tx));
        }finally{s.test.close();}
    }
    public static void main(String[] args)throws Exception{
        var out=Files.createDirectory(Path.of(args[0],"runs"));
        for(var race:Race.values())for(var job:PlayerClass.values())sample(out,race,job);
    }
}

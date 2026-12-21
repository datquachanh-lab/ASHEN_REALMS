package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.database.ItemTransactionLedger;
import com.ashenrealms.rpg.world.MobModels;
import com.ashenrealms.rpg.world.TowerPortal;
import com.google.gson.Gson;
import java.sql.*;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import static com.ashenrealms.rpg.world.valthera.EternalCouncil.Ending.MORTAL_FREEDOM;

/** Opt-in replay of each Guardian on its native map. No parallel loot or item delivery. */
public final class EndlessTower {
    private EndlessTower(){}
    private static final Gson JSON=new Gson();
    public record Stage(long number,String boss){
        public Stage{
            if(number<1 || boss==null)throw new IllegalArgumentException("Invalid stage");
        }
        public int floor(){return (int)((number-1)%7)+1;}
        public long lap(){return (number-1)/7+1;}
        public double health(){return Math.min(3,1.25+.20*(lap()-1));}
        public double power(){return Math.min(1.60,1.10+.05*(lap()-1));}
        public String label(){return "Tháp Vô Tận · Vòng "+lap()+" · Tầng "+floor()+"/7";}
    }
    record Run(CouncilSeason season,Stage stage){}
    private record Clear(long number,ValtheraLoot.Kill kill){}
    private static String key(String action,UUID id,long gen,long number){
        return action+"/"+id+"/"+gen+"/"+number;
    }
    private static Stage stage(long number,FrontierRoute route){
        int floor=(int)((number-1)%7)+1;
        String boss=switch(floor){
            case 1 -> GuardianTrial.ID;
            case 2 -> Sylvaris.GUARDIAN;
            case 3 -> Khazrund.GUARDIAN;
            default -> route.floor(floor).guardian().id();
        };
        if(!MobModels.permits(TowerPortal.FLOORS.get(floor-1),boss,boss))
            throw new IllegalStateException("Wrong native boss");
        return new Stage(number,boss);
    }
    static Stage next(Connection c,UUID id,long gen,FrontierRoute route,CouncilSeason season)throws SQLException{
        if(season==null || !season.active(MORTAL_FREEDOM) || EternalCouncil.outcome(c,season.cycle())!=MORTAL_FREEDOM)
            throw new IllegalStateException("Season unavailable");
        String cycle=season.cycle().id(),action="ENDLESS_V1/"+cycle;
        var rows=new ItemTransactionLedger().endlessHistory(c,id,cycle);
        var seen=new HashSet<UUID>();
        var steps=new HashSet<Long>();
        for(var row:rows){
            var clear=JSON.fromJson(row.payloadJson(),Clear.class);
            if(clear==null || clear.kill==null || clear.number<1 || clear.number>rows.size() || !steps.add(clear.number))
                throw new SQLException("Invalid tower sequence");
            EternalCouncil.require(row,action,key(action,id,gen,clear.number));
            var kill=clear.kill;
            if(!row.ownerUuid().equals(id) || row.generation()!=gen || !kill.owner().equals(id) || kill.generation()!=gen
                    || !seen.add(kill.encounter()) || !stage(clear.number,route).boss().equals(kill.mob()))
                throw new SQLException("Invalid tower clear");
            ValtheraLoot.requireDelivered(c,kill);
        }
        return stage(rows.size()+1L,route);
    }

    public static CompletableFuture<GuardianTrial> prepare(Valthera rules,ValtheraJournal journal,
            List<GuardianTrial.Entry> team,UpperHunts region,Sylvaris forest,FrontierRoute route,CouncilSeason season){
        if(season==null || !season.active(MORTAL_FREEDOM))
            return CompletableFuture.failedFuture(new IllegalStateException("Tower locked"));
        return GuardianTrial.prepare(rules,journal,team,region,forest,route).thenCompose(trial->{
            var checks=trial.team().stream().map(m->journal.endless(m.owner(),m.characterGeneration(),route,season)).toList();
            return CompletableFuture.allOf(checks.toArray(CompletableFuture[]::new)).thenApply(done->{
                Stage first=checks.getFirst().join();
                if(checks.stream().anyMatch(f->!first.equals(f.join())))throw new IllegalStateException("Mixed stages");
                trial.challenge(new Run(season,first));
                return trial;
            });
        });
    }

    static void record(Connection c,GuardianTrial.Victory victory,FrontierRoute route)throws SQLException{
        var kill=victory.kill();
        var run=victory.run();
        var step=next(c,kill.owner(),kill.generation(),route,run.season);
        if(!step.equals(run.stage) || !step.boss().equals(kill.mob()))throw new SQLException("Stale tower victory");
        ValtheraLoot.requireDelivered(c,kill);
        String action="ENDLESS_V1/"+run.season.cycle().id();
        EternalCouncil.write(c,kill.owner(),action,key(action,kill.owner(),kill.generation(),step.number),
                new Clear(step.number,kill));
    }
}

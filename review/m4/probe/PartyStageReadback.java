package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.database.DatabaseManager;
import com.ashenrealms.rpg.listeners.PartyManager.*;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.world.valthera.*;
import java.nio.file.*;
import java.util.*;
import java.util.logging.Logger;

public final class PartyStageReadback {
    static void check(boolean ok){if(!ok)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var path=Path.of(args[0]).toRealPath();
        check(path.getParent().endsWith(Path.of(".runtime_sandbox","m4_townwalk42")));
        var ids=Files.readAllLines(path.resolve("owners.txt")).stream().map(UUID::fromString).toList();
        check(ids.size()==7 && new HashSet<>(ids).size()==7);
        var db=new DatabaseManager(path.resolve("sample.db").toFile(),DatabaseManager.identityMigrations(),Logger.getAnonymousLogger());
        db.initialize();
        try{
            var journal=new ValtheraJournal(db,Valthera.load(),(id,gold,at)->{throw new AssertionError();});
            var forest=new Sylvaris();
            var route=new FrontierRoute(forest,new Khazrund(forest.book),List.of(new Frontier(forest.book,4),
                    new Frontier(forest.book,5),new Frontier(forest.book,6),new Frontier(forest.book,7)));
            var ending=EternalCouncil.Ending.MORTAL_FREEDOM;
            var season=new CouncilSeason(db,new EternalCouncil.Cycle("sandbox-council",2),Set.of(ending));
            check(season.refresh().join()==ending);
            var world=UUID.randomUUID();
            List<Seat> members=ids.stream().map(id->new Seat(new SessionKey(id,1),1)).toList();
            var lives=members.stream().map(s->new Life(s.session(),1,world)).toList();
            var stages=new ArrayList<Long>();
            for(int i=0;i<7;i++){
                var stage=journal.endless(ids.get(i),1,route,season).join();
                check(stage.floor()==1 && stage.number()==(i<2?1:8));
                stages.add(stage.number());
            }
            int same=0,different=0;
            for(int i=0;i<7;i++)for(int j=i+1;j<7;j++){
                var roster=new Roster(10*i+j,List.of(members.get(i),members.get(j)));
                var reports=new PartyReadiness();
                var values=new ArrayList<Long>();
                for(int k:List.of(i,j)){
                    var seat=members.get(k);
                    var life=lives.get(k);
                    var req=reports.begin(seat,life,roster,0,true);
                    check(reports.finishStage(req,seat,life,roster,1,stages.get(k)));
                    check(!reports.reported(seat,life,roster,2));
                    values.add(reports.stage(seat,life,roster,2));
                    check(reports.stage(seat,life,roster,1201)==null);
                }
                String text=PartyReadiness.comparison(2,values);
                if(i<2 && j>=2){check(text.contains("Khác chặng"));different++;}
                else{check(text.contains("cùng chặng"));same++;}
            }
            check(same==11 && different==10);
            System.out.println("stage-pairs aligned="+same+" mismatch="+different+" stages="+stages);
        }finally{db.shutdown();}
    }
}

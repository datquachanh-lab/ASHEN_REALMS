package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.EternalCouncil.*;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
import static com.ashenrealms.rpg.database.ClimbFixture.check;
import static com.ashenrealms.rpg.world.valthera.EternalCouncil.Ending.*;

public final class FinaleProbe {
    static void refused(CompletableFuture<?> request,String why){
        try{ request.join(); throw new AssertionError("unexpected admission"); }
        catch(CompletionException e){
            Throwable t=e;
            while(t.getCause()!=null)t=t.getCause();
            check(why.equals(t.getMessage()),"unexpected refusal "+t);
        }
    }

    public static void main(String[] args) throws Exception {
        var fixture=new ClimbFixture();
        var db=fixture.db;
        var cycle=new Cycle("qa64_finale",2);
        var vote=new Altar(null,MORTAL_FREEDOM);
        for(int pass=0;pass<3;pass++){
            db.dir=Path.of(args[0],pass==0?"before":"after");
            db.open();
            try{
                fixture.bind();
                var j=fixture.journal;
                var route=fixture.route;
                var owners=db.db.executeSync(c->{
                    var roster=new ArrayList<UUID>();
                    try(var s=c.createStatement();var rs=s.executeQuery("SELECT uuid FROM players ORDER BY uuid")){
                        while(rs.next())roster.add(UUID.fromString(rs.getString(1)));
                    }
                    return roster;
                });
                if(pass==0){
                    check(owners.size()==1,"solo");
                    var id=owners.getFirst();
                    refused(j.council(id,1,route,cycle,vote,true),"Missing finale proof");
                    refused(j.endless(id,1,route,null),"Missing final seal");
                    System.out.println("before: ballot and endless denied without final seal");
                    continue;
                }
                check(owners.size()==2,"pair");
                var season=new CouncilSeason(db.db,cycle,Set.of(MORTAL_FREEDOM));
                if(pass==1){
                    check(season.refresh().join()==null,"premature winner");
                    for(int i=0;i<2;i++){
                        var id=owners.get(i);
                        var preview=j.council(id,1,route,cycle,vote,false).join();
                        check(!preview.recorded() && preview.canVote(),"preview");
                        var result=j.council(id,1,route,cycle,vote,true).join();
                        check(result.recorded() && result.counts().equals(Map.of(MORTAL_FREEDOM,i+1)),"vote");
                        check(result.winner()==(i==0?null:MORTAL_FREEDOM),"quorum");
                        var replay=j.council(id,1,route,cycle,new Altar(null,DIVINE_ASCENSION),true).join();
                        check(!replay.recorded() && replay.vote()==MORTAL_FREEDOM && replay.counts().equals(result.counts()),"replay");
                        if(i==0){
                            check(season.refresh().join()==null,"early unlock");
                            refused(j.endless(id,1,route,season),"Season unavailable");
                        }
                    }
                }
                check(season.refresh().join()==MORTAL_FREEDOM,"missing winner");
                var disabled=new CouncilSeason(db.db,cycle,Set.of());
                check(disabled.refresh().join()==null,"disabled winner");
                for(var id:owners){
                    var guide=j.councilGuide(id,1,route,cycle).join();
                    check(!guide.canVote() && guide.vote()==MORTAL_FREEDOM && guide.counts().equals(Map.of(MORTAL_FREEDOM,2)),"guide");
                    refused(j.endless(id,1,route,disabled),"Season unavailable");
                    var stage=j.endless(id,1,route,season).join();
                    check(stage.number()==1 && stage.floor()==1 && stage.lap()==1,"stage");
                    System.out.println("pass "+pass+" owner "+id+" votes 2 stage 1 "+stage.boss());
                }
            }finally{db.close();}
        }
    }
}

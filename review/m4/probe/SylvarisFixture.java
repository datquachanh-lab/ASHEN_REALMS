package com.ashenrealms.rpg.database;

import java.nio.file.*;
import java.util.*;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.classes.PlayerClass;

/** Offline only. Synthetic progression for testing read-only portal admission, no player inventory. */
public final class SylvarisFixture {
    public static void main(String[] args)throws Exception{
        var dir=Files.createDirectory(Path.of("gate-input"));
        var x=new ValtheraJournalTest();
        x.open(dir);
        try{
            x.reachKey();
            var id=x.actor;
            var member=x.member(3);
            var trial=x.prepare(member);
            UUID key=UUID.randomUUID();
            trial.begin(key,List.of(member));
            var kill=new ValtheraLoot.Kill(key,id,1,GuardianTrial.ID,8,1);
            var win=trial.finish(kill,member.life(),List.of(member)).getFirst();
            if(!x.loot.guardian(win).join().creditedNow())throw new AssertionError();
            x.f.db.forGeneration(id,1,c->{
                var row=x.f.players.findByUuid(c,id).orElseThrow();
                row.setLevel(8);
                return x.f.players.update(c,row);
            }).join();
            if(!x.visit(x.warden).floorTwoOpen())throw new AssertionError();
            long epoch=x.f.manager.sessions().beginSession(id).sessionEpoch();
            x.f.manager.loadPlayer(id,"QA",epoch).join();
            if(!x.f.manager.completeValtheraTraining(id,1,epoch).join() ||
                    !x.f.manager.selectClass(id,PlayerClass.VANGUARD).join().isSuccess() ||
                    !x.f.manager.mayEnterDawnwatch(id,1,epoch).join() ||
                    !x.journal.hasFloorTwoAccess(id,1).join())throw new AssertionError();
            x.f.manager.unloadPlayer(id,epoch).join();
            Files.writeString(dir.resolve("owner.txt"),id.toString(),StandardOpenOption.CREATE_NEW);
            System.out.println("Synthetic owner "+id);
        }finally{x.close();}
    }
}

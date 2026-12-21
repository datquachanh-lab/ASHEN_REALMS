package com.ashenrealms.rpg.database;
import java.nio.file.*;
import java.util.*;
import com.ashenrealms.rpg.world.valthera.Heritage;

public final class HeritageFixture {
    public static void main(String[] args)throws Exception{
        var dir=Files.createDirectory(Path.of("gate-input"));
        var owners=new LinkedHashSet<UUID>();
        for(var q:Heritage.values()){
            var x=new ValtheraJournalTest();
            x.openRace(dir,q.race);
            try{
                var route=x.earnSeals();
                if(!owners.add(x.actor)||!x.journal.finale(x.actor,1,route).join())throw new AssertionError();
            }finally{x.close();}
        }
        Files.write(dir.resolve("owners.txt"),owners.stream().map(UUID::toString).toList(),StandardOpenOption.CREATE_NEW);
    }
}

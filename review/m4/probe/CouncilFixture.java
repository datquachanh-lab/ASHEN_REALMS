package com.ashenrealms.rpg.database;

import java.nio.file.*;
import java.util.*;

/** Use the pre-ballot Summit progression fixture to earn seals for four separate accounts. */
public final class CouncilFixture {
    public static void main(String[] args)throws Exception{
        var dir=Files.createDirectory(Path.of("gate-input"));
        var owners=new LinkedHashSet<UUID>();
        for(int i=0;i<4;i++){
            var x=new ValtheraJournalTest();
            x.open(dir);
            try{
                x.sevenSealsOnOneGenerationNeverCreateAnEighthFloor();
                if(!owners.add(x.actor))throw new AssertionError();
            }finally{x.close();}
        }
        Files.write(dir.resolve("owners.txt"),owners.stream().map(UUID::toString).toList(),StandardOpenOption.CREATE_NEW);
    }
}

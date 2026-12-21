package com.ashenrealms.rpg.database;

import java.nio.file.*;
import java.util.*;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.classes.PlayerClass;

/** Offline only. Synthetic progression for testing read-only portal admission, no player inventory. */
public final class SummitFixture {
    public static void main(String[] args)throws Exception{
        var dir=Files.createDirectory(Path.of("gate-input"));
        var x=new ValtheraJournalTest();
        x.open(dir);
        try{
            x.sevenSealsOnOneGenerationNeverCreateAnEighthFloor();
            var id=x.actor;
            var forest=new Sylvaris();
            var route=new FrontierRoute(forest,new Khazrund(forest.book),List.of(new Frontier(forest.book,4),
                    new Frontier(forest.book,5),new Frontier(forest.book,6),new Frontier(forest.book,7)));
            if(!x.journal.admitted(id,1,route,7).join() || x.journal.admitted(id,1,route,8).join())throw new AssertionError();
            Files.writeString(dir.resolve("owner.txt"),id.toString(),StandardOpenOption.CREATE_NEW);
            System.out.println("Synthetic owner "+id);
        }finally{x.close();}
    }
}

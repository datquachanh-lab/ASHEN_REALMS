package com.ashenrealms.rpg.database;

import java.nio.file.*;
import java.util.*;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.classes.PlayerClass;

/** Offline only. Synthetic progression for testing read-only portal admission, no player inventory. */
public final class SunfangFixture {
    public static void main(String[] args)throws Exception{
        var dir=Files.createDirectory(Path.of("gate-input"));
        var x=new ValtheraJournalTest();
        x.open(dir);
        try{
            x.colossusVictoryStaysInKhazrundAndProjectsOnlyAfterLevel23();
            var id=x.actor;
            var forest=new Sylvaris();
            if(!x.journal.hasFloorFourAccess(id,1,forest,new Khazrund(forest.book)).join())throw new AssertionError();
            Files.writeString(dir.resolve("owner.txt"),id.toString(),StandardOpenOption.CREATE_NEW);
            System.out.println("Synthetic owner "+id);
        }finally{x.close();}
    }
}

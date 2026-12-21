package com.ashenrealms.rpg.database;

import java.nio.file.*;
import java.util.*;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.classes.PlayerClass;

/** Offline only. Synthetic progression for testing read-only portal admission, no player inventory. */
public final class IronhearthFixture {
    public static void main(String[] args)throws Exception{
        var dir=Files.createDirectory(Path.of("gate-input"));
        var x=new ValtheraJournalTest();
        x.open(dir);
        try{
            x.forestJournalSeparateProofsAndT3AfterRestart();
            var id=x.actor;
            if(!x.journal.hasFloorThreeAccess(id,1,new Sylvaris()).join())throw new AssertionError();
            Files.writeString(dir.resolve("owner.txt"),id.toString(),StandardOpenOption.CREATE_NEW);
            System.out.println("Synthetic owner "+id);
        }finally{x.close();}
    }
}

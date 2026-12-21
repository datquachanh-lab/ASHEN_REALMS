package com.ashenrealms.rpg.database;

import java.nio.file.*;
import java.util.List;

/** Reuse the offline journal test fixture through step four only. No Paper or live player. */
public final class GateFixture {
    public static void main(String[] args) throws Exception {
        Path folder=Files.createDirectory(Path.of("gate-input"));
        var fixture=new ValtheraJournalTest();
        fixture.open(folder);
        try {
            fixture.reachKey();
            var row=fixture.f.row();
            if(!fixture.journal.hasKey(fixture.actor,1).join() || row.getLevel()>=8 ||
                    !fixture.floorFlags().equals(List.of("[1]","[]")))throw new AssertionError();
            Files.writeString(folder.resolve("owner.txt"),fixture.actor.toString(),StandardOpenOption.CREATE_NEW);
            System.out.println("step4 "+fixture.actor+" level="+row.getLevel());
        }finally{fixture.close();}
    }
}

package com.ashenrealms.rpg.database;
import java.nio.file.*;
import java.util.*;
public final class ScrollFixture {
    public static void main(String[] args)throws Exception{
        var dir=Files.createDirectory(Path.of("gate-input"));
        var owners=new ArrayList<String>();
        for(int stage=0;stage<5;stage++){
            var x=new ValtheraJournalTest();
            x.open(dir);
            try{
                if(stage==4)x.earnSeals();
                else {
                    if(!x.f.db.forGeneration(x.actor,1,c->x.f.players.updateTutorialCompleted(c,x.actor,true)
                            && x.f.players.updatePlayerClass(c,x.actor,com.ashenrealms.rpg.classes.PlayerClass.VANGUARD,false)).join())
                        throw new AssertionError();
                    if(stage==1||stage==2){
                        x.visit(x.commander);
                        if(stage==2)x.meadow();
                    }
                    if(stage==3)x.readyAtEight();
                }
                owners.add(x.actor.toString());
            }finally{x.close();}
        }
        Files.write(dir.resolve("owners.txt"),owners,StandardOpenOption.CREATE_NEW);
    }
}

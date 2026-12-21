package com.ashenrealms.rpg.database;

import java.nio.file.*;
import java.util.*;

public final class PathFixture {
    public static void main(String[] args)throws Exception{
        var dir=Files.createDirectory(Path.of("gate-input"));
        var owners=new ArrayList<String>();
        for(int i=0;i<2;i++){
            var x=new ValtheraJournalTest();
            x.open(dir);
            try{
                if(i==0)x.readyAtEight();
                else {
                    x.f.db.forGeneration(x.actor,1,c->{
                        x.f.wallet.credit(c,x.actor,"mat_floor_01",7);
                        x.f.wallet.credit(c,x.actor,"mat_floor_02",1);
                        return true;
                    }).join();
                }
                owners.add(x.actor.toString());
            }finally{x.close();}
        }
        Files.write(dir.resolve("owners.txt"),owners,StandardOpenOption.CREATE_NEW);
    }
}

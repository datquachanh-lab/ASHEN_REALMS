package com.ashenrealms.rpg.database;

import java.nio.file.*;
import java.util.*;

public final class VaultFixture {
    public static void main(String[] args)throws Exception{
        var dir=Files.createDirectory(Path.of("gate-input"));
        var x=new ValtheraHuntShareTest();
        try{
            x.open(dir);
            var id=x.ids.get(1);
            x.f.db.forGeneration(id,1,c->{x.f.wallet.credit(c,id,"stone_t3",10);return null;}).join();
            Files.write(dir.resolve("owners.txt"),x.ids.stream().map(UUID::toString).toList(),StandardOpenOption.CREATE_NEW);
        }finally{x.close();}
    }
}

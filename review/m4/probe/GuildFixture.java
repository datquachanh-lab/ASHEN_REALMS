package com.ashenrealms.rpg.database;

import java.nio.file.*;
import java.util.*;

public final class GuildFixture {
    public static void main(String[] args)throws Exception{
        var dir=Files.createDirectory(Path.of("gate-input"));
        var x=new ValtheraHuntShareTest();
        try{
            x.open(dir);
            Files.write(dir.resolve("owners.txt"),x.ids.stream().map(UUID::toString).toList(),StandardOpenOption.CREATE_NEW);
        }finally{x.close();}
    }
}

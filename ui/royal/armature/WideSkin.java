package com.ashenrealms.rpg.appearance;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.race.Race;
import java.nio.file.*;
import java.util.*;
import java.util.zip.ZipFile;

/** Resolve both shapes through the plugin's own roster. No login, account or saved player. */
public class WideSkin {
    public static void main(String[] args)throws Exception {
        var look=Optional.of(new R4Roster.Look(Race.HUMAN,R4Roster.Gender.MALE,PlayerClass.VANGUARD));
        var roster=R4Roster.resolve(Map.of(new UUID(0,3),look,new UUID(0,15),look));
        if(roster.slots().size()!=2||!roster.conflicts().isEmpty())throw new AssertionError();
        try(var pack=new R4Pack(0)){
            var result=pack.publish(roster);
            Path out=Path.of(args[0]);
            Files.write(out,result.zip(),StandardOpenOption.CREATE_NEW);
            try(var z=new ZipFile(out.toFile());var old=new ZipFile(args[1])){
                String slim=R4Roster.path(3),wide=R4Roster.path(15);
                if(!Arrays.equals(z.getInputStream(z.getEntry(slim)).readAllBytes(),
                    old.getInputStream(old.getEntry(slim)).readAllBytes()))throw new AssertionError();
                System.out.println(slim+" matches QA, "+wide+" bytes "+z.getEntry(wide).getSize());
            }
        }
    }
}

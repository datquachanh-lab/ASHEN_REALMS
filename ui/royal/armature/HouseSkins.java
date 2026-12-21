package com.ashenrealms.rpg.appearance;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.race.Race;
import java.nio.file.*;
import java.util.zip.*;

public class HouseSkins {
    public static void main(String[] args)throws Exception{
        int n=0;
        try(var out=new ZipOutputStream(Files.newOutputStream(Path.of(args[0]),StandardOpenOption.CREATE_NEW))){
            for(var r:Race.values())for(var c:PlayerClass.values())for(var sex:R4Roster.Gender.values())
            for(boolean slim:new boolean[]{true,false}){
                String key=new R4Roster.Look(r,sex,c).asset(slim);
                try(var in=HouseSkins.class.getResourceAsStream(key)){
                    var image=R4Pack.badge(in.readAllBytes(),r.getId(),c.getId());
                    out.putNextEntry(new ZipEntry("assets/"+r.getId()+"_"+c.getId()+"_"+sex.name()+"_"+(slim?"slim":"classic")+".png"));
                    out.write(image);out.closeEntry();n++;
                }
            }
        }
        if(n!=112)throw new AssertionError(n);
        System.out.println(n);
    }
}

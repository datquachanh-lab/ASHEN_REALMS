package com.ashenrealms.rpg.appearance;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.race.Race;
import java.nio.file.*;
import java.util.*;
import java.util.zip.ZipFile;
import java.net.URI;
import java.security.MessageDigest;

public final class PlayerPackCheck {
    public static void main(String[] args)throws Exception {
        var id=UUID.fromString(args[0]);
        var profile=new R4Roster.Look(Race.HUMAN,R4Roster.Gender.MALE,PlayerClass.VANGUARD);
        var roster=R4Roster.resolve(Map.of(id,Optional.of(profile)));
        int slot=R4Roster.slot(id);
        String path=R4Roster.path(slot);
        if(!roster.conflicts().isEmpty() || !profile.equals(roster.slots().get(slot)))throw new AssertionError();
        try(var pack=new R4Pack(0);var preview=new ZipFile(args[1]);var gui=new ZipFile(args[2])){
            var emitted=pack.publish(roster);
            try(var stream=URI.create(emitted.url()).toURL().openStream()){
                if(!Arrays.equals(emitted.zip(),stream.readAllBytes()))throw new AssertionError();
            }
            var files=RegaliaSelectionCheck.entries(emitted);
            if(files.size()!=1||!files.containsKey(path)||gui.getEntry(path)!=null)throw new AssertionError();
            var live=files.get(path);
            var prior=preview.getInputStream(Objects.requireNonNull(preview.getEntry(path))).readAllBytes();
            System.out.println(path+" bytesEqual="+Arrays.equals(prior,live));
            System.out.println(HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(live)));
            Files.write(Path.of(args[3]),emitted.zip(),StandardOpenOption.CREATE_NEW);
        }
    }
}

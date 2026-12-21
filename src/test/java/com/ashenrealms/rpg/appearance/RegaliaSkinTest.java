package com.ashenrealms.rpg.appearance;

import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.race.Race;
import org.junit.jupiter.api.Test;
import java.util.*;
import java.io.*;
import java.util.zip.*;
import javax.imageio.ImageIO;
import static org.junit.jupiter.api.Assertions.*;

class RegaliaSkinTest {
    @Test void allRolesChangeOnlyJacketFront() throws Exception {
        var unique=new HashSet<String>();
        try (var pack=new R4Pack(0)) {
            for(var race:Race.values()) for(var gender:R4Roster.Gender.values())
                for(boolean slim:new boolean[]{false,true}) {
                    int slot=slim?0:9;
                    var base=new R4Roster.Look(race,gender);
                    var original=ImageIO.read(getClass().getResource(base.asset(slim)));
                    for(var role:PlayerClass.values()) {
                        var look=new R4Roster.Look(race,gender,role);
                        var zip=pack.publish(new R4Roster(Map.of(slot,look),Set.of()));
                        try(var z=new ZipInputStream(new ByteArrayInputStream(zip.zip()))) {
                            assertEquals("pack.mcmeta",z.getNextEntry().getName());
                            assertEquals(R4Roster.path(slot),z.getNextEntry().getName());
                            byte[] bytes=z.readAllBytes();
                            var skin=ImageIO.read(new ByteArrayInputStream(bytes));
                            int changed=0;
                            for(int y=0;y<512;y++) for(int x=0;x<512;x++) {
                                if(original.getRGB(x,y)==skin.getRGB(x,y)) continue;
                                assertTrue(x>=160 && x<224 && y>=292 && y<332);
                                changed++;
                            }
                            assertTrue(changed>200);
                            unique.add(HexFormat.of().formatHex(java.security.MessageDigest.getInstance("SHA-256").digest(bytes)));
                            assertNull(z.getNextEntry());
                        }
                    }
                }
        }
        assertEquals(112,unique.size());
    }

    @Test void sameRaceDifferentRoleCollisionDoesNotImpersonate() {
        var a=new UUID(0,0);var b=new UUID(0,18);
        var one=new R4Roster.Look(Race.HUMAN,R4Roster.Gender.MALE,PlayerClass.VANGUARD);
        var two=new R4Roster.Look(Race.HUMAN,R4Roster.Gender.MALE,PlayerClass.RANGER);
        var r=R4Roster.resolve(Map.of(a,Optional.of(one),b,Optional.of(two)));
        assertTrue(r.slots().isEmpty());
        assertEquals(Set.of(0),r.conflicts());
    }
}

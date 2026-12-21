package com.ashenrealms.rpg.appearance;

import com.ashenrealms.rpg.character.*;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.race.Race;
import java.io.*;
import java.security.MessageDigest;
import java.util.*;
import java.util.zip.*;

/** Standalone offline check against the packaged JAR. No player, Paper events or client. */
public final class RegaliaSelectionCheck {
    static void require(boolean ok) {
        if (!ok) throw new AssertionError();
    }
    static Optional<R4Roster.Look> project(UUID id,Race race,CharacterGender gender,PlayerClass role,long revision) {
        var snapshot = new IdentitySnapshot(id,1,1,revision,race,role,gender);
        var view = snapshot.appearance();
        require(view.id().equals(id) && view.generation()==1 && view.epoch()==1 && view.revision()==revision);
        require(view.race()==race && view.gender()==gender && view.role()==role);
        // Mirror the adapter conversion only. This does not invoke its Paper scheduler.
        return Optional.ofNullable(view.gender()).map(g ->
                new R4Roster.Look(view.race(),R4Roster.Gender.valueOf(g.name()),view.role()));
    }
    static Map<String,byte[]> entries(R4Pack.Revision r) throws Exception {
        require(Arrays.equals(r.hash(),MessageDigest.getInstance("SHA-1").digest(r.zip())));
        Map<String,byte[]> files=new HashMap<>();
        try(var in=new ZipInputStream(new ByteArrayInputStream(r.zip()))) {
            for(ZipEntry e;(e=in.getNextEntry())!=null;) require(files.put(e.getName(),in.readAllBytes())==null);
        }
        require(files.remove("pack.mcmeta")!=null);
        return files;
    }
    public static void main(String[] args) throws Exception {
        String[] names="alex ari efe kai makena noor steve sunny zuri".split(" ");
        int base=0,roles=0,collisions=0;
        try(var pack=new R4Pack(0)) {
            for(int i=0;i<18;i++) {
                UUID id=new UUID(0,i),peer=new UUID(0,i+18),other=new UUID(0,(i+1)%18);
                var roster=new HashMap<UUID,Optional<R4Roster.Look>>();
                String path="assets/minecraft/textures/entity/player/"+(i<9?"slim/":"wide/")+names[i%9]+".png";
                for(var race:Race.values()) for(var gender:CharacterGender.values()) {
                    roster.put(id,project(id,race,null,null,1));
                    require(pack.publish(R4Roster.resolve(roster))==null);
                    var plain=project(id,race,gender,null,2);
                    roster.put(id,plain);
                    var raw=entries(pack.publish(R4Roster.resolve(roster)));
                    byte[] skin;
                    try(var in=RegaliaSelectionCheck.class.getResourceAsStream(plain.orElseThrow().asset(i<9))) {
                        skin=in.readAllBytes();
                    }
                    require(raw.size()==1 && Arrays.equals(skin,raw.get(path)));
                    base++;
                    var distinct=new HashSet<String>();
                    for(var role:PlayerClass.values()) {
                        var look=project(id,race,gender,role,3);
                        roster.put(id,look);
                        var one=pack.publish(R4Roster.resolve(roster));
                        var images=entries(one);
                        require(images.size()==1 && images.containsKey(path) && !Arrays.equals(skin,images.get(path)));
                        require(distinct.add(HexFormat.of().formatHex(one.hash())));
                        roles++;
                        roster.put(other,plain);
                        roster.put(peer,plain);
                        var conflict=R4Roster.resolve(roster);
                        require(conflict.conflicts().equals(Set.of(i)));
                        var remaining=entries(pack.publish(conflict));
                        require(remaining.size()==1 && !remaining.containsKey(path) && remaining.containsKey(R4Roster.path((i+1)%18)));
                        roster.put(peer,look);
                        require(entries(pack.publish(R4Roster.resolve(roster))).size()==2);
                        roster.remove(other);
                        roster.remove(peer);
                        require(Arrays.equals(one.hash(),pack.publish(R4Roster.resolve(roster)).hash()));
                        collisions++;
                    }
                }
            }
        }
        require(base==252 && roles==1008 && collisions==1008);
        System.out.printf("PASS base=%d class=%d conflict_and_restore=%d%n",base,roles,collisions);
    }
}

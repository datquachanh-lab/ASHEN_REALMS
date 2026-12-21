package com.ashenrealms.rpg.world;

import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.zip.GZIPOutputStream;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraTowerMapsTest {
    @TempDir Path root;
    UUID fixture(int i,UUID id)throws IOException{
        var dir=root.resolve(TowerPortal.FLOORS.get(i));
        Files.createDirectories(dir.resolve("region"));
        Files.write(dir.resolve("region/r.0.0.mca"),new byte[12288]);
        try(var out=new DataOutputStream(Files.newOutputStream(dir.resolve("uid.dat")))){
            out.writeLong(id.getMostSignificantBits());out.writeLong(id.getLeastSignificantBits());
        }
        try(var out=new GZIPOutputStream(Files.newOutputStream(dir.resolve("level.dat")))){
            out.write(new byte[]{10,0,0,0});
        }
        return id;
    }
    void reject(List<?> pins){
        assertThrows(IOException.class,()->TowerMaps.plan(root,TowerPortal.HUB,Map.of(),pins));
    }
    @Test void optionalAndNoImplicitCreation()throws Exception{
        assertTrue(TowerMaps.plan(root,"world",Map.of(),List.of()).isEmpty());
        reject(List.of(UUID.randomUUID().toString()));
        assertFalse(Files.exists(root.resolve(TowerPortal.FLOORS.getFirst())));
    }
    @Test void allCheckedBeforeLoadingOne()throws Exception{
        UUID a=fixture(0,UUID.randomUUID()),b=fixture(1,UUID.randomUUID());
        var pins=List.of(a.toString(),b.toString());
        assertEquals(List.of(a,b),TowerMaps.plan(root,TowerPortal.HUB,Map.of(),pins).stream().map(TowerMaps.MapId::id).toList());
        reject(pins.reversed());reject(List.of(a.toString(),2));reject(Collections.nCopies(8,a.toString()));
        assertThrows(IOException.class,()->TowerMaps.plan(root,"world",Map.of(),pins));
        assertThrows(IOException.class,()->TowerMaps.plan(root,TowerPortal.HUB,Map.of("world_nexus",b),pins));
        fixture(1,a);reject(List.of(a.toString(),a.toString()));
    }
    @Test void finalePinCannotReplaceAFloor()throws Exception{
        var pins=new ArrayList<String>();
        for(int i=0;i<7;i++)pins.add(fixture(i,UUID.randomUUID()).toString());
        var extra=UUID.fromString(pins.getLast());
        assertThrows(IOException.class,()->TowerMaps.plan(root,TowerPortal.HUB,Map.of(),pins.subList(0,6),extra.toString()));
        assertThrows(IOException.class,()->TowerMaps.plan(root,TowerPortal.HUB,Map.of(),pins,extra.toString()));
        Files.move(root.resolve(TowerPortal.FLOORS.getLast()),root.resolve(TowerPortal.FINALE));
        pins.set(6,fixture(6,UUID.randomUUID()).toString());
        var result=TowerMaps.plan(root,TowerPortal.HUB,Map.of(),pins,extra.toString());
        assertEquals(new TowerMaps.MapId(TowerPortal.FINALE,extra),result.getLast());
    }
    @Test void rejectBrokenCopies()throws Exception{
        UUID a=fixture(0,UUID.randomUUID());
        var pins=List.of(a.toString());
        var dir=root.resolve(TowerPortal.FLOORS.getFirst());
        Files.write(dir.resolve("region/r.0.0.mca"),new byte[8192]);reject(pins);
        fixture(0,a);Files.write(dir.resolve("level.dat"),new byte[]{3});reject(pins);
        fixture(0,a);Files.write(dir.resolve("uid.dat"),new byte[15]);reject(pins);
    }
}

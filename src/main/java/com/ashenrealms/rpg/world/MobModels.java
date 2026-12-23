package com.ashenrealms.rpg.world;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.*;
import java.util.*;

/** Art ownership is independent of loot and of any optional display plugin. */
public final class MobModels {
    public static final String AETHERION="eternal_aetherion";
    private MobModels(){}
    private record Entry(String world,String hash){}
    private static final Map<String,Entry> MODELS=read();
    private static Map<String,Entry> read(){
        var data=new HashMap<String,Entry>();
        var digests=new HashSet<String>();
        var counts=new int[7];
        try(var in=MobModels.class.getResourceAsStream("/config/mob_models.sha256")){
            if(in==null)throw new IOException("Missing mob ownership manifest");
            var reader=new BufferedReader(new InputStreamReader(in,StandardCharsets.US_ASCII));
            for(String row;(row=reader.readLine())!=null;){
                if(!row.matches("[1-7] [a-z0-9_]+ [a-f0-9]{64}"))throw new IOException("Invalid mob manifest row");
                String[] fields=row.split(" ");
                int i=Integer.parseInt(fields[0])-1;
                if(data.put(fields[1],new Entry(TowerPortal.FLOORS.get(i),fields[2]))!=null || !digests.add(fields[2]))
                    throw new IOException("Repeated mob model "+fields[1]);
                counts[i]++;
            }
            if(Arrays.stream(counts).anyMatch(n->n!=23))throw new IOException("Incomplete mob manifest");
        }catch(IOException e){throw new UncheckedIOException(e);}
        String hash="85b9652ec5696f3bd942053bff092de0d1d408af1634c50f923808f01e06adbd";
        if(data.putIfAbsent(AETHERION,new Entry(TowerPortal.FINALE,hash))!=null || !digests.add(hash))
            throw new IllegalStateException("Finale model overlaps a floor");
        return Map.copyOf(data);
    }
    public static Optional<String> nativeWorld(String id){
        return Optional.ofNullable(MODELS.get(id)).map(Entry::world);
    }

    public static boolean permits(String world,String species,String model){
        Entry e=species==null?null:MODELS.get(species);
        return e!=null && e.world.equals(world) && species.equals(model);
    }
    public static boolean matches(String world,String model,Path path) throws IOException {
        if(!permits(world,model,model) || !Files.isRegularFile(path,LinkOption.NOFOLLOW_LINKS)
                || !path.getFileName().toString().equals(model+".bbmodel"))return false;
        try(var stream=Files.newInputStream(path)){
            var digest=MessageDigest.getInstance("SHA-256");
            new DigestInputStream(stream,digest).transferTo(OutputStream.nullOutputStream());
            return MODELS.get(model).hash.equals(HexFormat.of().formatHex(digest.digest()));
        }catch(NoSuchAlgorithmException impossible){throw new AssertionError(impossible);}
    }
}

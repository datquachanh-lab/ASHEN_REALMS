package com.ashenrealms.rpg.world;

import java.io.*;
import java.util.*;
import com.google.gson.Gson;
import java.nio.charset.StandardCharsets;

/** Immutable, world-bound geometry. Layout files can select the preset, never supply roster or level data. */
final class TerrainV4 {
    private record Patch(int floor,int zone,String elite,int[] center,int[] gate,int low,int high,int[][] polygon){
        boolean contains(double x,double z){
            boolean hit=false;
            for(int i=0,j=polygon.length-1;i<polygon.length;j=i++){
                int[] a=polygon[i],b=polygon[j];
                if((a[1]>z)!=(b[1]>z) && x<a[0]+(z-a[1])*(b[0]-a[0])/(b[1]-a[1]))hit=!hit;
            }
            return hit;
        }
    }
    private final Patch[] patches=new Patch[6];
    TerrainV4(int floor,List<HuntingAtlas.Zone> zones,int start,int end){
        try(var in=TerrainV4.class.getResourceAsStream("/config/terrain_v4.json")){
            if(in==null)throw new IOException("Missing terrain_v4.json");
            var all=new Gson().fromJson(new InputStreamReader(in,StandardCharsets.UTF_8),Patch[].class);
            if(all.length!=42)throw new IOException("Incomplete terrain preset");
            for(var p:all)if(p.floor==floor){
                int i=p.zone-1;
                if(i<0 || i>=6 || patches[i]!=null || !zones.get(i).elite().equals(p.elite)
                        || p.low>p.high || p.polygon.length<3 || !p.contains(p.center[0]+.5,p.center[1]+.5))
                    throw new IOException("Wrong habitat on floor "+floor);
                patches[i]=p;
            }
            for(int i=0;i<6;i+=2){
                var a=patches[i];var b=patches[i+1];
                if(a==null || b==null || a.low!=start || b.low!=start || a.high!=b.high)
                    throw new IOException("Broken hunting progression");
                start=a.high+1;
            }
            if(start!=end+1)throw new IOException("Wrong floor level cap");
        }catch(IOException e){throw new UncheckedIOException(e);}
    }
    int index(double x,double z){
        for(int i=0;i<6;i++)if(patches[i].contains(x,z))return i;
        return -1;
    }
    HuntingAtlas.Site site(int i,int y,boolean gate){
        int[] p=gate?patches[i].gate:patches[i].center;
        return new HuntingAtlas.Site(p[0],y,p[1]);
    }
    int low(int i){return patches[i].low;}
    int high(int i){return patches[i].high;}
}

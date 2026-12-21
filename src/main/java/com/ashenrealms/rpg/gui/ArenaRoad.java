package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.world.HuntingAtlas;
import com.ashenrealms.rpg.world.HuntingAtlas.Site;
import com.google.gson.Gson;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

/** Advisory X/Z bearings. No access grants, chunk loads, entity lookups or movement. */
record ArenaRoad(int floor,String id,Integer gate,List<List<Integer>> path,List<Integer> stand,
                 List<Integer> boss,int radius) {
    private static final Map<String,ArenaRoad> ROADS=read();
    private static Map<String,ArenaRoad> read(){
        try(var in=ArenaRoad.class.getResourceAsStream("/config/arena_roads_v4.json")){
            if(in==null)throw new IOException("Missing arena roads");
            var entries=new Gson().fromJson(new InputStreamReader(in,StandardCharsets.UTF_8),ArenaRoad[].class);
            var result=new HashMap<String,ArenaRoad>();
            for(var road:entries){
                if(result.put(road.id,road)!=null || road.path.size()<2 || road.path.stream().anyMatch(p->p.size()!=2)
                        || road.stand.size()!=3 || road.boss.size()!=3
                        || !road.path.getLast().equals(List.of(road.stand.getFirst(),road.stand.getLast())))
                    throw new IOException("Invalid arena road "+road.id);
            }
            if(result.size()!=28)throw new IOException("Incomplete arena roads");
            return Map.copyOf(result);
        }catch(IOException e){throw new UncheckedIOException(e);}
    }

    static ArenaRoad match(int floor,HuntingAtlas.Floor atlas,HuntingAtlas.Territory t){
        if(!atlas.terrainV4())return null;
        var road=ROADS.get(t.mob());
        var at=t.center();
        if(road==null || road.floor!=floor || t.radius()!=road.radius
                || !road.boss.equals(List.of(at.x(),at.y(),at.z())) || road.stand.get(1)!=at.y())return null;
        if(road.gate!=null){
            if(road.gate<3 || road.gate>6)return null;
            var start=atlas.gate(road.gate-1);
            if(!road.path.getFirst().equals(List.of(start.x(),start.z())))return null;
        }
        double distance=Math.hypot(road.stand.getFirst()-at.x(),road.stand.getLast()-at.z());
        return distance>=30 && distance<=32?road:null;
    }
    Site waiting(){return new Site(stand.getFirst(),stand.get(1),stand.getLast());}

    record Marker(String label,Site site,boolean showY){
        String text(double x,double z){
            return label+" · "+HuntDirectory.bearing(site,x,z)+(showY?" · Y "+site.y():"");
        }
    }
    Marker next(double x,double z){
        var point=new Marker("Điểm chờ",waiting(),true);
        if(Math.hypot(x-boss.getFirst()-.5,z-boss.getLast()-.5)<=radius)return point;
        // Follow the current segment, including the transition through a bend.
        for(int i=path.size()-1;i>0;i--){
            var a=path.get(i-1);
            var b=path.get(i);
            double dx=b.getFirst()-a.getFirst(),dz=b.getLast()-a.getLast();
            double px=x-a.getFirst()-.5,pz=z-a.getLast()-.5;
            double t=Math.clamp((px*dx+pz*dz)/(dx*dx+dz*dz),0,1);
            if(Math.hypot(px-t*dx,pz-t*dz)>8)continue;
            if(i==path.size()-1)return point;
            return new Marker("Chỗ rẽ",new Site(b.getFirst(),0,b.getLast()),false);
        }
        var start=path.getFirst();
        String name=gate==null?"Nút phố đông":"Lối bãi "+gate;
        return new Marker(name,new Site(start.getFirst(),0,start.getLast()),false);
    }
}

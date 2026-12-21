package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.Valthera;
import com.google.gson.Gson;
import java.nio.file.*;
import java.util.*;

public final class RouteBook {
    record Leg(int floor,int src,int dst,String name,int samples,int lights,List<int[]> route){}
    public static void main(String[] args)throws Exception{
        var book=TowerBestiary.load();
        Path dir=Path.of(args[0]);
        List<Leg> legs=new ArrayList<>();
        for(int f=1;f<=7;f++){
            var world=TowerPortal.FLOORS.get(f-1);
            var atlas=f==1?Valthera.load(dir.resolve("valthera-layout.yml")).atlas():HuntingAtlas.upper(f,dir);
            var star=Objects.requireNonNull(GuardianRoad.match(f,atlas));
            var net=FarmRoad.network(f,atlas);
            for(int src=0;src<=6;src++)for(int dst=1;dst<=11;dst++){
                if(src==dst || (dst==11&&src!=0))continue;
                var origin=src==0?atlas.city():atlas.waypoint(src-1).orElseThrow();
                String id=dst==11?atlas.guardian():dst>6?atlas.territories().get(dst-7).mob():null;
                String name=id==null?atlas.zones().get(dst-1).name():book.require(world,id).mob().name();
                FarmRoad road=dst==11?null:dst<=6?net.fields().get(dst-1):Objects.requireNonNull(net.arenas().get(id));
                var end=road==null?star.rally():road.arena==null?road.gate:road.arena.waiting();
                double x=origin.x()+.5,z=origin.z()+.5;
                List<int[]> path=new ArrayList<>();
                path.add(new int[]{origin.x(),origin.z()});
                var walk=star.new Follow(road);
                int samples=0,lights=0;
                while(true){
                    var state=walk.sample(++samples*10,x,end.y(),z);
                    if(state==GuardianRoad.State.ARRIVED)break;
                    if(state!=GuardianRoad.State.WALK||samples>2000)throw new IllegalStateException(f+" "+src+" "+dst);
                    var mark=walk.target().site();
                    int[] p={mark.x(),mark.z()};
                    if(!Arrays.equals(path.getLast(),p))path.add(p);
                    double dx=mark.x()+.5-x,dz=mark.z()+.5-z;
                    double len=Math.sqrt(dx*dx+dz*dz);
                    int count=Math.min(8,(int)(len*2));
                    if(count<2)throw new IllegalStateException("short step");
                    lights+=count;
                    for(int j=0;j<Math.min(4,count);j++){x+=dx/len*.5;z+=dz/len*.5;}
                }
                if(Math.hypot(x-end.x()-.5,z-end.z()-.5)>1.5)throw new IllegalStateException("arrival");
                // Arrival radius can include a corner just before the exact pin in Noctharis.
                if(!Arrays.equals(path.getLast(),new int[]{end.x(),end.z()}))path.add(new int[]{end.x(),end.z()});
                legs.add(new Leg(f,src,dst,name,samples,lights,path));
            }
        }
        System.out.write(new Gson().toJson(legs).getBytes(java.nio.charset.StandardCharsets.UTF_8));
    }
}

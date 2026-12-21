package com.ashenrealms.rpg.gui;
import com.ashenrealms.rpg.world.*;
import java.nio.file.*;
import java.util.*;

public class FieldGuardianProbe {
    public static void main(String[] args)throws Exception {
        Path dir=Path.of(args[0]);
        for(int n=6;n<=7;n++){
            String world=TowerPortal.FLOORS.get(n-1);
            Files.writeString(dir.resolve(world+"-hunts.yml"),"world: "+world+"\nterrain: v4\n",StandardOpenOption.CREATE_NEW);
            var atlas=HuntingAtlas.upper(n,dir);
            var road=GuardianRoad.match(n,atlas);
            var net=FarmRoad.network(n,atlas);
            var starts=new TreeMap<String,HuntingAtlas.Site>();
            for(int i=0;i<6;i++)starts.put("field"+(i+1),atlas.waypoint(i).orElseThrow());
            net.arenas().forEach((name,arena)->starts.put(name,arena.arena.waiting()));
            for(var row:starts.entrySet())for(var pad:List.of(GuardianRoad.Pad.ENDLESS,GuardianRoad.Pad.NORMAL)){
                var walk=road.fromFields(net.home());
                var p=row.getValue();
                double x=p.x()+.5,z=p.z()+.5;
                var points=new ArrayList<List<Integer>>();
                points.add(List.of(p.x(),p.z()));
                for(int tick=0;;tick+=10){
                    if(tick>30000)throw new AssertionError();
                    var state=walk.sample(tick,x,road.rally().y(),z,pad);
                    if(state==GuardianRoad.State.ARRIVED)break;
                    if(state!=GuardianRoad.State.WALK)throw new AssertionError(state);
                    var q=walk.target().site();
                    var point=List.of(q.x(),q.z());
                    if(!point.equals(points.getLast()))points.add(point);
                    double dx=q.x()+.5-x,dz=q.z()+.5-z;
                    double k=Math.min(1,2.1/Math.hypot(dx,dz));
                    x+=k*dx;z+=k*dz;
                }
                System.out.println("route "+n+" "+row.getKey()+" "+pad+" "+points);
            }
        }
    }
}

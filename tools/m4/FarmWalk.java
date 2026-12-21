package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.Valthera;
import java.nio.file.*;
import java.util.Locale;
import com.google.gson.Gson;
import java.io.InputStreamReader;

public final class FarmWalk {
    static double gap(double x,double z,int[][][] network){
        double min=Double.POSITIVE_INFINITY;
        for(int[][] path:network)for(int j=1;j<path.length;j++){
            int[] a=path[j-1],b=path[j];
            double dx=b[0]-a[0],dz=b[1]-a[1],px=x-.5-a[0],pz=z-.5-a[1];
            double t=Math.clamp((px*dx+pz*dz)/(dx*dx+dz*dz),0,1);
            min=Math.min(min,Math.hypot(px-t*dx,pz-t*dz));
        }
        return min;
    }
    public static void main(String[] args)throws Exception{
        var dir=Path.of(args[0]);
        int[][][][] plans;
        try(var reader=new InputStreamReader(FarmWalk.class.getResourceAsStream("/config/farm_roads_v4.json"))){
            plans=new Gson().fromJson(reader,int[][][][].class);
        }
        System.out.println("floor\tfrom\tto\tstep\tblocks\tmaxGap\tendGap");
        for(int f=1;f<=7;f++){
            var atlas=f==1?Valthera.load(dir.resolve("valthera-layout.yml")).atlas():HuntingAtlas.upper(f,dir);
            var guardian=GuardianRoad.match(f,atlas);
            for(var road:FarmRoad.routes(f,atlas))for(int src=-1;src<6;src++){
                if(src==road.index)continue;
                var p=src<0?atlas.city():atlas.waypoint(src).orElseThrow();
                for(double step:new double[]{1.0,2.1,2.8}){
                    var walk=guardian.new Follow(road);
                    double x=p.x()+.5,z=p.z()+.5,blocks=0,max=0;
                    for(int t=0;;t+=10){
                        var state=walk.sample(t,x,0,z);
                        if(state==GuardianRoad.State.ARRIVED)break;
                        if(state!=GuardianRoad.State.WALK||t>40000)
                            throw new IllegalStateException(f+" "+src+" "+road.index+" "+x+" "+z+" "+state);
                        var mark=walk.target().site();
                        double dx=mark.x()+.5-x,dz=mark.z()+.5-z;
                        double len=Math.hypot(dx,dz);
                        double scale=Math.min(1,step/len);
                        for(int j=0;j<6;j++)
                            max=Math.max(max,gap(x+dx*scale*j/6,z+dz*scale*j/6,plans[f-1]));
                        x+=dx*scale;z+=dz*scale;blocks+=scale*len;
                    }
                    double end=Math.hypot(x-road.gate.x()-.5,z-road.gate.z()-.5);
                    if(!(end<=1.5 && max<=4))throw new IllegalStateException("gap "+max+" end "+end);
                    System.out.printf(Locale.ROOT,"%d\t%d\t%d\t%.1f\t%.3f\t%.3f\t%.3f%n",f,src+1,road.index+1,step,blocks,max,end);
                }
            }
        }
    }
}

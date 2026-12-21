package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.Valthera;
import java.nio.file.*;
import java.util.*;

public final class RoadExposure {
    record Outline(int floor,int zone,int[][] polygon){}
    static Outline[] outlines;
    static Valthera first;
    interface FieldCheck { void verify(int origin,int destination,int zone,double x,double z,double distance2); }
    static FieldCheck check;
    static final int[] aggro=new int[6],leash=new int[6];
    static double gap2(double x,double z,int[][] poly){
        double best=Double.POSITIVE_INFINITY;
        int[] a=poly[poly.length-1];
        for(var b:poly){
            double dx=b[0]-a[0],dz=b[1]-a[1],px=x-a[0],pz=z-a[1];
            double t=Math.clamp((dx*px+dz*pz)/(dx*dx+dz*dz),0,1);
            best=Math.min(best,(px-dx*t)*(px-dx*t)+(pz-dz*t)*(pz-dz*t));
            a=b;
        }
        return best;
    }
    static final class Walk {
        final int floor,origin,destination;
        int samples,foreign,higher,boss;
        final HuntingAtlas.Floor atlas;
        final Set<String> zones=new TreeSet<>();
        final Set<Integer> near=new TreeSet<>(),chase=new TreeSet<>();
        Walk(int f,int s,int d,HuntingAtlas.Floor a){floor=f;origin=s;destination=d;atlas=a;}
        void sample(double x,double z){
            samples++;
            var area=atlas.territory(x,z);
            if(area!=null && (destination<7 || destination>10 || area!=atlas.territories().get(destination-7))){
                boss++;
                zones.add(area.mob());
            }
            if(destination!=11 && atlas.inArena(x,z)){
                boss++;
                zones.add("Guardian");
            }
            var zone=atlas.zone(x,z);
            if(floor==1 && area==null && zone==null && !atlas.inArena(x,z)
                    && !first.resetAggro(new Valthera.Point(x,z))){
                for(var outline:outlines){
                    int n=outline.zone;
                    if(outline.floor!=1 || n==origin || n==destination)continue;
                    double d=gap2(x,z,outline.polygon);
                    if(check!=null && d<=leash[n-1]*leash[n-1])check.verify(origin,destination,n,x,z,d);
                    if(d<=aggro[n-1]*aggro[n-1])near.add(n);
                    if(d<=leash[n-1]*leash[n-1])chase.add(n);
                }
            }
            if(zone==null)return;
            int i=atlas.zones().indexOf(zone);
            if(i+1==origin || i+1==destination)return;
            foreign++;
            zones.add("F"+(i+1));
            if(destination<=6 && atlas.low(i)>atlas.high(destination-1))higher++;
        }
        void segment(int[] a,int[] b){
            double x=b[0]-a[0],z=b[1]-a[1],len=Math.hypot(x,z);
            if(len==0)throw new IllegalStateException("zero length");
            int n=(int)Math.ceil(2*len);
            for(int j=0;j<=n;j++)for(int side=-4;side<=4;side++){
                sample(a[0]+.5+x*j/n-z/len*side,a[1]+.5+z*j/n+x/len*side);
            }
        }
        void report(){
            System.out.printf("%d\t%d\t%d\t%d\t%d\t%d\t%d\t%s\t%s\t%s%n",floor,origin,destination,samples,foreign,higher,boss,String.join(",",zones),floor==1?near:"-",floor==1?chase:"-");
        }
    }
    public static void main(String[] args)throws Exception{
        Path dir=Path.of(args[0]);
        System.out.println("floor\tsrc\tdst\tsamples\totherField\thigherThanDest\totherArena\tintersections\tnearOutline\tleashOutline");
        first=Valthera.load(dir.resolve("valthera-layout.yml"));
        try(var in=RoadExposure.class.getResourceAsStream("/config/terrain_v4.json")){
            outlines=new com.google.gson.Gson().fromJson(new java.io.InputStreamReader(in),Outline[].class);
        }
        for(int i=0;i<6;i++){
            var zone=first.atlas().zones().get(i);
            var ids=new ArrayList<>(zone.normal());
            ids.add(zone.elite());
            for(var id:ids){
                var style=first.behaviour(id);
                aggro[i]=Math.max(aggro[i],style.aggro());
                leash[i]=Math.max(leash[i],style.leash());
            }
        }
        HuntingAtlas.Floor atlas=null;
        int prev=0;
        for(String line:Files.readAllLines(Path.of(args[1]))){
            String[] columns=line.split(" ");
            int floor=Integer.parseInt(columns[0]);
            if(floor!=prev){
                atlas=floor==1?Valthera.load(dir.resolve("valthera-layout.yml")).atlas():HuntingAtlas.upper(floor,dir);
                prev=floor;
            }
            if(!atlas.terrainV4())throw new IllegalStateException("wrong layout");
            var walk=new Walk(floor,Integer.parseInt(columns[1]),Integer.parseInt(columns[2]),atlas);
            int[] last=null;
            for(int j=3;j<columns.length;j+=2){
                int[] point={Integer.parseInt(columns[j]),Integer.parseInt(columns[j+1])};
                if(last!=null)walk.segment(last,point);
                last=point;
            }
            walk.report();
        }
    }
}

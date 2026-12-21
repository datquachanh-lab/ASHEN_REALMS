package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.world.*;
import java.util.*;
import java.nio.file.*;
import java.util.random.RandomGenerator;
import java.awt.Polygon;

public class V4Survey {
    record End(boolean high) implements RandomGenerator {
        public long nextLong(){throw new AssertionError();}
        public int nextInt(int a,int b){if(b<=a)throw new AssertionError();return high?b-1:a;}
    }
    public static void main(String[] args)throws Exception{
        var atlas=HuntingAtlas.load();
        var rules=Valthera.load();
        var syl=new Sylvaris();
        var mine=new Khazrund(syl.book);
        var report=new ArrayList<String>();
        for(String line:Files.readAllLines(Path.of(args[0]))){
            var parts=line.split(" ");
            int f=Integer.parseInt(parts[0]),i=Integer.parseInt(parts[1]);
            var floor=atlas.get(f);
            var target=floor.zones().get(i);
            String world=TowerPortal.FLOORS.get(f-1);
            var poly=new Polygon();
            for(int j=4;j<parts.length;j+=2)poly.addPoint(Integer.parseInt(parts[j]),Integer.parseInt(parts[j+1]));
            var rect=poly.getBounds();
            int total=0,right=0,blocked=0;
            for(int x=rect.x;x<rect.x+rect.width;x++)for(int z=rect.y;z<rect.y+rect.height;z++){
                if(!poly.contains(x+.5,z+.5))continue;
                total++;
                if(floor.zone(x+.5,z+.5)==target)right++;
                if(floor.territory(x+.5,z+.5)!=null || floor.inArena(x+.5,z+.5))blocked++;
            }
            var centre=floor.zone(Integer.parseInt(parts[2])+.5,Integer.parseInt(parts[3])+.5);
            var wp=floor.waypoint(i).orElseThrow();
            var p=new Valthera.Point(wp.x()+.5,wp.z()+.5);
            var upper=f>=4?new Frontier(syl.book,f):null;
            var ids=new ArrayList<>(target.normal());ids.add(target.elite());
            var levels=new ArrayList<String>();
            for(var id:ids){
                var mob=syl.book.require(world,id).mob();
                for(boolean high:new boolean[]{false,true}){
                    var rng=new End(high);
                    int level=switch(f){
                        case 1->rules.levelAt(mob,p,rng);
                        case 2->syl.level(mob,p,rng);
                        case 3->mine.level(mob,p,rng);
                        default->upper.level(mob,p,rng);
                    };
                    levels.add(""+level);
                }
            }
            report.add((centre==null?0:floor.zones().indexOf(centre)+1)+" "+total+" "+right+" "+blocked+" "+String.join(" ",levels));
        }
        Files.write(Path.of(args[1]),report);
    }
}

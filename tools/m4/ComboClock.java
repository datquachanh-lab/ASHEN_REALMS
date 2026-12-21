package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.combat.CombatClock;
import com.google.gson.Gson;
import java.util.*;
import java.nio.file.*;
import static com.ashenrealms.rpg.world.valthera.ValtheraBehaviour.*;

/** Baseline profiles, uninterrupted close encounters. No player, pathfinding or actual hit claim. */
public final class ComboClock {
    record Pair(int delay,int tick,String next,double distance,double fraction,int lastStrike){}
    final Map<String,Pair> pairs=new TreeMap<>();
    void record(String name,Move previous,int start,int tick,Move next,double distance,double fraction){
        if(previous==null)return;
        int last=previous.impact(previous.area().hits()-1);
        if(tick-start<=last)throw new AssertionError(name+" "+previous.clip());
        pairs.merge(name+"/"+previous.clip(),new Pair(tick-start,start,next.clip(),distance,fraction,last),
            (a,b)->a.delay<=b.delay?a:b);
    }
    void run(String name,ValtheraBehaviour style,double distance,double hp){
        Brain brain=new Brain(style);
        Colossus col=new Colossus(2000);
        Executioner exe=new Executioner();
        Warhound hound=new Warhound(new CombatClock(()->0L));
        Move prev=null;
        int start=0;
        for(int t=0;t<1800;t++){
            col.advance(t);
            exe.advance(t,0,0,0);
            if(brain.current()!=null){
                Move cast=brain.current();
                int hit=brain.advance(t);
                if(hit==0&&Executioner.BANNER.equals(cast.clip()))exe.raise(t,0,0,0);
                continue;
            }
            if(t%5!=0||brain.recovering(t))continue;
            Move m=switch(name){
                case Colossus.ID -> col.choose(brain,distance,hp);
                case Executioner.ID -> exe.choose(brain,t,distance,hp);
                case Warhound.ID -> hound.choose(brain,t,distance,"vanguard");
                default -> brain.begin(t,distance,true);
            };
            if(m==null)continue;
            record(name,prev,start,t,m,distance,hp);
            prev=m;start=t;
        }
    }
    void guardian(String name,double distance){
        var boss=new FallenGuardian(1);
        Move prev=null;int start=0;
        for(int t=1;t<=1800;t++){
            boss.advance(t,.5,false);
            if(boss.current()!=null){boss.impact();continue;}
            Move m=boss.begin(distance);
            if(m==null)continue;
            record(name,prev,start,t,m,distance,.5);
            prev=m;start=t;
        }
    }
    public static void main(String[] args)throws Exception{
        var rules=Valthera.load();
        var forest=new Sylvaris();
        var mine=new Khazrund(forest.book);
        var sim=new ComboClock();
        for(String name:Files.readAllLines(Path.of(args[0]))){
            for(double d:new double[]{1,2,2.5,3,3.5,4,5,6,7,8,10,12}){
                if(name.equals("valthera_fallen_guardian"))sim.guardian(name,d);
                else {
                    var style=name.startsWith("valthera_")?rules.behaviour(name):
                            name.startsWith("sylvaris_")?forest.style(name):mine.style(name);
                    for(double hp:new double[]{1,.45})sim.run(name,style,d,hp);
                }
            }
        }
        Files.writeString(Path.of(args[1]),new Gson().toJson(sim.pairs));
    }
}

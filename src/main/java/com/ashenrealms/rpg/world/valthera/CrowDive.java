package com.ashenrealms.rpg.world.valthera;

import java.util.HashSet;
import java.util.Set;
import java.util.UUID;
import java.util.function.Predicate;
import org.bukkit.Location;
import org.bukkit.entity.Husk;
import org.bukkit.util.Vector;

/** Rise, hover, sweep. Only a completed physics segment can make contact. */
public final class CrowDive {
    public static final String ID="valthera_scavenger_crow";
    public static final double HEIGHT=2.2;
    private final Husk body;
    private final Location ground;
    private final Vector heading;
    private final FlightCorridor corridor;
    private final ValtheraBehaviour.Move move;
    private final double hp;
    private final Set<UUID> touched=new HashSet<>();
    private int tick;
    private double from,to,previous;
    private boolean stopped,finished;

    public CrowDive(Husk body,Vector aim,ValtheraBehaviour.Move move,Predicate<Location> permitted){
        this.body=body;
        this.move=move;
        ground=body.getLocation();
        heading=aim.clone().setY(0).normalize();
        heading.checkFinite();
        corridor=new FlightCorridor(body,ground,permitted);
        hp=body.getHealth();
    }
    public static double height(double progress){
        if(!Double.isFinite(progress) || progress<0 || progress>1)throw new IllegalArgumentException();
        return .12+(HEIGHT-.12)*(1-progress)*(1-progress);
    }
    public static double rise(int tick,int windup){
        if(tick<0 || windup<3 || tick>windup)throw new IllegalArgumentException();
        double t=Math.min(1,tick/(double)(windup-2));
        return HEIGHT*t*(2-t);
    }
    private Location point(int step){
        if(step<=move.windup())return ground.clone().add(0,rise(step,move.windup()),0);
        double t=(double)(step-move.windup())/move.active();
        return ground.clone().add(heading.clone().multiply(move.area().range()*t)).add(0,height(t),0);
    }
    public void step(){
        from=to=0;
        if(stopped)return;
        var at=body.getLocation();
        int end=move.windup()+move.active();
        if(!body.isValid() || body.isDead() || at.getWorld()!=ground.getWorld() ||
                at.distanceSquared(point(tick))>.04 || (tick<=move.windup() && body.getHealth()<hp)
                || !corridor.clear(at)){stop();return;}
        if(tick==0){
            for(int i=0;i<end;i++)if(!corridor.segment(point(i),point(i+1))){stop();return;}
            body.setGravity(false);
        }
        if(tick>move.windup()){
            if(!corridor.segment(point(tick-1),at)){stop();return;}
            from=previous;
            to=Math.min(move.area().range(),at.toVector().subtract(ground.toVector()).dot(heading));
            previous=to;
        }
        if(tick==end){finished=true;stop();return;}
        var next=point(tick+1);
        if(!corridor.segment(at,next)){stop();return;}
        body.setVelocity(next.toVector().subtract(at.toVector()));
        tick++;
    }
    public boolean contact(UUID id,Location at){
        if(to<=from || at.getWorld()!=ground.getWorld())return false;
        var d=at.toVector().subtract(ground.toVector());
        double forward=d.dot(heading),side=d.getZ()*heading.getX()-d.getX()*heading.getZ();
        return forward>=from-1e-6 && forward<=to+1e-6 && move.area().covers(forward,side,0)
                && Math.abs(d.getY())<=1 && height(forward/move.area().range())<=d.getY()+1.8 && touched.add(id);
    }
    public boolean stopped(){return stopped;}
    public boolean finished(){return finished;}
    public void stop(){
        if(stopped)return;
        stopped=true;
        if(!finished)from=to=0;
        if(body.isValid() && tick>0){
            body.setGravity(true);
            body.setVelocity(new Vector());
        }
    }
}

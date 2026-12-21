package com.ashenrealms.rpg.world.valthera;

import java.util.function.Predicate;
import org.bukkit.Location;
import org.bukkit.entity.Husk;
import org.bukkit.util.Vector;

/** Six physics steps between the second sweep and the third impact. No teleport or predicted hit. */
public final class EclipseLeap {
    public static final int STEPS=6;
    public static final double RANGE=6.5,RADIUS=2.25;
    private final Husk host;
    private final Location origin,landing;
    private final Vector delta;
    private final FlightCorridor corridor;
    private int sent;
    private boolean stopped,landed;

    public EclipseLeap(Husk host,Location start,Location landing,Predicate<Location> permitted) {
        this.host=host;
        this.origin=start.clone();
        this.landing=landing.clone();
        this.corridor=new FlightCorridor(host,this.origin,permitted);
        if(start.getWorld()!=landing.getWorld() || start.distance(landing)>RANGE+.0001 || start.getY()!=landing.getY())
            throw new IllegalArgumentException("Invalid leap");
        delta=landing.toVector().subtract(start.toVector());
    }
    public static double height(int tick){
        if(tick<0 || tick>STEPS)throw new IllegalArgumentException("Invalid step");
        double t=(double)tick/STEPS;
        return 5*t*(1-t);
    }
    private Location point(int n) {
        return origin.clone().add(delta.clone().multiply((double)n/STEPS)).add(0,height(n),0);
    }
    public void step(){
        if(stopped)return;
        var pos=host.getLocation();
        if(!host.isValid() || host.isDead() || pos.getWorld()!=origin.getWorld()
                || pos.distanceSquared(point(sent))>.16){stop();return;}
        if(sent==0)for(int i=1;i<=STEPS;i++)if(!corridor.segment(point(i-1),point(i))){stop();return;}
        if(sent==STEPS){
            landed=pos.distanceSquared(landing)<=.04 && corridor.clear(pos)
                    && pos.clone().subtract(0,.08,0).getBlock().getType().isOccluding();
            stop();
            return;
        }
        var next=point(sent+1);
        if(!corridor.segment(pos,next)){stop();return;}
        host.setVelocity(next.toVector().subtract(pos.toVector()));
        sent++;
    }
    public void stop(){
        if(stopped)return;
        stopped=true;
        if(host.isValid())host.setVelocity(new Vector(0,Math.min(0,host.getVelocity().getY()),0));
    }
    public boolean landed(){return landed;}
    public boolean covers(Location target){
        if(!landed || target.getWorld()!=origin.getWorld())return false;
        Location pos=host.getLocation();
        return Math.abs(target.getY()-pos.getY())<=2.5 && Math.hypot(target.getX()-pos.getX(),target.getZ()-pos.getZ())<=RADIUS
                && Math.hypot(target.getX()-origin.getX(),target.getZ()-origin.getZ())<=RANGE;
    }
}

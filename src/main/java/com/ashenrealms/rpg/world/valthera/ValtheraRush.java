package com.ashenrealms.rpg.world.valthera;

import java.util.HashSet;
import java.util.Set;
import java.util.UUID;
import java.util.function.Predicate;
import org.bukkit.Location;
import org.bukkit.entity.Husk;
import org.bukkit.util.Vector;

/** Moves the real host via physics. Contacts use observed displacement, never predicted range. */
public final class ValtheraRush {
    private final Husk host;
    private final Location start;
    private final Vector aim;
    private final double reach,width;
    private final int ticks;
    private final Set<UUID> touched=new HashSet<>();
    private int impulses;
    private double previous,current;
    private boolean done;
    private boolean wall;
    private final boolean trample;
    public boolean hitWall() { return wall; }

    public ValtheraRush(Husk host,Vector heading,ValtheraBehaviour.Move move) {
        if (move.area().shape()!=ValtheraBehaviour.Shape.LINE || heading.lengthSquared()<1e-9)
            throw new IllegalArgumentException("Expected charge");
        this.host=host;
        start=host.getLocation();
        aim=heading.clone().setY(0).normalize();
        aim.checkFinite();
        reach=move.area().range();
        width=move.area().width();
        ticks=move.active();
        trample=Warbear.TRAMPLE.equals(move.clip());
    }

    public boolean done() { return done; }
    public void stop() {
        if (!done && host.isValid() && !host.isDead() && impulses>0)
            host.setVelocity(new Vector(0,host.getVelocity().getY(),0));
        done=true;
    }
    public void step(Predicate<Location> permitted) {
        if (done) return;
        Location at=host.getLocation();
        if (at.getWorld()!=start.getWorld() || !host.isValid() || host.isDead() || !permitted.test(at)) {
            stop();
            return;
        }
        Vector offset=at.toVector().subtract(start.toVector());
        double along=offset.dot(aim);
        if (along<current-.15 || along-current>reach/ticks+.6 || Math.abs(offset.getY())>1.25
                || Math.abs(offset.getX()*aim.getZ()-offset.getZ()*aim.getX())>.6) {
            stop();
            return;
        }
        previous=current;
        current=Math.max(previous,Math.min(reach,along));
        if (trample && impulses>0 && touchingWall(at,permitted)) {
            wall=true;
            stop();
            return;
        }
        if (impulses>=ticks || reach-current<.05 || impulses>0 && current-previous<.05) {
            stop();
            return;
        }
        double distance=Math.min(reach-current,reach/ticks);
        for (int i=1;i<=4;i++) {
            Location sample=at.clone().add(aim.clone().multiply(distance*i/4));
            int x=sample.getBlockX(),z=sample.getBlockZ();
            if (!at.getWorld().isChunkLoaded(x>>4,z>>4) || !at.getWorld().getWorldBorder().isInside(sample)
                    || !permitted.test(sample)) {
                stop();
                return;
            }
            if (!trample && (!sample.getBlock().isPassable() || !sample.clone().add(0,1,0).getBlock().isPassable())) {
                stop();
                return;
            }
            if (!sample.clone().subtract(0,.15,0).getBlock().getType().isSolid()) {
                stop();
                return;
            }
        }
        host.setVelocity(aim.clone().multiply(distance).setY(host.getVelocity().getY()));
        impulses++;
    }

    // Require the physical hull to reach a solid face. Never break a plate on a leash or chunk boundary.
    private boolean touchingWall(Location at,Predicate<Location> permitted) {
        var hull=host.getBoundingBox().shift(aim.clone().multiply(.025));
        for(int x=(int)Math.floor(hull.getMinX());x<=Math.floor(hull.getMaxX());x++)
            for(int z=(int)Math.floor(hull.getMinZ());z<=Math.floor(hull.getMaxZ());z++) {
                if(!at.getWorld().isChunkLoaded(x>>4,z>>4)) continue;
                Location check=new Location(at.getWorld(),x+.5,at.getY(),z+.5);
                if (!permitted.test(check) || !at.getWorld().getWorldBorder().isInside(check)) continue;
                for(int y=at.getBlockY();y<=Math.floor(hull.getMaxY());y++) {
                    var block=at.getWorld().getBlockAt(x,y,z);
                    if (block.getType().isOccluding() && hull.overlaps(block.getBoundingBox())) return true;
                }
            }
        return false;
    }

    public boolean contact(UUID id,Location feet) {
        if (feet.getWorld()!=start.getWorld() || touched.contains(id)) return false;
        Vector d=feet.toVector().subtract(start.toVector());
        double along=d.dot(aim);
        return Math.abs(d.getY())<=1.5 && along>=Math.max(0,previous-.3)
                && along<=Math.min(reach,current+.6)
                && Math.abs(d.getX()*aim.getZ()-d.getZ()*aim.getX())<=width/2 && touched.add(id);
    }
}

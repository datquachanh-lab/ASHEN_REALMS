package com.ashenrealms.rpg.world.valthera;

import java.util.*;
import java.util.function.Predicate;
import org.bukkit.Location;
import org.bukkit.entity.Husk;
import org.bukkit.util.Vector;
import com.ashenrealms.rpg.world.valthera.ValtheraBehaviour.Move;

/** A bounded polyline. Only displacement observed on the next tick can hit. */
public final class HoundDash {
    private final Husk host;
    private final Move move;
    private final Location start;
    private final List<Vector> path=new ArrayList<>();
    private final Set<UUID> touched=new HashSet<>();
    private final boolean tail;
    private Location from,to;
    private int index;
    private boolean done,complete;

    public HoundDash(Husk host,Move move,Vector heading,Location focus,int sign,double speed) {
        this.host=host;
        this.move=move;
        start=host.getLocation();
        from=to=start;
        tail=Warhound.TAIL.equals(move.clip());
        Vector ahead=heading.clone().setY(0).normalize();
        Vector side=new Vector(-ahead.getZ(),0,ahead.getX()).multiply(sign<0?-1:1);
        boolean flank=Warhound.FLANK.equals(move.clip());
        boolean leap=Warhound.JAW.equals(move.clip());
        if (!tail && !flank && !leap) throw new IllegalArgumentException(move.clip());
        double budget=tail?4:move.area().range();
        Vector end=(tail?side:ahead).clone().multiply(budget);
        if (flank) {
            Vector look=focus.getDirection().setY(0);
            if (look.lengthSquared()<.001) look=ahead.clone().multiply(-1);
            end=focus.toVector().subtract(start.toVector()).setY(0).subtract(look.normalize().multiply(1.25));
        }
        int steps=Math.max(2,(int)Math.round(move.active()/speed));
        Vector previous=new Vector();
        for (int i=1;i<=steps;i++) {
            double t=(double)i/steps;
            Vector point=end.clone().multiply(t);
            if (flank) point.add(side.clone().multiply(1.35*Math.sin(Math.PI*t)));
            Vector delta=point.clone().subtract(previous);
            double length=delta.length();
            if (length>budget) point=previous.clone().add(delta.multiply(budget/length));
            previous=point;
            path.add(start.toVector().add(point).setY(start.getY()+(leap?3*t*(1-t):0)));
            budget-=length;
            if (budget<=1e-6) break;
        }
    }
    public boolean done() { return done; }
    public boolean complete() { return complete; }
    public void stop() {
        done=true;
        if (host.isValid()) host.setVelocity(new Vector(0,Math.min(0,host.getVelocity().getY()),0));
    }
    public void step(Predicate<Location> allowed) {
        if (done) return;
        from=to;
        to=host.getLocation();
        if (!host.isValid() || host.isDead() || to.getWorld()!=start.getWorld() || !allowed.test(to)
                || (index>0 && to.toVector().distanceSquared(path.get(index-1))>.36)) {
            stop();
            return;
        }
        if (index==path.size()) {
            complete=true;
            stop();
            return;
        }
        Vector impulse=path.get(index).clone().subtract(to.toVector());
        int samples=Math.max(1,(int)Math.ceil(impulse.length()*6));
        for (int i=1;i<=samples;i++) {
            Location p=to.clone().add(impulse.clone().multiply((double)i/samples));
            var world=p.getWorld();
            if (!allowed.test(p) || !world.getWorldBorder().isInside(p)
                    || !world.isChunkLoaded(p.getBlockX()>>4,p.getBlockZ()>>4)) { stop(); return; }
            Location base=p.clone();
            base.setY(start.getY()-.15);
            if (!base.getBlock().getType().isSolid() || !p.getBlock().isPassable()
                    || !p.clone().add(0,1,0).getBlock().isPassable()
                    || !p.clone().add(0,host.getHeight()-.01,0).getBlock().isPassable()) { stop(); return; }
        }
        host.setVelocity(impulse);
        index++;
    }
    public boolean contact(UUID id,Location feet) {
        if (feet.getWorld()!=start.getWorld() || index==0 || touched.contains(id)
                || (done && !complete) || Math.abs(feet.getY()-start.getY())>1.5) return false;
        if (tail) return complete && feet.distanceSquared(to)<=Math.pow(move.area().range(),2) && touched.add(id);
        Vector relative=feet.toVector().subtract(from.toVector()).setY(0);
        Vector travel=to.toVector().subtract(from.toVector()).setY(0);
        double length=travel.lengthSquared();
        if (length<1e-8) return false;
        double t=Math.clamp(relative.dot(travel)/length,0,1);
        return relative.subtract(travel.multiply(t)).lengthSquared()<=Math.pow(move.area().width()/2,2) && touched.add(id);
    }
}

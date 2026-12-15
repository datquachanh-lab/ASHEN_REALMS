package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.skills.SkillPorts.Blink;
import org.bukkit.*;
import org.bukkit.entity.Player;
import org.bukkit.util.Vector;
import java.util.OptionalDouble;
import java.util.function.Predicate;

public final class PaperBlink {
    public record Destination(Blink check,Location feet) {}
    public interface Terrain {
        OptionalDouble floor(Location vicinity);
        boolean lineClear(Vector path);
        boolean bodyClear(Location feet);
        boolean inside(Location feet);
    }
    static Destination trace(Player p,double range,Predicate<Location> sameArena) {
        Location from=p.getLocation();World world=from.getWorld();
        return trace(from,from.getDirection(),range,new Terrain() {
            public OptionalDouble floor(Location point) {
                if(!world.isChunkLoaded(point.getBlockX()>>4,point.getBlockZ()>>4))return OptionalDouble.empty();
                var hit=world.rayTraceBlocks(point.clone().add(0,1.501,0),new Vector(0,-1,0),3.002,FluidCollisionMode.NEVER,true);
                return hit==null?OptionalDouble.empty():OptionalDouble.of(hit.getHitPosition().getY());
            }
            public boolean lineClear(Vector path) {
                return world.rayTraceBlocks(p.getEyeLocation(),path.clone().normalize(),path.length(),FluidCollisionMode.NEVER,true)==null;
            }
            public boolean bodyClear(Location feet) { return !p.collidesAt(feet); }
            public boolean inside(Location feet) { return world.getWorldBorder().isInside(feet) && sameArena.test(feet); }
        });
    }
    public static Destination trace(Location from,Vector facing,double range,Terrain terrain) {
        Vector direction=facing.clone().setY(0);
        if(direction.lengthSquared()<1e-8)return new Destination(new Blink(false,false,false,0),from);
        Location landing=from.clone().add(direction.normalize().multiply(range));
        var floor=terrain.floor(landing);
        if(floor.isEmpty())return new Destination(new Blink(false,false,false,0),from);
        landing.setY(floor.getAsDouble());Vector path=landing.toVector().subtract(from.toVector());
        boolean los=terrain.lineClear(path);boolean clear=terrain.bodyClear(landing);
        int steps=(int)Math.ceil(path.length()*16);
        for(int i=1;clear && i<steps;i++)clear=terrain.bodyClear(from.clone().add(path.clone().multiply((double)i/steps)));
        return new Destination(new Blink(los,clear,terrain.inside(landing),path.getY()),landing);
    }
}

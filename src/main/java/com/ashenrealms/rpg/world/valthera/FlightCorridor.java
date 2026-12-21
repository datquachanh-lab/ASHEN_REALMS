package com.ashenrealms.rpg.world.valthera;

import java.util.function.Predicate;
import org.bukkit.Location;
import org.bukkit.entity.Husk;
import org.bukkit.util.Vector;

/** Check the whole physical host against loaded terrain and zone policy before applying velocity. */
record FlightCorridor(Husk host,Location origin,Predicate<Location> permitted) {
    boolean clear(Location at){
        var world=origin.getWorld();
        if(!permitted.test(at) || !world.getWorldBorder().isInside(at))return false;
        double half=host.getWidth()/2;
        for(double x:new double[]{-half,half})for(double z:new double[]{-half,half}){
            Location corner=at.clone().add(x,0,z);
            if(!world.isChunkLoaded(corner.getBlockX()>>4,corner.getBlockZ()>>4)
                    || !world.getWorldBorder().isInside(corner) || !permitted.test(corner))return false;
            var support=corner.clone();
            support.setY(origin.getY()-.05);
            if(!support.getBlock().getType().isOccluding())return false;
            for(int y=corner.getBlockY();y<=Math.floor(corner.getY()+host.getHeight()-.001);y++){
                var block=world.getBlockAt(corner.getBlockX(),y,corner.getBlockZ());
                if(!block.isPassable() || block.isLiquid())return false;
            }
        }
        return true;
    }
    boolean segment(Location a,Location b) {
        Vector d=b.toVector().subtract(a.toVector());
        int steps=Math.max(1,(int)Math.ceil(d.length()*5));
        for(int i=0;i<=steps;i++)if(!clear(a.clone().add(d.clone().multiply((double)i/steps))))return false;
        return true;
    }
}

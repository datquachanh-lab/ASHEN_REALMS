package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.TowerPortal;
import org.bukkit.Location;
import org.bukkit.Material;
import org.bukkit.block.data.type.Snow;

/** Keep the Nexus clock intact. Only redirect its roof or the original first spawn. */
final class NexusLanding {
    private NexusLanding() {}
    static final int X=0, Y=100, Z=12;

    static boolean matches(String world,int x,double y,int z,boolean first){
        if(!TowerPortal.HUB.equals(world))return false;
        if(first && x==0 && z==0 && y==Y)return true;
        return (y==141 || first && y==142) && Math.abs((long)x)<10 && Math.abs((long)z)<10 && x*x+z*z<100;
    }

    static boolean clear(int layers,boolean headClear){
        return headClear && (layers==0 || layers==1);
    }

    static Location resolve(Location at,boolean first){
        var world=at.getWorld();
        int x=at.getBlockX(),z=at.getBlockZ();
        if(world==null || !matches(world.getName(),x,at.getY(),z,first))return null;
        if(world.getBlockAt(0,140,0).getType()!=Material.GOLD_BLOCK
                || world.getBlockAt(0,139,0).getType()!=Material.POLISHED_BLACKSTONE_BRICKS
                || (at.getY()>=141 && world.getBlockAt(x,140,z).getType()!=Material.GOLD_BLOCK))return null;
        // One layer of snow has an empty collision shape. Deeper snow is not clear.
        var feet=world.getBlockAt(X,Y,Z);
        int layers=feet.getType().isAir()?0:feet.getBlockData() instanceof Snow snow?snow.getLayers():-1;
        if(world.getBlockAt(X,Y-1,Z).getType()!=Material.STONE_BRICKS
                || !clear(layers,world.getBlockAt(X,Y+1,Z).getType().isAir()))return null;
        return new Location(world,X+.5,Y,Z+.5,0,0);
    }
}

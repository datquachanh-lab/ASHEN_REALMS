package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.TowerPortal;
import org.bukkit.Location;
import org.bukkit.Material;
import org.bukkit.block.data.type.Snow;
import org.bukkit.World;
import org.bukkit.entity.Player;
import java.util.List;
import java.util.function.IntPredicate;

/** Keep the Nexus clock intact. Only redirect its roof or the original first spawn. */
final class NexusLanding {
    private NexusLanding() {}
    static final int X=0, Y=100, Z=12;

    static boolean matches(String world,int x,double y,int z,boolean first){
        if(!TowerPortal.HUB.equals(world))return false;
        if(first && x==X && (z==0 || z==Z) && y==Y)return true;
        return (y==141 || first && y==142) && Math.abs((long)x)<10 && Math.abs((long)z)<10 && x*x+z*z<100;
    }

    static boolean clear(int layers,boolean headClear){
        return headClear && (layers==0 || layers==1);
    }

    private static final int[] PLAZA_X={X,2,-2,4,-4};

    static int chooseColumn(List<Location> others,IntPredicate usable){
        int best=X, fewest=Integer.MAX_VALUE;
        for(int x:PLAZA_X){
            if(!usable.test(x))continue;
            int nearby=0;
            for(var p:others){
                if(Math.abs(p.getY()-Y)<2 && Math.abs(p.getX()-(x+.5))<1.5
                        && Math.abs(p.getZ()-(Z+.5))<1.5)nearby++;
            }
            if(nearby==0)return x;
            if(nearby<fewest){best=x;fewest=nearby;}
        }
        return best;
    }
    private static boolean usable(World world,int x){
        if(!world.isChunkLoaded(x>>4,Z>>4))return false;
        var feet=world.getBlockAt(x,Y,Z);
        int layers=feet.getType().isAir()?0:feet.getBlockData() instanceof Snow snow?snow.getLayers():-1;
        return world.getBlockAt(x,Y-1,Z).getType()==Material.STONE_BRICKS
                && clear(layers,world.getBlockAt(x,Y+1,Z).getType().isAir())
                && world.getWorldBorder().isInside(new Location(world,x+.5,Y,Z+.5));
    }
    static Location resolve(Location at,boolean first,Player arriving){
        var world=at.getWorld();
        int x=at.getBlockX(),z=at.getBlockZ();
        if(world==null || !matches(world.getName(),x,at.getY(),z,first))return null;
        if(world.getBlockAt(0,140,0).getType()!=Material.GOLD_BLOCK
                || world.getBlockAt(0,139,0).getType()!=Material.POLISHED_BLACKSTONE_BRICKS
                || (at.getY()>=141 && world.getBlockAt(x,140,z).getType()!=Material.GOLD_BLOCK))return null;
        if(!usable(world,X))return null;
        var others=world.getPlayers().stream()
                .filter(p->!p.getUniqueId().equals(arriving.getUniqueId()) && !p.isDead())
                .map(Player::getLocation).toList();
        int column=chooseColumn(others,c->c==X || usable(world,c));
        return new Location(world,column+.5,Y,Z+.5,0,0);
    }
}

package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.TowerPortal;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;
import org.bukkit.Bukkit;
import org.bukkit.Chunk;
import org.bukkit.Location;

/** Immutable destination between permission check and arrival. Server thread only. */
record PracticePad(UUID worldId,int x,int y,int z) {
    static PracticePad capture(Location target){
        if(!TrainingGate.validPosition(target,TowerPortal.FLOORS.getFirst()))return null;
        return new PracticePad(target.getWorld().getUID(),target.getBlockX(),target.getBlockY(),target.getBlockZ());
    }

    CompletableFuture<Chunk> load(){
        var world=Bukkit.getWorld(worldId);
        if(world==null || !TowerPortal.FLOORS.getFirst().equals(world.getName()))
            return CompletableFuture.completedFuture(null);
        return world.getChunkAtAsync(x>>4,z>>4,false);
    }

    boolean matches(PracticePad current,UUID loaded,int cx,int cz){
        return equals(current) && worldId.equals(loaded) && (x>>4)==cx && (z>>4)==cz;
    }

    Location landing(PracticePad current,Chunk chunk){
        if(chunk==null || !matches(current,chunk.getWorld().getUID(),chunk.getX(),chunk.getZ()))return null;
        var world=Bukkit.getWorld(worldId);
        if(world==null || chunk.getWorld()!=world)return null;
        var target=new Location(world,x+.5,y,z+.5);
        return TrainingGate.safeLanding(target)?target:null;
    }
}

package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.valthera.Valthera.Tier;
import com.ashenrealms.rpg.world.valthera.ValtheraBehaviour.Move;
import com.ashenrealms.rpg.world.valthera.ValtheraBehaviour.Shape;
import org.bukkit.Bukkit;
import org.bukkit.Location;
import org.bukkit.entity.BlockDisplay;
import org.bukkit.entity.Husk;
import org.bukkit.plugin.Plugin;
import org.bukkit.util.Vector;
import java.util.*;

final class EnemyCues {
    private record Burst(Husk host,List<BlockDisplay> parts,EnemyFrame shape,double yaw,int start) {}
    private final List<Burst> active=new ArrayList<>();
    private final SpellDisplays renderer;
    private final Plugin plugin;
    private boolean warned;

    private final java.util.function.Predicate<org.bukkit.entity.Player> decorations;

    EnemyCues(Plugin plugin,java.util.function.Predicate<org.bukkit.entity.Player> decorations) {
        this.decorations=decorations;
        this.plugin=plugin;
        renderer=new SpellDisplays(plugin);
    }

    void release(Husk host,Location at,Vector aim,Move move,int hit,Tier tier,boolean pillar) {
        try {
            int floor=TowerPortal.FLOORS.indexOf(at.getWorld().getName())+1;
            // Ordinary bolts rotate a Bukkit vector, Guardian attacks project onto the lateral axis.
            double offset=EnemyFrame.offset(move,hit);
            double yaw=Math.atan2(-aim.getX(),aim.getZ())+(tier==Tier.WORLD_GUARDIAN?offset:-offset);
            begin(host,at,EnemyFrame.from(move,hit,tier,floor,pillar),yaw);
        } catch(RuntimeException e) { warn(e); }
    }

    void pillar(Husk host,Location at,double radius) {
        try { begin(host,at,new EnemyFrame(Shape.CIRCLE,radius,360,Tier.WORLD_GUARDIAN,1,true,false),0); }
        catch(RuntimeException e) { warn(e); }
    }

    private void begin(Husk host,Location at,EnemyFrame shape,double yaw) {
        int cap=switch(shape.rank()) {
            case NORMAL,ELITE -> 56;
            case MINI_BOSS -> 88;
            case WORLD_GUARDIAN -> SpellDisplays.LIMIT;
        };
        if(renderer.count()>=cap || !host.isValid() || at.getWorld()!=host.getWorld()
                || !at.getWorld().isChunkLoaded(at.getBlockX()>>4,at.getBlockZ()>>4))return;
        var frame=shape.at(0);
        if(renderer.count()+frame.size()>cap)return;
        var viewers=host.getTrackedBy().stream().filter(p->p.canSee(host) && p.getWorld()==at.getWorld()
                && p.getLocation().distanceSquared(at)<32*32).filter(decorations).toList();
        if(viewers.isEmpty())return;
        var parts=new ArrayList<BlockDisplay>();
        try {
            renderer.spawn(parts,at,frame,yaw,viewers);
            active.add(new Burst(host,parts,shape,yaw,Bukkit.getCurrentTick()));
        } catch(RuntimeException e) { renderer.discard(parts); throw e; }
    }

    void tick(int now) {
        for(var it=active.iterator();it.hasNext();) {
            var b=it.next();
            int age=now-b.start;
            try {
                if(age>=0 && age<6 && b.host.isValid() && !b.host.isDead()
                        && (age%2==0 || SpellDisplays.update(b.parts,b.shape.at((age+1)/6.),b.yaw)))continue;
            } catch(RuntimeException e) { warn(e); }
            it.remove();
            renderer.discard(b.parts);
        }
    }

    void clear() {
        for(var b:active) renderer.discard(b.parts);
        active.clear();
    }

    private void warn(RuntimeException e) {
        if(!warned) {
            warned=true;
            plugin.getLogger().warning("Encounter visual unavailable: "+e.getClass().getSimpleName());
        }
    }
}

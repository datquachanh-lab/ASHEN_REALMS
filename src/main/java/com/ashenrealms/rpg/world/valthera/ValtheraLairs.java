package com.ashenrealms.rpg.world.valthera;

import java.util.*;
import org.bukkit.Location;
import org.bukkit.World;
import org.bukkit.NamespacedKey;
import org.bukkit.persistence.PersistentDataType;
import org.bukkit.plugin.Plugin;
import com.ashenrealms.rpg.world.valthera.Valthera.*;

/** Main thread only. Four independent camps share density and local boss locks with roaming encounters. */
public final class ValtheraLairs {
    public record Viewer(Point point,double y,boolean admitted) {}
    private record Offset(int x,int z){}
    /** One immutable observation per player per pulse. Even a locked spectator occupies space. */
    public record Visitor(Viewer viewer,String territory,java.util.Set<Integer> bound){
        public Visitor { bound=java.util.Set.copyOf(bound); }
        public Viewer forBoss(int floor,String mob){
            if(viewer.admitted() && mob.equals(territory))return viewer;
            return new Viewer(viewer.point(),viewer.y(),false);
        }
    }
    private static final List<Offset> SITES=sites();
    private static List<Offset> sites(){
        var list=new ArrayList<Offset>();
        for(int x=-6;x<=6;x++)for(int z=-6;z<=6;z++)
            if(x*x+z*z<=36)list.add(new Offset(x,z));
        list.sort(Comparator.comparingInt(p->p.x*p.x+p.z*p.z));
        return List.copyOf(list);
    }
    private final Valthera rules;
    private final Plugin plugin;
    public ValtheraLairs(Valthera rules,Plugin plugin){this.rules=rules;this.plugin=plugin;}

    public static boolean admits(Valthera rules,Point site,int y,List<Viewer> viewers) {
        if(rules.protectedArea(site))return false;
        boolean nearby=false;
        for(var v:viewers){
            double distance=v.point.distance(site);
            if(distance<rules.minDistance())return false;
            if(v.admitted && !rules.protectedArea(v.point) && Math.abs(v.y-y)<=12 && distance<=rules.maxDistance())
                nearby=true;
        }
        return nearby;
    }
    public Optional<Location> site(World w,Lair lair,List<Viewer> viewers){
        var domain=rules.territory(lair.center());
        if(domain==null || viewers.stream().noneMatch(v->v.admitted && rules.territory(v.point)==domain
                && v.point.distance(lair.center())<=rules.maxDistance()+6))
            return Optional.empty();
        var shape=rules.clearance(lair.mob());
        for(var offset:SITES){
            var at=new Location(w,lair.x()+offset.x+.5,lair.y(),lair.z()+offset.z+.5);
            if(!ValtheraHost.fits(at,shape))continue;
            // Pick the nearest safe terrain first. A nearby observer must not push the spawn to another tile.
            var local=viewers.stream().map(v->new Viewer(v.point,v.y,v.admitted && rules.territory(v.point)==domain)).toList();
            return admits(rules,new Point(at.getX(),at.getZ()),lair.y(),local)?Optional.of(at):Optional.empty();
        }
        return Optional.empty();
    }
    public Optional<Location> upperSite(World w,UpperHunts forest,Lair lair,List<Viewer> viewers){
        if(!forest.worldName().equals(w.getName()) || !forest.lairs().contains(lair))return Optional.empty();
        var domain=forest.territory(lair.center());
        if(domain==null || viewers.stream().noneMatch(v->v.admitted && forest.territory(v.point)==domain
                && v.point.distance(lair.center())<=rules.maxDistance()+7))return Optional.empty();
        var shape=forest.book().require(w.getName(),lair.mob()).clearance();
        for(var offset:SITES){
            var at=new Location(w,lair.x()+offset.x+.5,lair.y(),lair.z()+offset.z+.5);
            if(!ValtheraHost.fits(at,shape))continue;
            var spot=new Point(at.getX(),at.getZ());
            boolean nearby=false;
            for(var v:viewers){
                double distance=v.point.distance(spot);
                if(distance<rules.minDistance())return Optional.empty();
                if(v.admitted && forest.territory(v.point)==domain && Math.abs(v.y-lair.y())<=12
                        && distance<=rules.maxDistance())nearby=true;
            }
            return nearby?Optional.of(at):Optional.empty();
        }
        return Optional.empty();
    }
    private NamespacedKey key(int sector){
        String zone=sector<0?rules.lairs().get(-sector-1).mob():"region_"+sector;
        return new NamespacedKey(plugin,"m4_mini_"+zone);
    }
    public boolean ready(World world,int sector){
        return ready(world,key(sector));
    }
    public boolean upperReady(World world,UpperHunts roster,Lair lair){
        return roster.worldName().equals(world.getName()) && roster.lairs().contains(lair) && ready(world,new NamespacedKey(plugin,"m4_mini_"+lair.mob()));
    }
    private boolean ready(World world,NamespacedKey key){
        return remaining(world,key)==0;
    }
    public long remaining(World world,int sector,UpperHunts roster){
        if(roster==null)return remaining(world,key(sector));
        if(!roster.worldName().equals(world.getName()))return -1;
        return remaining(world,new NamespacedKey(plugin,"m4_mini_"+roster.lairs().get(-sector-1).mob()));
    }
    private long remaining(World world,NamespacedKey key){
        var pdc=world.getPersistentDataContainer();
        if(!pdc.has(key))return 0;
        if(!pdc.has(key,PersistentDataType.LONG))return -1;
        long start=pdc.get(key,PersistentDataType.LONG);
        long now=world.getGameTime(), wait=rules.miniCooldownTicks();
        if(start<0 || now<start || wait<=0)return -1;
        return elapsed(start,now,wait)?0:wait-(now-start);
    }
    static boolean elapsed(long start,long now,long wait){
        return start>=0 && now>=start && wait>0 && now-start>=wait;
    }
    public void mark(World world,int sector){
        world.getPersistentDataContainer().set(key(sector),PersistentDataType.LONG,world.getGameTime());
    }
    public void markUpper(World world,UpperHunts roster,Lair lair){
        if(!roster.worldName().equals(world.getName()) || !roster.lairs().contains(lair))throw new IllegalArgumentException("Foreign world");
        world.getPersistentDataContainer().set(new NamespacedKey(plugin,"m4_mini_"+lair.mob()),PersistentDataType.LONG,world.getGameTime());
    }
}

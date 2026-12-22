package com.ashenrealms.rpg.listeners;

import org.bukkit.Location;
import org.bukkit.Material;
import org.bukkit.entity.BlockDisplay;
import org.bukkit.entity.Display;
import org.bukkit.entity.Player;
import org.bukkit.plugin.Plugin;
import org.joml.Matrix4f;
import org.joml.Vector3f;

import java.util.*;

/** Only the caster sees the local telegraph. Uses the skill clock, no separate tasks. */
final class SpellDisplays {
    static final int LIMIT=144;
    private final Plugin plugin;
    private final Map<UUID,List<BlockDisplay>> active=new HashMap<>();
    private int count;

    SpellDisplays(Plugin plugin) { this.plugin=plugin; }

    static Matrix4f transform(SpellFrame.Stroke line, double yaw) {
        var a=line.a();
        var b=line.b();
        var dir=new Vector3f((float)(b.x()-a.x()),(float)(b.y()-a.y()),(float)(b.z()-a.z()));
        float length=dir.length(), w=(float)line.width();
        return new Matrix4f().rotateY((float)-yaw)
                .translate((float)a.x(),(float)a.y(),(float)a.z())
                .rotateTowards(dir.normalize(),Math.abs(dir.y)>.99f?new Vector3f(1,0,0):new Vector3f(0,1,0))
                .scale(w,w,length).translate(-.5f,-.5f,0);
    }

    private static Material material(SpellFrame.Hue hue) {
        return switch(hue) {
            case LIGHT -> Material.WHITE_CONCRETE;
            case GOLD -> Material.YELLOW_CONCRETE;
            case FIRE -> Material.ORANGE_CONCRETE;
            case MINT -> Material.EMERALD_BLOCK;
            case ICE -> Material.LIGHT_BLUE_CONCRETE;
            case VOID -> Material.PURPLE_CONCRETE;
            case ROSE -> Material.MAGENTA_CONCRETE;
            case COPPER -> Material.CUT_COPPER;
            case EMBER -> Material.RED_CONCRETE;
        };
    }

    void begin(Player p,Location origin,String id,double yaw) {
        UUID key=p.getUniqueId();
        var frame=SpellFrame.of(id,0);
        if(frame.isEmpty() || count+frame.size()>LIMIT) return;
        var parts=new ArrayList<BlockDisplay>();
        active.put(key,parts);
        spawn(parts,origin,frame,yaw,List.of(p));
    }

    void spawn(List<BlockDisplay> parts,Location origin,List<SpellFrame.Stroke> frame,double yaw,List<Player> viewers) {
        Location base=origin.clone();
        base.setYaw(0);
        base.setPitch(0);
        for(var line:frame) {
            BlockDisplay part=base.getWorld().spawn(base,BlockDisplay.class,d -> {
                d.setVisibleByDefault(false);
                d.setPersistent(false);
                d.setGravity(false);
                d.setInvulnerable(true);
                d.setSilent(true);
                d.setShadowRadius(0);
                d.setBrightness(new Display.Brightness(15,15));
                d.setBlock(material(line.hue()).createBlockData());
                d.setTransformationMatrix(transform(line,yaw));
            });
            parts.add(part);
            count++;
            for(Player viewer:viewers) viewer.showEntity(plugin,part);
        }
    }

    void advance(UUID key,String id,double yaw,int age,int duration) {
        var parts=active.get(key);
        if(parts==null || age%2==0) return;
        var frame=SpellFrame.of(id,Math.min(1,(age+1.)/duration));
        if(!update(parts,frame,yaw)) end(key);
    }

    static boolean update(List<BlockDisplay> parts,List<SpellFrame.Stroke> frame,double yaw) {
        for(int i=0;i<parts.size();i++) {
            var part=parts.get(i);
            if(!part.isValid()) return false;
            part.setInterpolationDuration(2);
            part.setTransformationMatrix(transform(frame.get(i),yaw));
            part.setInterpolationDelay(0);
        }
        return true;
    }

    void end(UUID key) {
        var parts=active.remove(key);
        if(parts==null) return;
        discard(parts);
    }

    int count() { return count; }
    void discard(List<BlockDisplay> parts) {
        count-=parts.size();
        parts.forEach(BlockDisplay::remove);
    }

    void clear() { for(var key:List.copyOf(active.keySet())) end(key); }
}

package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.world.TowerPortal;
import org.bukkit.Location;
import org.bukkit.Material;

import java.util.HashMap;
import java.util.Map;

/** Main thread only. A request never captures the Player or World across the database read. */
final class TrainingGate {
    private static final long TIMEOUT = 5_000_000_000L;
    record Request(Life life, long generation, long started, TowerPortal.Arch origin) {}
    private final Map<Life, Request> pending = new HashMap<>();
    private final Map<Life, Request> loading = new HashMap<>();

    Request begin(Life life, long generation, long now) {
        return begin(life,generation,now,null);
    }

    Request begin(Life life,long generation,long now,TowerPortal.Arch origin) {
        if (life == null || generation <= 0) return null;
        Request prior = pending.get(life);
        if (prior != null && now - prior.started() < TIMEOUT) return null;
        loading.remove(life);
        Request next = new Request(life, generation, now, origin);
        pending.put(life, next);
        return next;
    }

    void moved(Life life,String world,int x,int y,int z){
        var ticket=pending.get(life);
        if(ticket!=null && ticket.origin()!=null && !ticket.origin().inside(world,x,y,z))retire(life);
    }

    boolean beginLoad(Request ticket,long now,boolean allowed){
        return ticket!=null && ticket.origin()!=null && startLoad(ticket,now,allowed);
    }

    boolean beginPracticeLoad(Request ticket,long now,boolean allowed){
        return ticket!=null && (ticket.origin()==null || TowerPortal.entrance(1).equals(ticket.origin()))
                && startLoad(ticket,now,allowed);
    }

    private boolean startLoad(Request ticket,long now,boolean allowed){
        if(pending.get(ticket.life())!=ticket
                || loading.containsKey(ticket.life()))return false;
        if(!allowed || now-ticket.started()<0 || now-ticket.started()>=TIMEOUT){
            retire(ticket.life());
            return false;
        }
        loading.put(ticket.life(),ticket);
        return true;
    }

    boolean finishLoad(Request ticket,long now){
        return ticket!=null && loading.get(ticket.life())==ticket && finish(ticket,now);
    }

    boolean finish(Request request, long now) {
        if (request == null || pending.get(request.life()) != request) return false;
        retire(request.life());
        return now - request.started() >= 0 && now - request.started() < TIMEOUT;
    }

    void retire(Life life) { pending.remove(life); loading.remove(life); }

    Request expire(Life life,long now){
        Request request=pending.get(life);
        if(request==null || now-request.started()<TIMEOUT)return null;
        retire(life);
        return request;
    }

    boolean waiting(){return !pending.isEmpty();}
    boolean owns(Request request){return request!=null && pending.get(request.life())==request;}

    static boolean safeLanding(Location target) {
        return safeLanding(target,Material.LODESTONE);
    }

    static boolean safeLanding(Location target,Material marker) {
        return safeLanding(target,marker,"floor_01_valthera");
    }

    static boolean safeLanding(Location target,Material marker,String expected) {
        if(!validPosition(target,expected))return false;
        var world=target.getWorld();
        int x=target.getBlockX(),y=target.getBlockY(),z=target.getBlockZ();
        if(!world.isChunkLoaded(x >> 4, z >> 4)
                || world.getBlockAt(x, y - 1, z).getType()!=marker
                || world.getBlockAt(x, y + 1, z).getType()!=Material.AIR)return false;
        var feet=world.getBlockAt(x,y,z);
        if(feet.getType()==Material.AIR)return true;
        return feet.getType()==Material.SNOW
                && feet.getBlockData() instanceof org.bukkit.block.data.type.Snow snow
                && clearHomeSnow(expected,x,y,z,marker,snow.getLayers());
    }

    // Only Nexus HOME has a verified snow-covered return pad. Keep other markers strict.
    static boolean clearHomeSnow(String world,int x,int y,int z,Material marker,int layers){
        var home=TowerPortal.HOME;
        return marker==Material.GOLD_BLOCK && home.world().equals(world)
                && x==home.x() && y==home.y() && z==home.z() && layers==1;
    }

    static boolean validPosition(Location target,String expected){
        if (target == null || !target.isWorldLoaded()) return false;
        var world = target.getWorld();
        int x = target.getBlockX(), y = target.getBlockY(), z = target.getBlockZ();
        if (world == null || !world.getName().equals(expected)
                || target.getX() != x + 0.5 || target.getZ() != z + 0.5 || target.getY() != y
                || y <= world.getMinHeight() || y >= world.getMaxHeight() - 1
                || !world.getWorldBorder().isInside(target)) return false;
        return true;
    }
}

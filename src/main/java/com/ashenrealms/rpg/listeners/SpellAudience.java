package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.skills.SkillPorts.Life;
import java.util.*;

/** A viewer is captured at cast start. Never attach a new session to a trail in flight. */
final class SpellAudience {
    static final int MAX_OTHER_CASTS=2;
    static final double RADIUS=16;
    record Ticket(Life caster, Life viewer, UUID encounter) {
        boolean valid(Life from, Life to, UUID link, double distanceSquared, boolean visible) {
            return visible && distanceSquared>=0 && distanceSquared<=RADIUS*RADIUS
                    && caster!=null && viewer!=null && !caster.id().equals(viewer.id())
                    && caster.world().equals(viewer.world())
                    && caster.equals(from) && viewer.equals(to)
                    && encounter!=null && encounter.equals(link);
        }
    }

    private final Map<UUID,Map<UUID,Ticket>> byCaster=new HashMap<>();
    private final Map<UUID,Integer> showing=new HashMap<>();

    boolean add(Ticket ticket,double distanceSquared,boolean visible) {
        if(!ticket.valid(ticket.caster,ticket.viewer,ticket.encounter,distanceSquared,visible))return false;
        UUID viewer=ticket.viewer.id();
        int count=showing.getOrDefault(viewer,0);
        if(count>=MAX_OTHER_CASTS)return false;
        var group=byCaster.computeIfAbsent(ticket.caster.id(),id->new HashMap<>());
        if(group.putIfAbsent(viewer,ticket)!=null)return false;
        showing.put(viewer,count+1);
        return true;
    }

    private void release(UUID viewer) {
        showing.compute(viewer,(id,count)->count==1?null:count-1);
    }

    void prune(UUID caster,java.util.function.Predicate<Ticket> keep,java.util.function.Consumer<Ticket> revoke) {
        var group=byCaster.get(caster);
        if(group==null)return;
        for(var it=group.values().iterator();it.hasNext();) {
            var ticket=it.next();
            if(keep.test(ticket))continue;
            it.remove();
            release(ticket.viewer.id());
            revoke.accept(ticket);
        }
        if(group.isEmpty())byCaster.remove(caster);
    }

    void end(UUID caster) {
        var group=byCaster.remove(caster);
        if(group!=null)group.keySet().forEach(this::release);
    }
    void clear() { byCaster.clear(); showing.clear(); }
}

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

    private final Map<UUID,Set<Ticket>> byCaster=new HashMap<>();

    boolean add(Ticket ticket,double distanceSquared,boolean visible) {
        if(!ticket.valid(ticket.caster,ticket.viewer,ticket.encounter,distanceSquared,visible))return false;
        int showing=0;
        for(var group:byCaster.values())for(var other:group) {
            if(!other.viewer.id().equals(ticket.viewer.id()))continue;
            if(other.caster.id().equals(ticket.caster.id()) || ++showing>=MAX_OTHER_CASTS)return false;
        }
        return byCaster.computeIfAbsent(ticket.caster.id(),id->new HashSet<>()).add(ticket);
    }

    void prune(UUID caster,java.util.function.Predicate<Ticket> keep,java.util.function.Consumer<Ticket> revoke) {
        var group=byCaster.get(caster);
        if(group==null)return;
        for(var it=group.iterator();it.hasNext();) {
            var ticket=it.next();
            if(keep.test(ticket))continue;
            it.remove();
            revoke.accept(ticket);
        }
        if(group.isEmpty())byCaster.remove(caster);
    }

    void end(UUID caster) { byCaster.remove(caster); }
    void clear() { byCaster.clear(); }
}

package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;

/** Worker threads can capture an immutable life and enqueue. Only the owner thread opens or retires one. */
final class SkillLives {
    final Map<UUID,Life> current=new ConcurrentHashMap<>();
    private long generation;
    // Owner-thread only. A connection load may span worlds. Ordinary skill callbacks never do.
    private final Map<UUID,Life> opening=new HashMap<>();

    Life startLoad(Life life) {
        if (!valid(life)) return null;
        opening.put(life.id(),life);
        return life;
    }

    Life loadTarget(Life ticket) {
        if (ticket==null || opening.get(ticket.id())!=ticket) return null;
        Life live=current.get(ticket.id());
        return live!=null && ticket.session().equals(live.session()) ? live : null;
    }

    boolean loading(Life live) {
        return valid(live) && loadTarget(opening.get(live.id()))==live;
    }

    boolean finishLoad(Life ticket,Life live) {
        return live!=null && loadTarget(ticket)==live && opening.remove(live.id(),ticket);
    }

    static boolean canPublish(boolean loading, boolean custodyPending, boolean active, boolean alive) {
        return !loading && !custodyPending && active && alive;
    }
    Life begin(SessionKey key,UUID world) {
        Life ticket=opening.get(key.uuid());
        if (ticket!=null && !key.equals(ticket.session())) opening.remove(key.uuid());
        Life life=new Life(key,++generation,world);
        current.put(key.uuid(),life);return life;
    }
    boolean valid(Life captured) { return captured!=null && captured.equals(current.get(captured.id())); }
    void post(CombatMailbox mailbox,Life captured,Runnable work) {
        if(captured!=null) mailbox.post(()->{if(valid(captured))work.run();});
    }
    void retire(Life life) { retire(life,false); }
    void retire(Life life,boolean worldChange) {
        if (current.remove(life.id(),life) && !worldChange) opening.remove(life.id());
    }
}

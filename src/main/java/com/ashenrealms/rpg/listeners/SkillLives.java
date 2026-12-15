package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;

/** Worker threads can capture an immutable life and enqueue. Only the owner thread opens or retires one. */
final class SkillLives {
    final Map<UUID,Life> current=new ConcurrentHashMap<>();
    private long generation;
    Life begin(SessionKey key,UUID world) {
        Life life=new Life(key,++generation,world);
        current.put(key.uuid(),life);return life;
    }
    boolean valid(Life captured) { return captured!=null && captured.equals(current.get(captured.id())); }
    void post(CombatMailbox mailbox,Life captured,Runnable work) {
        if(captured!=null) mailbox.post(()->{if(valid(captured))work.run();});
    }
    void retire(Life life) { current.remove(life.id(),life); }
}

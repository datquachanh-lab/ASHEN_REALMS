package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.CombatLife;
import com.ashenrealms.rpg.combat.SessionKey;
import java.util.HashMap;
import java.util.Map;
import java.util.function.Consumer;

/** Main thread only. Never call setHealth(0) inside Paper's native hurtServer stack. */
final class DeathDelivery {
    private final CombatLife life;
    private final Consumer<Runnable> nextTick;
    private final Map<SessionKey,Long> pending = new HashMap<>();
    private int depth;

    DeathDelivery(CombatLife life, Consumer<Runnable> nextTick) {
        this.life = life;
        this.nextTick = nextTick;
    }

    void inDamage(Runnable hit) {
        depth++;
        try { hit.run(); } finally { depth--; }
    }

    // The Paper death listener now owns confirmation of the captured equipment.
    void observed(SessionKey key) { pending.remove(key); }

    void submit(SessionKey key, Runnable deliver, Runnable discard) {
        long id = life.deathId(key);
        if (id == 0 || life.alive(key) || pending.putIfAbsent(key,id) != null) return;
        Runnable finish = () -> {
            if (!pending.remove(key,id)) return;
            try {
                if (life.deathId(key) == id && !life.alive(key)) deliver.run();
            } finally {
                discard.run();
            }
        };
        if (depth == 0) finish.run();
        else try { nextTick.accept(finish); }
        catch (RuntimeException failure) {
            pending.remove(key,id);
            throw failure;
        }
    }
}

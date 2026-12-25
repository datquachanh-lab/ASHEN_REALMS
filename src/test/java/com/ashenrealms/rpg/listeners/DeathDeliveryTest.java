package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.character.SessionRegistry;
import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.resources.*;
import java.util.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class DeathDeliveryTest {
    final SessionRegistry sessions = new SessionRegistry();
    final SessionKey key = sessions.beginSession(UUID.randomUUID());
    final CombatLife life = new CombatLife(sessions,
            new ResourceManager(ResourceMaxChangePolicy.CLAMP_CURRENT), CombatClock.system());
    final List<Runnable> queue = new ArrayList<>();
    final DeathDelivery gate = new DeathDelivery(life,queue::add);
    int deaths, discarded;
    DeathDeliveryTest() { assertTrue(life.enter(key)); }
    void submit() { gate.submit(key, () -> deaths++, () -> discarded++); }

    @Test void nestedHitSettledBeforeDispatchAndReplay() {
        gate.inDamage(() -> gate.inDamage(() -> {
            long id = life.claim(key);
            assertTrue(id > 0);
            submit();
            assertEquals(0, life.claim(key));
            submit();
            life.settle(key,id,true);
        }));
        assertEquals(0,deaths);
        assertEquals(0,discarded);
        assertEquals(1,queue.size());
        queue.getFirst().run();
        queue.getFirst().run();
        assertEquals(1,deaths);
        assertEquals(1,discarded);
    }

    @Test void interveningNativeDeathOwnsSnapshot() {
        life.claim(key);
        gate.inDamage(this::submit);
        gate.observed(key);
        queue.getFirst().run();
        assertEquals(0,deaths);
        assertEquals(0,discarded);
    }

    @Test void neverKillReconnectedPlayer() {
        life.claim(key);
        gate.inDamage(this::submit);
        life.quit(key);
        var next = sessions.beginSession(key.uuid());
        assertTrue(life.enter(next));
        queue.getFirst().run();
        assertTrue(life.alive(next));
        assertEquals(0,deaths);
        assertEquals(1,discarded);
    }

    @Test void scriptedOutsideNativeDamageStillImmediateAfterException() {
        assertThrows(IllegalStateException.class, () -> gate.inDamage(() -> { throw new IllegalStateException(); }));
        life.claim(key);
        submit();
        assertEquals(1,deaths);
        assertEquals(1,discarded);
        assertTrue(queue.isEmpty());
    }
}

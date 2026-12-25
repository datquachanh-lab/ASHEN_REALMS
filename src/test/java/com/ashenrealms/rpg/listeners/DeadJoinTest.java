package com.ashenrealms.rpg.listeners;

import java.util.concurrent.atomic.AtomicBoolean;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import static com.ashenrealms.rpg.listeners.PlayerConnectionListener.prepareBody;

class DeadJoinTest {
    @Test void savedDeathOnlyRespawnsOnce() {
        var dead = new AtomicBoolean(true);
        assertTrue(prepareBody(true,true,()->true,dead::get,()->assertTrue(dead.getAndSet(false))));
        assertTrue(prepareBody(true,true,()->true,dead::get,()->fail("second respawn")));
    }

    @Test void liveJoinDoesNotRespawn() {
        assertTrue(prepareBody(false,true,()->true,()->false,()->fail()));
    }

    @Test void noResurrectionOfNewDeathOrUnmanagedPlayer() {
        assertFalse(prepareBody(false,true,()->true,()->true,()->fail()));
        assertFalse(prepareBody(true,false,()->true,()->true,()->fail()));
    }

    @Test void rejectStaleTicketBeforeAndAfterRespawn() {
        assertFalse(prepareBody(true,true,()->false,()->true,()->fail()));
        var active = new AtomicBoolean(true);
        var dead = new AtomicBoolean(true);
        assertFalse(prepareBody(true,true,active::get,dead::get,()->{
            dead.set(false);
            active.set(false);
        }));
    }

    @Test void rejectUnfinishedRespawn() {
        assertFalse(prepareBody(true,true,()->true,()->true,()->{}));
    }
}

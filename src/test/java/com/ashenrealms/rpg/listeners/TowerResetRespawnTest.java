package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.SessionKey;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicBoolean;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class TowerResetRespawnTest {
    final TowerResetRespawn<Object,String> gate=new TowerResetRespawn<>();
    final Object player=new Object();
    final SessionKey key=new SessionKey(UUID.randomUUID(),1);
    final AtomicBoolean current=new AtomicBoolean(true),dead=new AtomicBoolean(true);

    @Test void onlyMatchingSynchronousEventMayConsumeTheLanding(){
        assertTrue(gate.run(key,player,"home",current::get,dead::get,()->{
            assertNull(gate.claim(new SessionKey(key.uuid(),2),player));
            assertNull(gate.claim(key,new Object()));
            assertFalse(gate.run(key,player,"nested",current::get,dead::get,()->fail(),()->true));
            assertEquals("home",gate.claim(key,player));
            assertNull(gate.claim(key,player));
            dead.set(false);
        },()->true));
        assertNull(gate.claim(key,player));
    }
    @Test void missingPadOrStaleSessionCannotStart(){
        assertFalse(gate.run(key,player,null,current::get,dead::get,()->fail(),()->true));
        current.set(false);
        assertFalse(gate.run(key,player,"home",current::get,dead::get,()->fail(),()->true));
    }
    @Test void noAdmissionWithoutEventOrWithChangedDestination(){
        assertFalse(gate.run(key,player,"home",current::get,dead::get,()->dead.set(false),()->true));
        dead.set(true);
        assertFalse(gate.run(key,player,"home",current::get,dead::get,()->{
            assertEquals("home",gate.claim(key,player));
            dead.set(false);
        },()->false));
    }
    @Test void invalidateDuringRespawn(){
        assertFalse(gate.run(key,player,"home",current::get,dead::get,()->{
            current.set(false);
            assertNull(gate.claim(key,player));
            dead.set(false);
        },()->true));
        current.set(true);
        assertNull(gate.claim(key,player));
    }
    @Test void exceptionDoesNotLeaveARequest(){
        assertThrows(IllegalStateException.class,()->gate.run(key,player,"home",current::get,dead::get,
                ()->{throw new IllegalStateException();},()->true));
        assertNull(gate.claim(key,player));
    }
}

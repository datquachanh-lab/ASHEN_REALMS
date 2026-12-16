package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.items.*;
import com.ashenrealms.rpg.resources.*;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import static com.ashenrealms.rpg.listeners.PlayerConnectionListener.*;

class UnarmedDeadJoinTest {
    private final UUID id=UUID.randomUUID();
    private final EquipmentLoadout empty=EquipmentLoadout.empty(id);
    @org.junit.jupiter.api.io.TempDir java.nio.file.Path dir;

    @Test void liveAndUnassignedStillUsePlainAdmission() {
        assertFalse(needsAdmission(false,true,empty));
        assertFalse(needsAdmission(false,false,empty));
        assertFalse(needsAdmission(true,false,empty));
    }

    @org.junit.jupiter.params.ParameterizedTest
    @org.junit.jupiter.params.provider.ValueSource(ints={0,82})
    void savedBodyIsPreparedOnceBehindResourceFence(int hp) throws Exception {
        try(var f=new com.ashenrealms.rpg.database.DeadJoinFixture(dir,hp)){
        var resources=f.resources;
        var id=f.id;
        resources.openingSession(id,14);
        assertFalse(PaperWeapons.needsCustody(empty));
        assertTrue(needsAdmission(true,true,empty));
        var gate=resources.beginCustody(id,1,14);
        assertTrue(resources.finishOpening(id,14));
        var dead=new AtomicBoolean(true);
        var calls=new AtomicInteger();
        for(int i=0;i<2;i++)assertTrue(prepareBody(true,true,()->resources.currentCustody(gate),dead::get,()->{
            assertTrue(resources.isCustodyPending(id));
            assertFalse(resources.hasActiveEntry(id));
            calls.incrementAndGet();
            dead.set(false);
        }));
        assertEquals(1,calls.get());
        assertTrue(resources.currentCustody(gate));
        assertFalse(resources.hasActiveEntry(id));
        var raw=f.read(gate);
        assertEquals(hp,raw.stored().currentHp());
        assertFalse(resources.completeCustody(raw,15,f.stats));
        assertTrue(resources.completeCustody(raw,14,f.stats));
        assertEquals(hp,resources.getCurrent(id,ResourceType.HP));
        assertFalse(resources.completeCustody(raw,14,f.stats));
        }
    }

    @Test void epochReplacementDuringRespawnCannotAdmitOldBody() throws Exception {
        try(var f=new com.ashenrealms.rpg.database.DeadJoinFixture(dir,82)){
        var resources=f.resources;
        var id=f.id;
        var gate=resources.beginCustody(id,1,14);
        var dead=new AtomicBoolean(true);
        assertFalse(prepareBody(true,true,()->resources.currentCustody(gate),dead::get,()->{
            dead.set(false);
            resources.unloadAndSaveAsync(id).join();
            resources.beginCustody(id,1,15);
        }));
        assertFalse(resources.currentCustody(gate));
        assertFalse(resources.hasActiveEntry(id));
        }
    }

    @Test void unmanagedDestinationAndLateDeathDoNotForceRespawn() {
        assertFalse(prepareBody(true,false,()->true,()->true,()->fail()));
        assertFalse(prepareBody(false,true,()->true,()->true,()->fail()));
    }
}

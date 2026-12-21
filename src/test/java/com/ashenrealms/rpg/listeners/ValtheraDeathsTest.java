package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import java.util.UUID;
import org.junit.jupiter.api.*;
import static com.ashenrealms.rpg.listeners.ValtheraDeaths.*;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraDeathsTest {
    final UUID world=UUID.randomUUID(), owner=UUID.randomUUID(), id=UUID.randomUUID();
    final Source source=new Source(new Life(new SessionKey(owner,7),3,world),1,5);
    final ValtheraDeaths gate=new ValtheraDeaths();

    @BeforeEach void track() { gate.add(new Encounter(id,world,"valthera_ash_boar",4)); }

    @Test void exactDeathOnlyOnce() {
        assertTrue(gate.begin(id,world,source));
        assertFalse(gate.begin(id,world,source));
        gate.observe(id,()->false);
        var kill=gate.finish(id,world,true,source).orElseThrow();
        assertEquals(id,kill.encounter());
        assertEquals(owner,kill.owner());
        assertEquals(1,kill.generation());
        assertEquals(5,kill.playerLevel());
        assertEquals(4,kill.level());
        assertFalse(gate.begin(id,world,source));
        assertTrue(gate.finish(id,world,true,source).isEmpty());
    }
    @Test void cancellationAfterListenerAndRescueAllowLaterKill() {
        assertTrue(gate.begin(id,world,source));
        boolean[] cancel={false};
        gate.observe(id,()->cancel[0]);
        cancel[0]=true;
        assertTrue(gate.finish(id,world,false,source).isEmpty());
        assertTrue(gate.begin(id,world,source));
        gate.observe(id,()->false);
        assertTrue(gate.finish(id,world,true,source).isPresent());
    }
    @Test void finalCancellationWinsEvenWithDeadFlag() {
        gate.begin(id,world,source);
        gate.observe(id,()->true);
        assertTrue(gate.finish(id,world,true,source).isEmpty());
    }
    @Test void ignoresUntrackedCrossWorldAndStaleEvents() {
        assertFalse(gate.begin(UUID.randomUUID(),world,source));
        assertFalse(gate.begin(id,UUID.randomUUID(),source));
        assertFalse(gate.begin(id,world,new Source(source.life(),0,1)));
        gate.observe(id,()->false);
        assertTrue(gate.begin(id,world,source));
        gate.observe(UUID.randomUUID(),()->false);
        assertTrue(gate.finish(id,world,true,source).isEmpty());
    }
    @Test void duplicateEventFailsClosed() {
        gate.begin(id,world,source);
        gate.observe(id,()->false);
        gate.observe(id,()->false);
        assertTrue(gate.finish(id,world,true,source).isEmpty());
    }
    @Test void lifeOrGenerationChangedDuringCallback() {
        for (Source current : new Source[]{null,new Source(source.life(),2,5),
                new Source(new Life(new SessionKey(owner,8),3,world),1,5),
                new Source(new Life(new SessionKey(owner,7),4,world),1,5)}) {
            var target=UUID.randomUUID();
            gate.add(new Encounter(target,world,"valthera_ashen_wolf",5));
            assertTrue(gate.begin(target,world,source));
            gate.observe(target,()->false);
            assertTrue(gate.finish(target,world,true,current).isEmpty());
        }
    }
    @Test void retiringOneMobDoesNotStealAnotherKill() {
        UUID other=UUID.randomUUID();
        gate.add(new Encounter(other,world,"valthera_ashen_wolf",3));
        gate.begin(id,world,source);
        gate.begin(other,world,source);
        gate.observe(other,()->false);
        gate.retire(id);
        assertTrue(gate.finish(id,world,true,source).isEmpty());
        assertEquals(other,gate.finish(other,world,true,source).orElseThrow().encounter());
    }
}

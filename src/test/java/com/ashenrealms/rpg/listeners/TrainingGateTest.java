package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import org.junit.jupiter.api.Test;
import java.util.UUID;
import static org.junit.jupiter.api.Assertions.*;

class TrainingGateTest {
    private final TrainingGate gate = new TrainingGate();
    private final Life life = new Life(new SessionKey(UUID.randomUUID(), 1), 1, UUID.randomUUID());

    @Test void singleRequestNoDuplicateOrStaleCompletion() {
        assertNull(gate.begin(life, 0, 0));
        var a = gate.begin(life, 1, 0);
        assertNull(gate.begin(life, 1, 1));
        var b = gate.begin(life, 1, 5_000_000_000L);
        assertNotNull(b);
        assertFalse(gate.finish(a, 5_000_000_001L));
        assertTrue(gate.finish(b, 5_000_000_002L));
        assertFalse(gate.finish(b, 5_000_000_003L));
    }

    @Test void timeoutAndRetirementRevokeTicketsEvenWithSameTimestamp() {
        assertFalse(gate.finish(gate.begin(life, 1, 0), 5_000_000_000L));
        var old = gate.begin(life, 1, 6_000_000_000L);
        gate.retire(life);
        var next = gate.begin(life, 1, 6_000_000_000L);
        assertFalse(gate.finish(old, 6_000_000_001L));
        assertTrue(gate.finish(next, 6_000_000_001L));
    }

    @Test void oldLifeCannotRetireNewSession() {
        var next = new Life(new SessionKey(life.id(), 2), 2, life.world());
        var a = gate.begin(life, 1, 10);
        var b = gate.begin(next, 2, 10);
        gate.retire(life);
        assertFalse(gate.finish(a, 11));
        assertTrue(gate.finish(b, 11));
    }
}

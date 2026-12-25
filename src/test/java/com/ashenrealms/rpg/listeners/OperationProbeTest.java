package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.SessionKey;
import java.util.UUID;
import static org.junit.jupiter.api.Assertions.*;

/** Paper-independent input to the actual main-thread gate. No Bukkit dispatch simulated. */
public final class OperationProbeTest {
    private final Object paper = new Object();
    private final DeathOperation op;

    public OperationProbeTest(SessionKey key, UUID world, boolean routed) {
        op = new DeathOperation(key,1,world,routed,false);
    }
    public UUID token() { return op.token; }
    public void arrive() { assertTrue(op.observe(paper)); }
    public void nested() {
        Object second = new Object();
        assertFalse(op.observe(second));
        assertFalse(op.confirm(second));
    }
    public void confirm() { assertTrue(op.confirm(paper)); }
    public void duplicate() {
        assertFalse(op.observe(paper));
        assertFalse(op.confirm(paper));
    }
    public void respawn() { assertTrue(op.respawn()); assertFalse(op.respawn()); }
    public void end() { op.retire(); assertFalse(op.matches(op.key,1,op.world)); }
    public void stale() {
        assertFalse(op.matches(op.key,2,op.world));
        assertFalse(op.matches(new SessionKey(op.key.uuid(),op.key.sessionEpoch()+1),1,op.world));
        assertFalse(op.matches(op.key,1,UUID.randomUUID()));
    }
}

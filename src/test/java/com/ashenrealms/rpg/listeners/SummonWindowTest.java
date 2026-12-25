package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.combat.CombatTarget.NonPlayerTarget;
import org.junit.jupiter.api.Test;
import java.util.UUID;
import static org.junit.jupiter.api.Assertions.*;

final class SummonWindowTest {
    final SummonWindow window=new SummonWindow();
    final NonPlayerTarget mob=new NonPlayerTarget(UUID.randomUUID(),"world",1,TargetKind.MOB);
    int rewards;
    boolean cancelled;
    void arm() { window.arm(mob,100,()->rewards++); }
    boolean release(int tick) { return window.release(mob,tick,()->cancelled); }

    @Test void firstCasterOnlyAfterFinalCancellation() {
        arm();
        window.arm(mob,101,()->fail("second caster"));
        for(int tick=101;tick<120;tick++) window.finish(tick,t->true);
        assertTrue(release(120));
        assertFalse(release(120));
        assertEquals(0,rewards);
        cancelled=true;
        window.finish(120,t->false);
        window.finish(121,t->false);
        assertEquals(1,rewards);
    }
    @Test void preCancelledOrOverriddenEventsNeverReward() {
        arm();
        cancelled=true;
        assertFalse(release(102));
        cancelled=false;
        assertFalse(release(103));
        arm();
        assertTrue(release(104));
        window.finish(104,t->true);
        assertEquals(0,rewards);
    }
    @Test void interruptedWarmupAndDeadlineRetireClaims() {
        arm();
        window.finish(101,t->false);
        assertFalse(release(102));
        arm();
        assertFalse(release(121));
    }
    @Test void retirementAndGenerationFence() {
        arm();
        assertFalse(window.release(new NonPlayerTarget(mob.id(),mob.worldId(),2,TargetKind.MOB),101,()->false));
        window.retire(mob);
        assertFalse(release(101));
    }
    @Test void closeAndDelayedTickCannotCredit() {
        arm();
        assertTrue(release(102));
        cancelled=true;
        window.finish(103,t->true);
        cancelled=false;
        arm();
        assertTrue(release(104));
        window.clear();
        cancelled=true;
        window.finish(104,t->true);
        assertEquals(0,rewards);
    }
}

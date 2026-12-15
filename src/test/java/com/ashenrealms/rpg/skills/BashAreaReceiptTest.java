package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.combat.*;
import java.util.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

final class BashAreaReceiptTest extends PaperBridgeHarness {
    private final List<Runnable> callbacks=new ArrayList<>();
    private final List<UUID> targets=new ArrayList<>();
    @Override public void watchBash(CombatTarget.NonPlayerTarget target,Runnable confirm) {
        targets.add(target.id());
        callbacks.add(confirm);
    }

    private void hitPair() {
        var a=spawn(new UUID(0,1),1,TargetKind.MOB,500,200);
        var b=spawn(new UUID(0,2),1,TargetKind.MOB,500,200);
        aim(a,b);
        var cast=cast(caster,"shield_bash");
        assertEquals(2,events.size());
        assertEquals(2,callbacks.size());
        assertEquals(Set.of(a.id(),b.id()),new HashSet<>(targets));
        assertEquals(targets,events.stream().map(HitReport::targetId).toList());
        for(var hit:events) {
            assertEquals(cast.id(),hit.castId());
            assertEquals(35,hit.appliedPoise());
            assertTrue(hit.landed());
            assertFalse(hit.castInterrupted());
        }
        assertEquals(0,stacks());
    }
    private int stacks() {
        return skills.casts().executor().peekBuffView(caster,time.monotonicNanos()).resolveStacks();
    }
    @Test void firstTargetInterruptSurvivesOrdinarySecondHit() {
        hitPair();
        callbacks.getFirst().run();
        assertEquals(1,stacks(),"first target receipt was lost");
        callbacks.getFirst().run();
        assertEquals(1,stacks());
    }
    @Test void secondTargetInterruptSurvivesOrdinaryFirstHit() {
        hitPair();
        callbacks.getLast().run();
        assertEquals(1,stacks());
        callbacks.getLast().run();
        assertEquals(1,stacks());
    }
    @Test void twoIndependentInterruptsCanReleaseInReverseOrder() {
        hitPair();
        callbacks.getLast().run();
        assertEquals(1,stacks());
        callbacks.getFirst().run();
        assertEquals(2,stacks(),"each confirmed impact contributes once");
        callbacks.forEach(Runnable::run);
        assertEquals(2,stacks());
        assertEquals(2,events.size());
    }
}

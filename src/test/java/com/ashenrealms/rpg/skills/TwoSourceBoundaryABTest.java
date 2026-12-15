package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.combat.*;
import java.util.*;
import org.junit.jupiter.api.Test;
import static com.ashenrealms.rpg.resources.ResourceType.STA;
import static org.junit.jupiter.api.Assertions.*;
import static com.ashenrealms.rpg.skills.SkillPorts.*;

final class TwoSourceBoundaryABTest extends PaperBridgeHarness {
    private final List<Long> durations = new ArrayList<>();
    @Override public void effect(Cast c, UUID id, Effect e, double v, double seconds) {
        super.effect(c,id,e,v,seconds);
        if(e == Effect.STUN) durations.add(Math.round(seconds*1e9));
    }
    private void at(Life source,long start,long duration,CombatTarget.NonPlayerTarget mob) {
        assertTrue(now<=start);
        now=start;
        bridge.advance();
        var sta=value(source,STA);
        int count=events.size(), effects=durations.size();
        Cast cast=cast(source,"shield_bash");
        assertEquals(count+1,events.size());
        HitReport hit=events.getLast();
        assertEquals(source.id(),hit.sourceId());
        assertEquals(cast.id(),hit.castId());
        assertEquals(mob.id(),hit.targetId());
        assertEquals(35,hit.appliedPoise());
        assertEquals(15.75,hit.appliedHp(),1e-9);
        assertEquals(sta-18,value(source,STA));
        if(duration>0) {
            assertEquals(effects+1,durations.size());
            assertEquals(duration,durations.getLast().longValue());
            now+=duration-1;
            assertTrue(bridge.stunned(mob.id()));
            now++;
        } else assertEquals(effects,durations.size());
        assertFalse(bridge.stunned(mob.id()));
    }
    private void runSequence(long fourth, long fifth, long fourthDuration, long fifthDuration) {
        var m=spawn(UUID.randomUUID(),1,TargetKind.MOB,900,500);
        aim(m);
        at(caster,0,1200000000L,m);
        at(defender,4250000000L,600000000L,m);
        at(caster,7150000000L,300000000L,m);
        at(defender,fourth,fourthDuration,m);
        at(caster,fifth,fifthDuration,m);
        assertEquals(5,events.stream().map(HitReport::castId).distinct().count());
        assertEquals(2,events.stream().map(HitReport::sourceId).distinct().count());
        var s=mobPools.snapshot(m).orElseThrow();
        assertEquals(325,s.poise());assertEquals(821.25,s.hp(),1e-9);
    }
    @Test void fourthLastNanoOfWindow() {runSequence(11999999999L,14500000000L,0,0);}
    @Test void fourthExactWindowEnd() {runSequence(12000000000L,14500000000L,1200000000L,600000000L);}
    @Test void fourthAfterWindowEnd() {runSequence(12000000001L,14500000000L,1200000000L,600000000L);}
    @Test void fifthLastNanoOfImmunity() {runSequence(11650000000L,14649999999L,0,0);}
    @Test void fifthExactImmunityEnd() {runSequence(11650000000L,14650000000L,0,1200000000L);}
    @Test void fifthAfterImmunityEnd() {runSequence(11650000000L,14650000001L,0,1200000000L);}
    @Test void interruptRemovesFlagWithoutBreakingPoise() {
        var m=spawn(UUID.randomUUID(),1,TargetKind.MOB,900,500);
        aim(m);
        mobPools.casting(m,true);
        at(caster,0,1200000000L,m);
        assertTrue(events.getLast().castInterrupted());
        at(defender,4250000000L,600000000L,m);
        assertFalse(events.getLast().castInterrupted());
        assertEquals(430,mobPools.snapshot(m).orElseThrow().poise());
    }
}

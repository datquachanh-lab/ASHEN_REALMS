package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.combat.*;
import java.util.*;
import org.junit.jupiter.api.Test;
import static com.ashenrealms.rpg.resources.ResourceType.STA;
import static org.junit.jupiter.api.Assertions.*;
import static com.ashenrealms.rpg.skills.SkillPorts.*;

final class SharedBashUTest extends PaperBridgeHarness {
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
    @Test void twoVanguardsShareTargetButNotCostOrCooldown() {
        var m=spawn(UUID.randomUUID(),1,TargetKind.MOB,900,500);
        aim(m);
        at(caster,0,1200000000L,m);
        at(defender,2000000000L,600000000L,m);
        at(caster,8000000000L,300000000L,m);
        at(defender,10000000000L,0,m);
        assertEquals(360,mobPools.snapshot(m).orElseThrow().poise());
        assertEquals(837,mobPools.snapshot(m).orElseThrow().hp());
        assertEquals(4,events.stream().map(HitReport::castId).distinct().count());
        assertEquals(2,events.stream().map(HitReport::sourceId).distinct().count());
        at(caster,16000000000L,1200000000L,m);
    }
    @Test void immunityRejectsRealFifthCastButDoesNotPushDeadline() {
        var m=spawn(UUID.randomUUID(),1,TargetKind.MOB,900,500);
        aim(m);
        at(caster,0,1200000000L,m);
        at(defender,2000000000L,600000000L,m);
        at(caster,8000000000L,300000000L,m);
        at(defender,10000000000L,0,m);
        at(player(),12999999999L,0,m);
        at(player(),13200000000L,1200000000L,m);
    }
    @Test void sourceSessionClearAndMobReplacementKeepDistinctDurations() {
        var m=spawn(UUID.randomUUID(),1,TargetKind.MOB,900,500);
        aim(m);
        cast(caster,"shield_bash");
        bridge.clearSession(caster);
        assertTrue(bridge.stunned(m.id()));
        registry.despawn(m);
        var next=spawn(m.id(),2,TargetKind.MOB,900,500);
        aim(next);
        assertFalse(bridge.stunned(next.id()));
        at(defender,500000000L,1200000000L,next);
        assertTrue(mobPools.snapshot(m).isEmpty());
    }
}
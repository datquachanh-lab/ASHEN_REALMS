package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.CombatTarget.NonPlayerTarget;
import com.ashenrealms.rpg.skills.PaperBridgeHarness;
import com.ashenrealms.rpg.skills.SkillPorts.Actor;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.stats.StatManager;
import java.util.Map;
import org.junit.jupiter.api.Test;
import static com.ashenrealms.rpg.resources.ResourceType.*;
import static org.junit.jupiter.api.Assertions.*;

/** Virtual target and release boundary, real cast, hit, window, passive and resource paths. */
final class BashReleaseIntegrationTest extends PaperBridgeHarness {
    private final SummonWindow window=new SummonWindow();
    private final NonPlayerTarget mob=targetMob();
    private int tick=10;
    private boolean cancelled;

    @Override public void watchBash(NonPlayerTarget target,Runnable reward) {
        assertEquals(mob,target);
        window.arm(target,tick,reward);
    }

    private double attack(Life who,int slot,String name) {
        var actor=new Actor(who,"vanguard","human",1,100,pools.getMax(who.id(),HP),0,
                Map.of("STR",10.,"DEF",20.,"CRIT",0.));
        int before=events.size();
        var token=skills.casts().start(actor,slot,name).orElseThrow();
        ticks(token.cast().skill().castTimeSec());
        assertEquals(before+1,events.size());
        var report=events.getLast();
        assertEquals(token.cast().id(),report.castId());
        assertEquals(who.id(),report.sourceId());
        assertEquals(mob.id(),report.targetId());
        assertTrue(report.landed());
        return report.appliedHp();
    }

    private void bash(Life who) {
        double sta=value(who,STA);
        assertEquals(15.75,attack(who,2,"shield_bash"),1e-8);
        assertEquals(sta-18,value(who,STA),1e-8);
        assertEquals(35,events.getLast().appliedPoise());
        assertFalse(events.getLast().castInterrupted());
        assertTrue(window.waiting(mob));
        assertEquals(0,resolve(who));
    }

    private int resolve(Life who) {
        return skills.casts().executor().peekBuffView(who,time.monotonicNanos()).resolveStacks();
    }

    private void release(boolean finalCancellation) {
        assertTrue(window.release(mob,tick,()->cancelled));
        assertEquals(0,resolve(caster));
        cancelled=finalCancellation;
        window.finish(tick,t->false);
        assertFalse(window.release(mob,tick,()->false));
        window.finish(tick,t->false);
    }

    @Test void firstOfTwoCastersGetsSingleUseHeavyBonus() {
        bash(caster);
        tick+=3;
        bash(defender);
        release(true);
        assertEquals(1,resolve(caster));
        assertEquals(0,resolve(defender));
        assertEquals(.04,skills.casts().executor().poiseReduction(caster.id()),1e-9);
        assertEquals(2,events.size());
        ticks(2);
        assertFalse(skills.stunned(mob.id()));
        var control=new BashReleaseIntegrationTest();
        double plain=control.attack(control.caster,3,"heavy_strike");
        assertTrue(plain>0);
        assertEquals(plain*1.04,attack(caster,3,"heavy_strike"),1e-8);
        assertEquals(0,resolve(caster));
        assertEquals(0,skills.casts().executor().poiseReduction(caster.id()),1e-9);
    }

    @Test void overturnedCancellationDoesNotGrantOrUndoImpact() {
        bash(caster);
        release(false);
        assertEquals(0,resolve(caster));
        assertEquals(884.25,mobPools.snapshot(mob).orElseThrow().hp(),1e-8);
        assertEquals(85,mobPools.snapshot(mob).orElseThrow().poise());
    }

    @Test void replacedResourcePoolCannotInheritReward() {
        bash(caster);
        var previous=pools.getResources(caster.id()).orElseThrow();
        pools.unloadAndSaveAsync(caster.id()).join();
        var next=pools.initializeOrSync(caster.id(),new StatManager(null,null,null).recalculateUnassigned(caster.id()));
        assertNotSame(previous,next);
        assertTrue(skills.current(caster));
        double sta=value(caster,STA);
        release(true);
        assertEquals(sta,value(caster,STA));
        assertEquals(0,resolve(caster));
    }

    @Test void retiredCasterDoesNotTransferClaimToRunnerUp() {
        bash(caster);
        tick+=3;
        bash(defender);
        skills.clearSession(caster);
        release(true);
        assertEquals(0,resolve(caster));
        assertEquals(0,resolve(defender));
    }
}

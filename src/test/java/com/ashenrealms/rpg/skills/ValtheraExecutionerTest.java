package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.world.valthera.*;
import java.util.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import static com.ashenrealms.rpg.world.valthera.Executioner.*;
import static com.ashenrealms.rpg.world.valthera.ValtheraBehaviour.*;
import static com.ashenrealms.rpg.skills.ValtheraEffects.*;

class ValtheraExecutionerTest extends BridgeFixture {
    final UUID mob=UUID.randomUUID();
    Move move(String clip) {
        return profile().moves().stream().filter(m->clip.equals(m.clip())).findFirst().orElseThrow();
    }
    void hit(String clip,int phase) {
        executionStrike(bridge,hits,victim,mob,move(clip),phase,4,4,8,()->new CombatHits.Policy(inWorld,safe,false,false,false));
    }
    @Test void verdictUsesPriorCountOnly() {
        for(int i=1;i<=4;i++) {
            hit(VERDICT,0);
            assertEquals(Math.min(i,3),marks(bridge,victim,mob));
            assertEquals(i==4?5.4:4,reports.getLast().appliedHp(),1e-8);
        }
        assertEquals(0,marks(bridge,owner,mob));
        assertEquals(0,marks(bridge,victim,UUID.randomUUID()));
        assertEquals(0,marks(bridge,new SkillPorts.Life(victim.session(),2,realm),mob));
        step(7.99);
        assertEquals(3,marks(bridge,victim,mob));
        step(.01);
        assertEquals(0,marks(bridge,victim,mob));
    }
    @Test void blockedParriedAndEvaded() {
        assertTrue(life.dodge(victim.session(),false,0));
        hit(TEMPEST,0);
        assertEquals(0,marks(bridge,victim,mob));
        step(1);
        aim(target(owner.id()));
        cast(victim,"counter_stance");
        hit(VERDICT,0);
        assertEquals(0,marks(bridge,victim,mob));
        safe=true;
        hit(VERDICT,0);
        assertEquals(0,marks(bridge,victim,mob));
    }
    @Test void tempestBleedCannotGrantExtraMarks() {
        hit(TEMPEST,0);
        step(.5);
        assertTrue(reports.stream().anyMatch(r->r.phaseKind()==SkillPhase.Kind.DOT));
        assertEquals(1,marks(bridge,victim,mob));
        hit(TEMPEST,1);
        hit(TEMPEST,2);
        assertEquals(3,marks(bridge,victim,mob));
        bridge.casts().executor().effects().cleanse(victim.id(),5);
        assertEquals(0,marks(bridge,victim,mob));
    }
    @Test void stripAndTwoStageCleave() {
        assertTrue(covers(move(VERDICT),5,1,0));
        assertFalse(covers(move(VERDICT),4,-1.01,0));
        assertFalse(covers(move(VERDICT),-.01,0,0));
        assertFalse(covers(move(HOOK),3.7,0,0));
        assertTrue(covers(move(HOOK),3.7,0,1));
        hit(HOOK,0);
        var effects=bridge.casts().executor().effects();
        assertEquals(500_000_000L,effects.remainingStun(victim).durationNanos());
        assertTrue(effects.strongest(victim.id(),"control-STAGGER")>0);
        assertEquals(0,effects.strongest(victim.id(),"control-STUN"));
        step(.2);
        hit(HOOK,1);
        step(.5);
        assertEquals(0,effects.strongest(victim.id(),"control-STAGGER"));
        assertTrue(reports.stream().anyMatch(r->r.phaseKind()==SkillPhase.Kind.DOT));
    }
    @Test void bannerAnchorBuffAndExposure() throws Exception {
        var rules=Valthera.load();
        assertEquals(220,rules.registry().get(ID).poise());
        assertTrue(rules.playable(ID));
        var brain=new Brain(profile());
        var state=new Executioner();
        assertNull(state.choose(brain,0,6,.551));
        assertEquals(BANNER,state.choose(brain,1,6,.55).clip());
        assertEquals(0,brain.advance(10));
        state.raise(10,2,5,2);
        assertFalse(state.advance(11,9,5,2));
        assertTrue(state.active(11));
        brain.advance(21);
        var fast=state.choose(brain,31,4,.4);
        assertEquals(VERDICT,fast.clip());
        assertEquals(9,fast.windup());
        assertEquals(160,fast.cooldown());
        assertTrue(state.advance(32,9.01,5,2));
        brain.interrupt();
        assertFalse(state.active(33));
        assertTrue(state.exposed(55));
        assertFalse(state.exposed(56));
        assertFalse(state.advance(57,2,5,2));
        assertFalse(state.active(57));
        assertNull(state.choose(brain,501,6,.2));
    }
    @Test void timeoutIsNotAnInterrupt() {
        var s=new Executioner();
        s.choose(new Brain(profile()),0,6,.5);
        s.raise(9,0,0,0);
        assertTrue(s.active(248));
        assertFalse(s.advance(249,8,0,0));
        assertFalse(s.active(249));
        assertFalse(s.exposed(249));
    }
    @Test void hardControlDisruptsWindupOnlyAndStillConvertsPoise() {
        var t=spawn(mob,1,TargetKind.BOSS,1450,220);
        var s=registry.bindExecutioner(t);
        var cc=new CcInput(CcInput.Kind.HARD_CC,1,true,0,1);
        mobs.control(t,cc);
        assertFalse(s.disrupted());
        var brain=new Brain(profile());
        s.choose(brain,5,6,.54);
        mobs.control(t,new CcInput(CcInput.Kind.SLOW,20,true,.2,0));
        assertFalse(s.disrupted());
        assertEquals(1,mobs.control(t,cc).convertedPoiseDamage());
        assertTrue(s.disrupted());
        assertTrue(s.interrupt(10));
        s.raise(14,0,0,0);
        assertFalse(s.active(14));
        assertTrue(s.exposed(33));
        assertFalse(s.exposed(34));
        assertFalse(s.interrupt(35));
    }
}

package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.world.valthera.*;
import java.util.*;
import org.junit.jupiter.api.Test;
import static com.ashenrealms.rpg.world.valthera.FallenGuardian.*;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraGuardianTest extends BridgeFixture {
    final CombatTarget.NonPlayerTarget target=spawn(UUID.randomUUID(),1,TargetKind.BOSS,5320,420);
    final FallenGuardian boss=registry.bindGuardian(target,3);
    double contact(UUID attacker,boolean front,boolean basic){
        return mobs.apply(target,100,0,false,true,false,false,attacker,front,basic,true).hp();
    }
    @Test void shieldCountsSameAttackerFrontOnlyAndCounterHasWindup(){
        boss.advance(359,1,false);
        assertEquals(100,contact(owner.id(),true,true));
        boss.advance(360,1,false);
        assertTrue(boss.guarding());
        assertEquals(40,contact(owner.id(),true,true));
        assertEquals(100,contact(owner.id(),false,true));
        assertEquals(40,contact(owner.id(),true,true));
        assertEquals(40,contact(victim.id(),true,true));
        assertEquals(40,contact(victim.id(),true,false));
        assertEquals(40,contact(owner.id(),true,true));
        assertNull(boss.counterTarget());
        assertEquals(40,contact(owner.id(),true,true));
        assertEquals(owner.id(),boss.counterTarget());
        assertFalse(boss.guarding());
        assertEquals(COUNTER,boss.begin(4).clip());
        boss.advance(367,.8,false);
        assertEquals(-1,boss.impact());
        boss.advance(368,.8,false);
        assertEquals(0,boss.impact());
        assertEquals(-1,boss.impact());
    }
    @Test void shieldExpiresOrBreaksOnControl(){
        boss.advance(360,1,false);
        assertTrue(boss.guarding());
        boss.advance(410,1,false);
        assertFalse(boss.guarding());
        boss.advance(720,1,false);
        assertTrue(boss.guarding());
        mobs.control(target,new CcInput(CcInput.Kind.HARD_CC,1,true,0,60));
        assertFalse(boss.guarding());
        assertEquals(360,registry.snapshot(target).orElseThrow().poise());
    }
    @Test void thresholdsCannotSkipAwakeningOrSummonTwice(){
        boss.advance(1,.651,false);
        assertEquals(SOLARIS,boss.begin(5).clip());
        boss.advance(2,.29,false);
        assertEquals(2,boss.phase());
        assertEquals(AWAKEN,boss.begin(20).clip());
        assertFalse(boss.summoning());
        boss.advance(19,.29,false);
        assertEquals(0,boss.impact());
        assertTrue(boss.summoning());
        boss.summoned();
        boss.advance(28,.29,false);
        boss.impact();
        assertEquals(3,boss.phase());
        boss.advance(38,.29,false);
        assertEquals(JUDGMENT,boss.begin(10).clip());
        assertFalse(boss.summoning());
        boss.advance(320,.29,false);
        boss.impact();
        assertFalse(boss.guarding());
        assertEquals(PILLARS,boss.begin(10).clip());
        boss.advance(340,.29,false);
        boss.impact();
        boss.advance(358,.29,false);
        assertEquals(JUDGMENT,boss.begin(10).clip());
    }
    @Test void staggerResetsChargesAndPoiseAndUsesOneMultiplier(){
        boss.advance(1,.65,false);
        for(int i=0;i<5;i++)boss.solarHit();
        assertEquals(3,boss.charge());
        var ultimate=profile().moves().stream().filter(m->m.clip().equals(JUDGMENT)).findFirst().orElseThrow();
        assertEquals(4.55,boss.multiplier(ultimate),1e-9);
        var loss=mobs.apply(target,10,420,false);
        assertEquals(.5,loss.stagger().vulnerabilityBonus());
        assertEquals(2_000_000_000L,loss.stagger().durationNanos());
        assertTrue(loss.interrupted());
        assertEquals(0,boss.charge());
        assertEquals(150,contact(owner.id(),true,true));
        step(2);
        assertEquals(420,registry.snapshot(target).orElseThrow().poise());
        assertEquals(100,contact(owner.id(),true,true));
    }
    @Test void solarisHitsOnlyAtScheduledTicks(){
        boss.advance(0,1,false);
        var move=boss.begin(3);
        assertEquals(SOLARIS,move.clip());
        int hits=0;
        for(int t=1;t<40;t++){
            boss.advance(t,.9,false);
            int hit=boss.impact();
            if(hit>=0){assertEquals(move.impact(hit),t);hits++;}
        }
        assertEquals(2,hits);
        assertTrue(covers(move,0,4,3));
        assertFalse(covers(move,1,4,3));
        assertTrue(covers(move,1,6,0));
        boss.advance(41,.9,false);
        assertNull(boss.begin(4));
        boss.advance(42,.9,false);
        assertEquals(SLAM,boss.begin(4).clip());
    }
    @Test void geometryAndPartySeals(){
        var moves=profile().moves();
        assertEquals(9,moves.size());
        assertTrue(covers(moves.get(2),0,6,4));
        assertFalse(covers(moves.get(2),0,7,4));
        assertTrue(covers(moves.get(3),0,0,3));
        assertFalse(covers(moves.get(3),1,0,3));
        assertTrue(covers(moves.get(3),2,6,0));
        assertFalse(covers(moves.get(5),0,1,0));
        for(int n=1;n<=5;n++){
            var b=new FallenGuardian(n);
            assertEquals(n==5?3:n>=3?2:1,b.seals());
            b.advance(0,.65,false);
            b.begin(4);
            b.advance(17,.30,false);
            assertEquals(0,b.impact());
            assertEquals(n>=3,b.summoning());
            b.advance(18,.30,false);
            assertEquals(2,b.phase());
            b.advance(9600,.29,false);
            assertTrue(b.enraged());
            assertEquals(3,b.phase());
        }
    }
    ValtheraEffects.SolarImpact apply(String clip){
        return ValtheraEffects.guardianStrike(bridge,hits,victim,target.id(),clip,10,10,8,
            ()->new CombatHits.Policy(inWorld,safe,false,false,false));
    }
    @Test void armorStunAndDodge(){
        assertTrue(apply(SOLARIS).landed());
        var effects=bridge.casts().executor().effects();
        assertEquals(.2,effects.strongest(victim.id(),"def-down"));
        assertTrue(apply(SLAM).push().vertical()>0);
        assertTrue(bridge.stunned(victim.id()));
        step(1);
        assertFalse(bridge.stunned(victim.id()));
        step(5);
        assertEquals(0,effects.strongest(victim.id(),"def-down"));
        assertTrue(life.dodge(victim.session(),false,0));
        assertFalse(apply(COUNTER).landed());
        step(.5);
        assertTrue(reports.stream().noneMatch(r->r.phaseKind()==SkillPhase.Kind.DOT));
    }
    @Test void cycloneStatusStopsOnExit(){
        assertTrue(apply(CYCLONE).landed());
        step(.5);
        assertEquals(2,reports.stream().filter(r->r.phaseKind()==SkillPhase.Kind.DOT).count());
        safe=true;
        step(.5);
        safe=false;
        step(.5);
        assertEquals(3,reports.size());
    }
}

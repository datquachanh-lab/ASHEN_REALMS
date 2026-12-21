package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.world.valthera.*;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import static com.ashenrealms.rpg.world.valthera.Colossus.*;
import static com.ashenrealms.rpg.world.valthera.ValtheraBehaviour.*;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraColossusTest extends BridgeFixture {
    final CombatTarget.NonPlayerTarget target=spawn(UUID.randomUUID(),1,TargetKind.BOSS,1940,260);
    final Colossus boss=registry.bindColossus(target);
    final Brain brain=new Brain(profile());
    @Override public boolean chestContact(SkillPorts.Cast c,CombatTarget.NonPlayerTarget t) {return t.equals(target);}

    void startBell() {
        boss.advance(10);
        assertEquals(AEGIS,boss.choose(brain,5,.5).clip());
        assertTrue(boss.ringing());
    }

    @Test void shieldAbsorptionSpillAndExpiry() {
        startBell();
        assertFalse(boss.advance(28));
        assertEquals(119.99,mobs.apply(target,0,119.99,false).poise());
        assertEquals(0,boss.shield());
        assertFalse(boss.advance(29));
        assertEquals(232.8,boss.shield(),1e-9);
        assertEquals(0,mobs.apply(target,100,1,false).hp());
        assertEquals(147.8,boss.shield(),1e-9);
        assertEquals(1940,registry.snapshot(target).orElseThrow().hp());
        assertFalse(boss.advance(228));
        assertEquals(52.2,mobs.apply(target,200,0,false,false,false).hp(),1e-9);
        assertEquals(0,boss.shield());
        brain.advance(229);
        assertNotEquals(AEGIS,boss.choose(brain,4,.1).clip());
    }
    @Test void shieldExpiresWithoutRefresh() {
        startBell();
        boss.advance(29);
        boss.advance(228);
        assertTrue(boss.shield()>0);
        boss.advance(229);
        assertEquals(0,boss.shield());
        assertEquals(85,mobs.apply(target,100,0,false).hp());
    }
    @Test void exactly120DisruptsAndConvertedControlCounts() {
        mobs.apply(target,0,10,false);
        startBell();
        mobs.control(target,new CcInput(CcInput.Kind.HARD_CC,1,true,0,60));
        assertFalse(mobs.apply(target,0,59,false).interrupted());
        boss.advance(28);
        assertTrue(mobs.apply(target,0,1,false).interrupted());
        assertTrue(boss.advance(29));
        assertFalse(boss.advance(30));
        assertEquals(0,boss.shield());
        assertEquals(130,registry.snapshot(target).orElseThrow().poise());
    }
    @Test void openCoreRequiresDirectContactAndEndsOnTick44() {
        assertEquals(85,mobs.apply(target,100,0,false,true,false,true).hp());
        boss.overheat();
        assertEquals(85,mobs.apply(target,100,0,false).hp());
        assertEquals(100,mobs.apply(target,100,0,false,false,false).hp());
        boss.advance(43);
        var weak=mobs.apply(target,100,130,false,true,false,true);
        assertEquals(175,weak.hp());
        assertEquals(260,weak.poise());
        assertEquals(1500000000L,weak.stagger().durationNanos());
        boss.advance(44);
        assertFalse(registry.coreOpen(target));
        step(1.5);
        assertEquals(85,mobs.apply(target,100,0,false,true,false,true).hp());
        assertThrows(IllegalStateException.class,()->registry.bindWarbear(target));
        registry.despawn(target);
        var next=spawn(target.id(),2,TargetKind.BOSS,1940,260);
        assertFalse(registry.bindColossus(next).hot());
        assertEquals(0,mobs.apply(target,100,1,false).hp());
    }
    @Test void meleeFlowsThroughBridge() {
        // Basic Vanguard applies a lower multiplier to secondary targets.
        // Compare primary against primary on two otherwise identical encounters.
        var cold=new ValtheraColossusTest();
        cold.aim(cold.target);
        cold.cast(cold.owner,"basic_vanguard");
        boss.overheat();
        aim(target);
        cast(owner,"basic_vanguard");
        var hotHit=reports.stream().filter(r->r.targetId().equals(target.id())).findFirst().orElseThrow();
        var coldHit=cold.reports.stream().filter(r->r.targetId().equals(cold.target.id())).findFirst().orElseThrow();
        assertTrue(coldHit.appliedHp()>0);
        assertEquals(coldHit.appliedHp()*1.75/.85,hotHit.appliedHp(),1e-7);
        assertEquals(coldHit.appliedPoise()*2,hotHit.appliedPoise(),1e-7);
    }
    void strike(String clip,int n) {
        var m=profile().moves().stream().filter(r->r.clip().equals(clip)).findFirst().orElseThrow();
        ValtheraEffects.colossusStrike(bridge,hits,victim,target.id(),m,n,25,3,8,
                ()->new CombatHits.Policy(inWorld,safe,false,false,false));
    }
    @Test void waveBoundary() throws Exception {
        var rules=Valthera.load();
        assertEquals(260,rules.registry().get(ID).poise());
        var wave=rules.behaviour(ID).moves().get(2);
        assertEquals(11,wave.impact(0));
        assertEquals(15,wave.impact(1));
        for(double r:new double[]{0,3.5,3.51,7}) {
            assertEquals(r<=3.5,covers(wave,r,0,0));
            assertEquals(r>3.5,covers(wave,r,0,1));
        }
        assertFalse(covers(wave,7.01,0,1));
        strike(QUAKE,1);
        assertFalse(bridge.stunned(victim.id()));
        strike(QUAKE,0);
        assertTrue(bridge.stunned(victim.id()));
        step(1);
        assertFalse(bridge.stunned(victim.id()));
    }
    @Test void burnEightPulsesThenStops() {
        strike(CRASH,0);
        for(int i=0;i<9;i++) step(.5);
        assertEquals(8,reports.stream().filter(r->r.phaseKind()==SkillPhase.Kind.DOT && target.id().equals(r.sourceId())).count());
    }
    @Test void burnStopsOutsideEncounter() {
        strike(CRASH,0);
        safe=true;
        step(.5);
        safe=false;
        step(.5);
        assertEquals(1,reports.size());
    }
}

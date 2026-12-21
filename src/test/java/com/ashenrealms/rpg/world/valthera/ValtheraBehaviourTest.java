package com.ashenrealms.rpg.world.valthera;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import static com.ashenrealms.rpg.world.valthera.ValtheraBehaviour.*;
import java.util.*;
import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.combat.CombatTarget.NonPlayerTarget;

class ValtheraBehaviourTest {
    @Test void warBannerRefreshAndLifeBoundary() {
        long[] now={0};
        var pool=new NonPlayerCombatRegistry(new CombatClock(()->now[0]));
        UUID id=UUID.randomUUID();
        var old=new NonPlayerTarget(id,"floor_01_valthera",1,TargetKind.MOB);
        pool.spawn(old,100,40,10,6);
        pool.warBanner(old);
        now[0]=5_000_000_000L;
        pool.warBanner(old);
        now[0]=10_999_999_999L;
        assertEquals(11.5,pool.snapshot(old).orElseThrow().armor());
        now[0]++;
        assertEquals(10,pool.snapshot(old).orElseThrow().armor());
        pool.warBanner(old);
        pool.despawn(old);
        var next=new NonPlayerTarget(id,"floor_01_valthera",2,TargetKind.MOB);
        pool.spawn(next,100,40,10,6);
        pool.warBanner(old);
        assertEquals(10,pool.snapshot(next).orElseThrow().armor());
    }
    @Test void clocks() throws Exception {
        var rules=Valthera.load();
        int skills=0;
        for(var m:rules.registry().values()) {
            if(m.tier().ordinal()>1) continue;
            var b=rules.behaviour(m.id());
            assertEquals(b.poise(),m.poise());
            assertEquals(b.walk(),m.speed());
            for (var move:b.moves()) {
                if (!move.clip().equals("attack")) skills++;
                var single=new ValtheraBehaviour(b.walk(),b.run(),b.aggro(),b.leash(),b.poise(),b.basic(),List.of(move));
                var clock=new Brain(single);
                assertNull(clock.begin(0,move.area().range()+0.01,true));
                assertSame(move,clock.begin(0,move.area().range(),true));
                int count=0;
                for(int time=0;time<Math.max(move.duration(),move.cooldown());time++) {
                    int n=clock.advance(time);
                    if(n>=0) { assertEquals(count++,n); assertEquals(move.impact(n),time); }
                    assertEquals(-1,clock.advance(time));
                    assertNull(clock.begin(time,0,true));
                }
                assertEquals(move.area().hits(),count);
                assertNotNull(clock.begin(Math.max(move.duration(),move.cooldown()),0,true));
            }
        }
        assertEquals(24,skills);
    }

    @Test void telegraphInterruptedOrLateCannotHit() throws Exception {
        var b=Valthera.load().behaviour("valthera_ash_boar");
        var clock=new Brain(b);
        var move=clock.begin(0,5,false);
        assertEquals(8,move.windup());
        assertEquals(150,move.cooldown());
        assertEquals(55,b.poise());
        clock.interrupt();
        assertEquals(-1,clock.advance(8));
        assertNull(clock.begin(149,5,false));
        assertSame(move,clock.begin(150,5,false));
        assertEquals(-1,clock.advance(159));
    }

    @Test void aimAndCounterplay() throws Exception {
        var w=Valthera.load();
        var line=w.behaviour("valthera_ash_boar").moves().getFirst().area();
        assertTrue(line.covers(6,.90,0));
        assertFalse(line.covers(6,.91,0));
        assertFalse(line.covers(-.1,0,0));
        var arc=w.behaviour("valthera_timber_bear").moves().getFirst().area();
        assertTrue(arc.covers(2,2,0));
        assertFalse(arc.covers(1,2,0));
        var circle=w.behaviour("valthera_pebble_golem").moves().getFirst().area();
        assertTrue(circle.covers(-3.2,0,0));
        assertFalse(circle.covers(3.21,0,0));
        var fan=w.behaviour("valthera_hollow_sharpshooter").moves().getFirst().area();
        assertFalse(fan.covers(12,0,0));
        assertTrue(fan.covers(12,0,1));
        assertTrue(fan.covers(12,2.5,2));
        assertFalse(fan.covers(12,Double.NaN,2));
    }
}

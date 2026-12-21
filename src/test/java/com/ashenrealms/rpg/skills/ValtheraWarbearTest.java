package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.combat.CombatTarget.NonPlayerTarget;
import com.ashenrealms.rpg.world.valthera.*;
import java.util.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import static com.ashenrealms.rpg.world.valthera.Warbear.*;

class ValtheraWarbearTest extends BridgeFixture {
    final UUID id=UUID.randomUUID();
    ValtheraEffects.Push hit(String clip) {
        return ValtheraEffects.bearStrike(bridge,hits,victim,id,clip,4,8,
                ()->new CombatHits.Policy(inWorld,safe,false,false,false));
    }
    @Test void counterOnlyDuringCharge() {
        aim(target(owner.id()));
        cast(victim,"counter_stance");
        assertTrue(hit(TRAMPLE).countered());
        assertFalse(bridge.stunned(victim.id()));
        assertFalse(hit(TRAMPLE).countered());
        assertTrue(bridge.stunned(victim.id()));
    }
    @Test void maulAndRoar() {
        hit(MAUL);
        var effects=bridge.casts().executor().effects();
        assertEquals(.2,effects.strongest(victim.id(),"def-down"));
        assertTrue(hit(ROAR).horizontal()>0);
        step(5);
        assertEquals(0,effects.strongest(victim.id(),"def-down"));
    }
    @Test void dodgeNoStunNoCounter() {
        assertTrue(life.dodge(victim.session(),false,0));
        var result=hit(TRAMPLE);
        assertFalse(result.countered());
        assertEquals(0,result.vertical());
        assertFalse(bridge.stunned(victim.id()));
    }
    @Test void platesBreakOncePerChargeAndExpirePrecisely() {
        long[] time={0};
        var clock=new CombatClock(()->time[0]);
        var pools=new NonPlayerCombatRegistry(clock);
        var sink=new MobCombatSink(pools,clock);
        var bear=new NonPlayerTarget(id,"floor",1,TargetKind.BOSS);
        pools.spawn(bear,1750,250,15,9);
        var state=pools.bindWarbear(bear);
        assertThrows(IllegalStateException.class,()->pools.bindWarbear(bear));
        assertEquals(75,sink.apply(bear,100,0,false,true,false).hp());
        assertEquals(100,sink.apply(bear,100,0,false,false,false).hp());
        state.roar();
        assertEquals(18,pools.snapshot(bear).orElseThrow().armor());
        state.launch(); state.cancel();
        assertFalse(state.shatter());
        for(int i=2;i>=0;i--) {
            state.launch();
            assertTrue(state.shatter());
            assertFalse(state.shatter());
            assertEquals(i,state.plates());
            time[0]+=1649999999L;
            assertTrue(pools.snapshot(bear).orElseThrow().stunned());
            assertEquals(150,sink.apply(bear,100,0,false,false,false).hp());
            time[0]++;
            assertFalse(state.stunned());
        }
        assertEquals(1.15,state.speed());
        assertEquals(100,sink.apply(bear,100,0,false,true,false).hp());
        assertEquals(125,sink.apply(bear,100,0,false,true,true).hp());
        time[0]=6000000000L;
        assertEquals(15,pools.snapshot(bear).orElseThrow().armor());
        pools.despawn(bear);
        var next=new NonPlayerTarget(id,"floor",2,TargetKind.BOSS);
        pools.spawn(next,1750,250,15,9);
        assertEquals(3,pools.bindWarbear(next).plates());
        assertFalse(pools.snapshot(next).orElseThrow().stunned());
    }
    @Test void chargeWindowAndSpawn() throws Exception {
        var rules=Valthera.load();
        var style=rules.behaviour(ID);
        assertEquals(250,rules.registry().get(ID).poise());
        var brain=new ValtheraBehaviour.Brain(style);
        var move=brain.begin(0,8,false);
        assertEquals(TRAMPLE,move.clip());
        assertEquals(9,move.windup());
        assertEquals(8,move.active());
        assertEquals(210,move.cooldown());
        assertEquals(-1,brain.advance(8));
        assertEquals(0,brain.advance(9));
        assertEquals(-1,brain.advance(10));
        brain.advance(18);
        assertNull(brain.begin(209,8,false));
        assertEquals(move,brain.begin(210,8,false));
        var at=new Valthera.Point(-100,59);
        assertNotEquals(rules.sector(at),rules.sector(new Valthera.Point(-100,60)));
        var rng=new Random(){@Override public int nextInt(int bound){return bound==10000?9999:0;}};
        for(int wait:new int[]{599,600}) {
            assertTrue(rules.spawn(new Valthera.SpawnSite(new Valthera.Point(-120,59),at,0,0,wait),rng).isEmpty());
            var choice=rules.spawn(new Valthera.SpawnSite(new Valthera.Point(95,-445),new Valthera.Point(95,-465),0,0,wait),rng);
            assertEquals(Valthera.Tier.ELITE,choice.orElseThrow().tier());
        }
    }
}

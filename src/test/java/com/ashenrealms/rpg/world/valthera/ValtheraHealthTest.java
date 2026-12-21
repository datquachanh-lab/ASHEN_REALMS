package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.combat.*;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraHealthTest {
    @Test void everySpeciesKeepsRealPoolUntilLastFraction() throws Exception {
        var clock=new CombatClock(()->0L);
        var registry=new NonPlayerCombatRegistry(clock);
        var sink=new MobCombatSink(registry,clock);
        int bosses=0;
        for (var spec:Valthera.load().registry().values()) {
            boolean boss=spec.hp()>1024;
            if (boss) bosses++;
            var target=new CombatTarget.NonPlayerTarget(UUID.randomUUID(),"floor",1,boss?TargetKind.BOSS:TargetKind.MOB);
            var scale=new ValtheraHealth(spec.hp(),Math.min(spec.hp(),1024));
            registry.spawn(target,spec.hp(),spec.poise(),spec.defense(),spec.resistance());
            assertEquals(scale.bodyMax(),scale.display(spec.hp()));
            assertEquals(spec.hp(),scale.logical(scale.bodyMax()));
            if(boss) {
                sink.apply(target,1024,0,false);
                assertTrue(scale.display(registry.snapshot(target).orElseThrow().hp())>0);
            }
            double remaining=spec.hp()-(boss?1024:0);
            sink.apply(target,remaining-.125,0,false);
            assertEquals(.125,registry.snapshot(target).orElseThrow().hp());
            assertTrue(scale.display(.125)>0);
            assertEquals(.125,sink.apply(target,100,0,false).hp());
            assertEquals(0,scale.display(registry.snapshot(target).orElseThrow().hp()));
            assertEquals(0,sink.apply(target,100,0,false).hp());
        }
        assertEquals(5,bosses);
    }

    @Test void externalChangeUsesFractionAndNoFalseLethal() {
        var scale=new ValtheraHealth(5320,1024);
        assertEquals(2660,scale.logical(512));
        assertEquals(256,scale.display(1330));
        assertTrue(scale.display(Double.MIN_VALUE)>0);
        assertThrows(IllegalArgumentException.class,()->scale.logical(1025));
        assertThrows(IllegalArgumentException.class,()->scale.display(Double.NaN));
        assertThrows(IllegalArgumentException.class,()->new ValtheraHealth(0,1024));
    }
}

package com.ashenrealms.rpg.skills;
import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.stats.*;
import org.junit.jupiter.api.Test;
import static com.ashenrealms.rpg.resources.ResourceType.*;
import static org.junit.jupiter.api.Assertions.*;
import static com.ashenrealms.rpg.combat.CombatHits.Cause.*;

class CleanseWindowAMTest extends PaperBridgeHarness {
    void check(long delta) {
        aim();
        var mp=value(defender,MP);
        var wave=cast(defender,"purifying_wave");
        assertEquals(mp-22,value(defender,MP),1e-8);
        assertEquals(1.5,wave.param("immunity-sec"));
        assertTrue(events.isEmpty());
        var reg=bridge.casts().executor().effects();
        assertEquals(1,reg.strongest(defender.id(),"cleanse-immunity"));
        assertEquals(0,reg.strongest(defender.id(),"poise-immune"));
        long start=now;
        now+=1350000000L+delta;bridge.advance();
        targetPlayer(defender);
        double hp=value(defender,HP), poise=value(defender,POISE), sta=value(caster,STA);
        var bash=cast(caster,"shield_bash");
        assertEquals(start+1500000000L+delta,now);
        assertEquals(1,events.size());var r=events.getFirst();
        assertTrue(r.landed());assertFalse(r.parried());
        assertEquals(bash.id(),r.castId());assertEquals(defender.id(),r.targetId());
        assertEquals(15.75,r.appliedHp(),1e-8);assertEquals(35,r.appliedPoise());
        assertEquals(hp-15.75,value(defender,HP),1e-8);
        assertEquals(poise-35,value(defender,POISE),1e-8);
        assertEquals(sta-18,value(caster,STA),1e-8);
        assertEquals(delta>=0,bridge.stunned(defender.id()));
        now+=1199999999L;bridge.advance();
        assertEquals(delta>=0,bridge.stunned(defender.id()));
        now++;bridge.advance();
        assertFalse(bridge.stunned(defender.id()));
    }
    @Test void beforeEnd(){check(-1);}
    @Test void atEnd(){check(0);}
    @Test void afterEnd(){check(1);}
    @Test void bashDoesNotConsumeStance(){
        targetPlayer(defender);cast(defender,"counter_stance");
        double sta=value(defender,STA);
        cast(caster,"shield_bash");
        assertEquals(1,events.size());assertFalse(events.getFirst().parried());
        assertTrue(bridge.stunned(defender.id()));
        assertEquals(sta,value(defender,STA));
        assertTrue(bridge.casts().executor().effects().strongest(defender.id(),"counter")>0);
        ticks(1.1);
        var attack=new CombatHits.Attack(DamageType.PHYSICAL,new DamageInput.Power(10,0,1),
            DamageInput.Critical.disabled(),.9,10,1,false,false,null);
        aim();
        pipeline.hit(defender.session(),null,DIRECT,new CombatHits.Policy(true,false,true,true,true),false,attack,0);
        assertEquals(2,events.size());assertTrue(events.getLast().parried());
        assertEquals(sta+7.5,value(defender,STA),1e-8);
    }
}
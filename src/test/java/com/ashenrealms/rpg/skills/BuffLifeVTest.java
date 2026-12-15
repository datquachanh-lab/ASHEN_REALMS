package com.ashenrealms.rpg.skills;
import com.ashenrealms.rpg.stats.*;
import com.ashenrealms.rpg.combat.*;
import org.junit.jupiter.api.Test;
import static com.ashenrealms.rpg.skills.SkillPorts.*;
import static org.junit.jupiter.api.Assertions.*;

final class BuffLifeVTest extends PaperBridgeHarness {
    double direct() {
        var attack=new CombatHits.Attack(DamageType.PHYSICAL,new DamageInput.Power(10,0,1),
            DamageInput.Critical.disabled(),0,0,1,false,false,null);
        assertEquals(CombatHits.Outcome.APPLIED,pipeline.hit(defender.session(),caster.session(),
            CombatHits.Cause.DIRECT,new CombatHits.Policy(true,false,true,false,true),false,attack,0));
        return events.getLast().appliedHp();
    }
    Life reconnect(Life old) {
        life.quit(old.session());
        var key=sessions.beginSession(old.id());
        assertNotEquals(old.session(),key);
        assertTrue(life.enter(key));
        var next=new Life(key,old.generation(),realm);
        renew(old,next);
        return next;
    }
    @Test void heavySnapshotAcrossExpiryComparedToFreshCast(){
        var control=new PaperBridgeHarness();
        control.targetMob(); control.cast(control.caster,"heavy_strike");
        double plain=control.events.getLast().appliedHp();
        assertTrue(plain>0);
        targetMob();cast(caster,"human_resolve");ticks(4.9);
        cast(caster,"heavy_strike");
        assertTrue(now>5000000000L);
        assertEquals(plain*1.08,events.getLast().appliedHp(),1e-8);
        ticks(12);targetMob();cast(caster,"heavy_strike");
        assertEquals(plain,events.getLast().appliedHp(),1e-8);
    }
    @Test void legacyUsesTimeOfHit(){
        double plain=direct();assertTrue(plain>0);
        cast(caster,"human_resolve");now=4999999999L;bridge.advance();
        assertEquals(plain*1.08,direct(),1e-8);
        now++;bridge.advance();
        assertEquals(plain,direct(),1e-8);
    }
    @Test void rejoinWithinHumanWindowLosesBonusKeepsCooldown(){
        double plain=direct();cast(caster,"human_resolve");ticks(1);
        assertEquals(plain*1.08,direct(),1e-8);
        var next=reconnect(caster);
        assertEquals(0,bridge.casts().executor().effects().strongest(next.id(),"human"));
        assertEquals(23000000000L,bridge.casts().peekCooldownView(next.session(),"human_resolve",6,now).activeSkillRemainingNanos());
        assertFalse(life.current(caster.session()));
    }
    @Test void stunnedPlayerQuitsAndReturnsBeforeExpiry(){
        targetPlayer(defender);cast(caster,"shield_bash");
        assertTrue(bridge.stunned(defender.id()));
        ticks(.3);var next=reconnect(defender);
        assertFalse(bridge.stunned(next.id()));
        ticks(1);assertFalse(bridge.stunned(next.id()));
        assertTrue(life.current(next.session()));
    }
}
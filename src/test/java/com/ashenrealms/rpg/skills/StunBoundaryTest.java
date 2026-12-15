package com.ashenrealms.rpg.skills;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import static com.ashenrealms.rpg.skills.SkillPorts.*;
import static com.ashenrealms.rpg.skills.ActiveEffectRegistry.*;

class StunBoundaryTest extends PaperBridgeHarness {
    final ActiveEffectRegistry reg=skills.casts().executor().effects();
    long overhead;
    @Override public void effect(Cast c,java.util.UUID id,Effect effect,double value,double seconds){
        super.effect(c,id,effect,value,seconds);
        if(effect==Effect.STUN) now+=overhead;
    }
    void bash(){
        targetPlayer(defender);
        cast(caster,"shield_bash");
        aim();
    }
    long stun(){return life.peekStatus(defender.session(),now).stunRemainingNanos();}
    void wave(){
        cast(defender,"purifying_wave");
        step(.41);
        assertTrue(reg.strongest(defender.id(),"cleanse-immunity")>0);
    }
    @Test void expiryUsesAcceptedStart(){
        overhead=2_000_000;
        bash();
        assertEquals(1_198_000_000L,stun());
        now+=stun()-1;
        assertTrue(bridge.stunned(defender.id()));
        now++;
        assertEquals(0,stun());
        assertFalse(bridge.stunned(defender.id()));
    }
    @Test void lateReturnDoesNotReviveStun(){
        overhead=1_201_000_000;
        bash();
        assertEquals(0,stun());
        assertFalse(bridge.stunned(defender.id()));
    }
    @Test void waveUnlocksDodgeAndHud(){
        bash();
        assertTrue(bridge.stunned(defender.id()));
        assertFalse(life.dodge(defender.session(),false,0));
        wave();
        assertFalse(bridge.stunned(defender.id()));
        assertAll(()->assertEquals(0,stun()),()->assertTrue(life.dodge(defender.session(),false,0)));
    }
    @Test void waveKeepsMarkOutsideFifoLimit(){
        for(int i=0;i<2;i++)reg.buff(new Key(caster,defender.id(),Kind.MARK,"prior"+i),1,4,true);
        bash();
        wave();
        assertTrue(bridge.stunned(defender.id()));
        assertTrue(stun()>0);
        assertFalse(life.dodge(defender.session(),false,0));
    }

    private com.ashenrealms.rpg.combat.CcResult independent(com.ashenrealms.rpg.combat.CcInput.Kind kind) {
        return life.applyControl(defender.session(),new com.ashenrealms.rpg.combat.CcInput(kind,4_000_000_000L,false,0,0));
    }
    @Test void independentRootKeepsDodgeLocked(){
        bash();
        assertEquals(2_000_000_000L,independent(com.ashenrealms.rpg.combat.CcInput.Kind.ROOT).effectiveDuration());
        wave();
        assertEquals(0,stun());
        assertTrue(life.peekStatus(defender.session(),now).rootRemainingNanos()>0);
        assertFalse(life.dodge(defender.session(),false,0));
    }
    @Test void independentHardCcSurvivesSkillCleanse(){
        bash();
        assertEquals(2_000_000_000L,independent(com.ashenrealms.rpg.combat.CcInput.Kind.HARD_CC).effectiveDuration());
        wave();
        assertTrue(stun()>0);
        assertFalse(life.dodge(defender.session(),false,0));
    }
    @Test void cleanseDoesNotResetDiminishingReturns(){
        bash();
        wave();
        step(1.6);
        targetPlayer(defender);
        cast(player(),"shield_bash");
        assertEquals(600_000_000L,stun());
    }
    @Test void nanoWrapPreservesExactEnd(){
        now=Long.MAX_VALUE-300_000_000L;
        overhead=2_000_000;
        bash();
        now+=stun()-1;
        assertTrue(bridge.stunned(defender.id()));
        now++;
        assertEquals(0,stun());
        assertFalse(bridge.stunned(defender.id()));
    }
}

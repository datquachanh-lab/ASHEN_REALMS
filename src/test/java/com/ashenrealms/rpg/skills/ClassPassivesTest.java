package com.ashenrealms.rpg.skills;

import java.util.*;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.EnumSource;
import static com.ashenrealms.rpg.skills.SkillPorts.*;
import static com.ashenrealms.rpg.skills.SkillDefinition.Resource.*;
import static org.junit.jupiter.api.Assertions.*;

class ClassPassivesTest extends KitFixture {
    @Test void resolveCountsOnlyLandedBasicActualBashInterruptOrSingleParryAndSpendsOnce() {
        echo=exec::onHit;
        blocked=true; cast("basic_vanguard"); assertEquals(0,exec.poiseReduction(owner.id()));
        step(1); evaded=true;blocked=false;cast("basic_vanguard");assertEquals(0,exec.poiseReduction(owner.id()));
        step(1);evaded=false;cast("basic_vanguard");exec.onHit(reports.getLast());assertEquals(.04,exec.poiseReduction(owner.id()));
        interrupt=true;cast("shield_bash");assertEquals(.08,exec.poiseReduction(owner.id()));
        step(.5);cast("counter_stance");parry(owner,true,false,false);assertEquals(.12,exec.poiseReduction(owner.id()));
        step(.35);cast("basic_vanguard");assertEquals(.12,exec.poiseReduction(owner.id()));
        step(.5);cast("heavy_strike");
        assertEquals(14*1.2*1.25*1.7*1.12,hits.getLast().damage(),EPS);assertEquals(0,exec.poiseReduction(owner.id()));
        exec.onHit(reports.getLast());assertEquals(0,exec.poiseReduction(owner.id()));
    }
    @Test void resonanceUsesOwnMarkPreHitBurnAndConsumesChillOnce() {
        var bolt=cast("arcane_bolt"); step(.5);
        cast("frost_nova"); assertEquals(4,restored(MP));
        assertEquals((10*1.2+.35*10*1.2)*1.5*1.05,hits.getLast().damage(),EPS);
        assertEquals(.35,exec.effects().strongest(mob.id(),"chill"));
        step(.5); cast("flame_burst");
        assertEquals(14*1.2*1.5*1.55*1.2,hits.getLast().damage(),EPS);
        assertEquals(0,exec.effects().strongest(mob.id(),"chill")); assertEquals(4,restored(MP));
        step(1);cast("arcane_bolt");
        var other=new Life(new com.ashenrealms.rpg.combat.SessionKey(UUID.randomUUID(),1),1,realm);
        lives.put(other.id(),other);
        var mage=actor(other,"arcanist","human",5);cast(mage,"frost_nova");assertEquals(4,restored(MP));
        assertTrue(exec.effects().value(ActiveEffectRegistry.key(bolt,mob.id(),ActiveEffectRegistry.Kind.MARK,"arcane-mark"))>0);
        step(9);cast("arcane_bolt");step(.5);cast("flame_burst");assertEquals(8,restored(MP));
        step(1.6);cast("arcane_bolt");step(.5);cast("frost_nova");assertEquals(16,restored(MP));
        exec.onHit(reports.getLast());assertEquals(16,restored(MP));
    }
    @Test void multiTargetDetonationConsumesOneMarkPerInternalWindow() {
        Actor mage=forSkill("arcane_bolt",5);
        Target next=target(UUID.randomUUID(),mob.kind(),1);
        cast(mage,"arcane_bolt"); step(2.5);foes.addFirst(next);cast(mage,"arcane_bolt");step(.5);cast(mage,"flame_burst");
        assertEquals(4,restored(MP));assertEquals(0,exec.effects().strongest(next.id(),"arcane-mark"));
        assertTrue(exec.effects().strongest(mob.id(),"arcane-mark")>0);
    }
    @Test void deadeyeRollsEachArrowAndShortensOnlyOneRunningCycle() {
        Cast blink=cast("shadow_step"); step(.5);
        rolls.addAll(List.of(0.,.99,0.,.99,0.));cast("rapid_volley");
        assertEquals(List.of(true,false,true,false,true),hits.stream().map(Impact::crit).toList());
        assertEquals(4,restored(STA));assertEquals(10_700_000_000L,arb.remaining(owner.id(),"shadow_step"));
        exec.onHit(reports.getFirst());assertEquals(4,restored(STA));
        roll=0;cast("basic_ranger");assertEquals(4,restored(STA));
        step(2);cast("basic_ranger");assertEquals(8,restored(STA));
        var windows=new CastCooldowns(new com.ashenrealms.rpg.combat.CombatClock(()->now),CATALOG);
        assertTrue(windows.commit(blink));for(int i=0;i<9;i++) windows.shaveBlink(owner.id());
        assertEquals(9_000_000_000L,windows.remaining(owner.id(),"shadow_step"));
        now+=9_000_000_000L;
        assertTrue(windows.commit(new Cast(UUID.randomUUID(),blink.actor(),blink.skill())));
        windows.shaveBlink(owner.id());assertEquals(11_500_000_000L,windows.remaining(owner.id(),"shadow_step"));
    }
    @Test void graceCapsAtThreeAndExpiresAfterEightSeconds() {
        cast("healing_light");step(.5);cast("sacred_shield");step(.5);cast("purifying_wave");
        assertEquals(3,exec.effects().strongest(owner.id(),"grace"));step(7);cast("healing_light");
        assertEquals(18*1.12*2*1.4*1.12,applied.getLast().value(),EPS);
        step(8);assertEquals(0,exec.effects().strongest(owner.id(),"grace"));
    }
    @ParameterizedTest @EnumSource(ShieldGrantEvent.Kind.class)
    void shieldRebukeAndArcanePulseUseGrantIdentityAndTerminalReason(ShieldGrantEvent.Kind kind) {
        cast("sacred_shield");var sacred=shields.getFirst();
        var event=sacred.event(kind,true,true);exec.onShield(event);exec.onShield(event);
        boolean terminal=kind==ShieldGrantEvent.Kind.EXPIRED || kind==ShieldGrantEvent.Kind.BROKEN;
        assertEquals(terminal?4:0,restored(MP));
        assertEquals(kind==ShieldGrantEvent.Kind.ABSORBED?1:0,hits.size());
        step(.5);cast("arcane_shield");var arcane=shields.getLast();int before=hits.size();
        event=arcane.event(kind,true,false);exec.onShield(event);exec.onShield(event);
        assertEquals(before+(kind==ShieldGrantEvent.Kind.BROKEN?1:0),hits.size());
        assertEquals(kind==ShieldGrantEvent.Kind.ABSORBED?.5:0,exec.poiseReduction(owner.id()));
    }
    @Test void absorbedMeleePulseAndRefundRespectIndependentIcdAndActualAbsorption() {
        cast("sacred_shield");var first=shields.getFirst();
        exec.onShield(first.event(ShieldGrantEvent.Kind.ABSORBED,true,false));assertTrue(hits.isEmpty());
        exec.onShield(first.event(ShieldGrantEvent.Kind.ABSORBED,true,true));
        exec.onShield(first.event(ShieldGrantEvent.Kind.ABSORBED,true,true));assertEquals(1,hits.size());
        assertEquals(8*2*.6,hits.getFirst().damage(),EPS);
        step(1.5);exec.onShield(first.event(ShieldGrantEvent.Kind.ABSORBED,true,true));assertEquals(2,hits.size());
        exec.onShield(first.event(ShieldGrantEvent.Kind.EXPIRED,true,false));assertEquals(4,restored(MP));
        step(10);cast("sacred_shield");exec.onShield(shields.getLast().event(ShieldGrantEvent.Kind.EXPIRED,false,false));
        assertEquals(4,restored(MP));
    }
}

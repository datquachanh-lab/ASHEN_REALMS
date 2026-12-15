package com.ashenrealms.rpg.skills;

import java.util.*;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import com.ashenrealms.rpg.combat.*;
import static com.ashenrealms.rpg.resources.ResourceType.*;
import static com.ashenrealms.rpg.skills.SkillPorts.*;
import static org.junit.jupiter.api.Assertions.*;

class CombatSeamIntegrationTest extends BridgeFixture {
    @Test void realDodgeRefundsReservedWindupAndOpensBlinkAtEightTenths() {
        double initial=pool(owner,STA);
        var heavy=start(owner,"heavy_strike");assertEquals(initial-heavy.quote(),pool(owner,STA));
        assertTrue(life.dodge(owner.session(),false,0));assertEquals(initial-25,pool(owner,STA));
        assertEquals(CastArbiter.State.CANCELLED_DODGE,heavy.state());assertEquals(0,bridge.casts().windupPoiseDr(owner.session()));
        assertEquals(1_500_000_000L,bridge.casts().remaining(owner.id(),"heavy_strike"));
        assertEquals(0,life.lastDodgeNanos(owner.session()).orElseThrow());assertFalse(life.dodge(owner.session(),false,0));
        var ranger=new Actor(owner,"ranger","human",1,100,100,0,Map.of());
        step(.399);assertTrue(life.immuneFrame(owner.session()));step(.001);assertFalse(life.castLocked(owner.session()));
        step(.399);assertTrue(bridge.casts().start(ranger,5,"shadow_step").isEmpty());
        step(.001);assertTrue(bridge.casts().start(ranger,5,"shadow_step").isPresent());assertFalse(life.immuneFrame(owner.session()));
        assertEquals(1,Collections.frequency(applied,Effect.TELEPORT));assertTrue(reports.isEmpty());
    }
    @Test void insufficientRealStaminaPreservesWindupAndLastSuccessfulDodge() {
        assertTrue(life.dodge(owner.session(),false,0));step(2);
        var t=start(owner,"heavy_strike");resources.consume(owner.id(),STA,pool(owner,STA));
        assertFalse(life.dodge(owner.session(),false,0));assertEquals(CastArbiter.State.WINDUP,t.state());
        assertEquals(0,life.lastDodgeNanos(owner.session()).orElseThrow());step(.55);
        assertEquals(CastArbiter.State.COMMITTED,t.state());
    }
    @Test void legacyHitBreaksOnlyVictimWindupAndSettlesHalfEvenOnReplay() {
        var attacker=start(owner,"heavy_strike");double sta=pool(victim,STA);var interrupted=start(victim,"heavy_strike");
        resources.consume(victim.id(),POISE,pool(victim,POISE)-1);
        assertEquals(CombatHits.Outcome.APPLIED,vanilla(victim,1,100));var r=reports.getLast();
        assertEquals(victim.id(),r.targetId());assertEquals(1,r.appliedPoise());assertTrue(r.staggerResult().castInterrupted());
        assertEquals(CastArbiter.State.FIZZLED_STAGGER,interrupted.state());assertEquals(CastArbiter.State.WINDUP,attacker.state());
        assertEquals(sta-interrupted.quote()*.5,pool(victim,STA));assertEquals(2_000_000_000L,bridge.casts().remaining(victim.id(),"heavy_strike"));
        bridge.casts().executor().onHit(r);bridge.casts().commit(interrupted);assertEquals(sta-interrupted.quote()*.5,pool(victim,STA));
    }
    @Test void oneRealParryRiposteAndResolveStackSurviveObserverReplay() {
        aim(target(owner.id()));cast(victim,"counter_stance");
        double sta=pool(victim,STA);assertEquals(CombatHits.Outcome.APPLIED,vanilla(victim,12,0));
        var incoming=reports.stream().filter(r->r.skillId().startsWith("legacy")).findFirst().orElseThrow();
        assertTrue(incoming.parried());assertEquals(3,incoming.appliedHp());
        assertEquals(1,reports.stream().filter(r->r.skillId().equals("counter_stance")).count());
        bridge.casts().executor().onHit(incoming);assertEquals(sta+7.5,pool(victim,STA));assertEquals(.04,bridge.casts().executor().poiseReduction(victim.id()));
        vanilla(victim,12,0);assertFalse(reports.getLast().parried());
    }
    @Test void actualCriticalHitAndTrueBashInterruptReachClassPassivesOnce() {
        aim(target(victim.id()));roll=0;
        resources.consume(owner.id(),STA,12);double before=pool(owner,STA);var cast=cast(owner,"basic_ranger");
        var crit=reports.getLast();assertEquals(cast.id(),crit.castId());assertTrue(crit.crit());
        assertEquals("PHYSICAL",crit.element());assertEquals(before+4,pool(owner,STA));bridge.casts().executor().onHit(crit);assertEquals(before+4,pool(owner,STA));
        var token=start(victim,"heavy_strike");cast(owner,"shield_bash");var bash=reports.getLast();
        assertTrue(bash.castInterrupted());assertFalse(bash.staggerResult().started());assertEquals(CastArbiter.State.FIZZLED_STAGGER,token.state());
        assertEquals(.04,bridge.casts().executor().poiseReduction(owner.id()));bridge.casts().executor().onHit(bash);assertEquals(.04,bridge.casts().executor().poiseReduction(owner.id()));
    }
    @ParameterizedTest @ValueSource(booleans={true,false})
    void actualSacredShieldAbsorptionAndTerminalReturnManaOnce(boolean expire) {
        var mob=spawn(UUID.randomUUID(),1,TargetKind.MOB,500,80);aim(mob);var c=cast(victim,"sacred_shield");
        double mp=pool(victim,MP);double layer=life.shieldTotal(victim.session());
        vanilla(victim,expire?1:layer+1,0);
        assertEquals(1,reports.stream().filter(r->r.castId().equals(c.id()) && r.element().equals("HOLY")).count());
        if (expire) { assertEquals(mp,pool(victim,MP));step(5); }
        assertEquals(mp+4,pool(victim,MP));var terminal=grants.getLast().event();
        assertTrue(terminal.hadAbsorbedAnyHit());assertEquals(expire?ShieldGrantEvent.Kind.EXPIRED:ShieldGrantEvent.Kind.BROKEN,terminal.kind());
        bridge.casts().executor().onShield(terminal);life.shields().sweepExpired(now);assertEquals(mp+4,pool(victim,MP));
    }
    @ParameterizedTest @ValueSource(booleans={true,false})
    void arcanePulseRequiresRealDamageBreak(boolean broken) {
        var mob=spawn(UUID.randomUUID(),1,TargetKind.MOB,500,80);aim(mob);cast(victim,"arcane_shield");
        assertEquals(.5,bridge.casts().executor().poiseReduction(victim.id()));
        if(broken)vanilla(victim,life.shieldTotal(victim.session())+1,0);else step(5);
        assertEquals(broken?1:0,reports.stream().filter(r->r.element().equals("ARCANE")).count());
        assertEquals(0,bridge.casts().executor().poiseReduction(victim.id()));
    }
    @Test void shieldLegacyReturnCapFifoAndEveryTerminalIdentityAreStable() {
        var manager=life.shields();var key=owner.session();
        assertEquals(20,manager.grant(key,new ShieldGrant("first",20,100),100,now));
        assertEquals(25,manager.grant(key,new ShieldGrant("second",60,100),100,now));
        assertEquals(new Absorption(22,0,true),manager.absorb(key,22,now));
        assertEquals(List.of("first","first","second"),grants.stream().map(n->n.event().sourceId()).toList());
        assertEquals(0,manager.grant(key,new ShieldGrant("second",10,100),100,now));
        var replaced=grants.getLast();assertEquals(ShieldGrantEvent.Kind.REPLACED,replaced.event().kind());assertTrue(replaced.event().hadAbsorbedAnyHit());
        manager.sweepExpired(100); manager.sweepExpired(101);assertEquals(ShieldGrantEvent.Kind.EXPIRED,grants.getLast().event().kind());
        assertFalse(grants.getLast().event().hadAbsorbedAnyHit());assertTrue(grants.getLast().grantId()>replaced.grantId());
        manager.grant(key,new ShieldGrant("third",1,100),100,101);manager.clearSession(key);manager.clearSession(key);
        assertEquals(ShieldGrantEvent.Kind.CLEARED,grants.getLast().event().kind());
        assertEquals(4,grants.stream().filter(n->n.event().kind()!=ShieldGrantEvent.Kind.ABSORBED).count());
        assertEquals(grants.size(),grants.stream().map(n->n.event().eventId()).distinct().count());
    }

    @Test void legacyReceivesLiveDefenseModifiersAndShieldEventsSeeCommittedHp() {
        cast(victim,"mountain_stance");
        life.grantShield(victim.session(),new ShieldGrant("test-layer",2,3_000_000_000L));
        double before=pool(victim,HP);List<Double> observed=new ArrayList<>();
        var detach=life.shields().observe(n -> observed.add(pool(victim,HP)));
        vanilla(victim,10,0);detach.run();
        assertEquals(before-6,pool(victim,HP));assertEquals(List.of(before-6,before-6),observed);
    }
    @Test void callbackOfRetiredSessionCannotSpendAReconnectedPlayersResources() {
        double before=pool(owner,STA);var token=start(owner,"heavy_strike");
        life.quit(owner.session());assertEquals(CastArbiter.State.INVALIDATED,token.state());
        assertEquals(before,pool(owner,STA));step(1);assertTrue(reports.isEmpty());
        assertTrue(life.lastDodgeNanos(owner.session()).isEmpty());
    }

    @Test void oneHopBondUsesBothRealResourcePoolsAndDoesNotConsumeGuardianPoise() {
        Life warden=player();
        party.add(playerView((CombatTarget.PlayerTarget)target(victim.id())));cast(warden,"guardian_bond");
        double guardianHp=pool(warden,HP),victimHp=pool(victim,HP),guardianPoise=pool(warden,POISE);
        aim(target(victim.id()));cast(owner,"basic_vanguard");
        double original=10*1.25*.72;
        assertEquals(original*.25,guardianHp-pool(warden,HP),1e-9);
        assertEquals(original*.75,victimHp-pool(victim,HP),1e-9);
        assertEquals(guardianPoise,pool(warden,POISE));assertEquals(2,reports.size());
        assertEquals("redirected_bond",reports.getFirst().skillId());
        assertEquals(victim.id(),reports.getLast().targetId());
    }
}

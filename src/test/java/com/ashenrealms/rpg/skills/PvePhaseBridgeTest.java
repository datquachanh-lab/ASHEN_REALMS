package com.ashenrealms.rpg.skills;

import java.util.*;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.*;
import com.ashenrealms.rpg.combat.*;
import static com.ashenrealms.rpg.skills.SkillPorts.*;
import static com.ashenrealms.rpg.combat.CombatTarget.*;
import static com.ashenrealms.rpg.resources.ResourceType.*;
import static org.junit.jupiter.api.Assertions.*;

class PvePhaseBridgeTest extends BridgeFixture {
    @ParameterizedTest @EnumSource(TargetKind.class)
    void sameSkillRoutesHpAndPoiseToOnlyTheSelectedPool(TargetKind kind) {
        CombatTarget t=kind==TargetKind.PLAYER?target(victim.id()):spawn(UUID.randomUUID(),1,kind,100,5);
        aim(t);double hp=pool(victim,HP);var c=cast(owner,"shield_bash");
        HitReport r=reports.getFirst(); assertEquals(c.id(),r.castId());assertEquals(kind,r.targetKind());
        assertEquals("PHYSICAL",r.element());assertEquals(15.75,r.appliedHp(),1e-9);
        if(t instanceof NonPlayerTarget mob) {
            var state=registry.snapshot(mob).orElseThrow();assertEquals(84.25,state.hp(),1e-9);
            assertEquals(5,r.appliedPoise());assertEquals(kind==TargetKind.BOSS?2_000_000_000L:1_500_000_000L,r.staggerResult().durationNanos());
            assertEquals(kind==TargetKind.BOSS?.15:0,state.vulnerability());assertEquals(hp,pool(victim,HP));
            assertFalse(resources.hasActiveEntry(mob.id()));assertNull(lifeOf(mob.id()));
        } else assertEquals(hp-r.appliedHp(),pool(victim,HP),1e-9);
    }
    @Test void policyAndDistanceThenUuidOrderingPrecedeCap() {
        String w=realm.toString();
        var a=new NonPlayerTarget(new UUID(0,1),w,1,TargetKind.MOB);
        var b=new NonPlayerTarget(new UUID(0,2),w,1,TargetKind.BOSS);
        var p=target(victim.id());
        var far=new CombatCandidate(p,4,false,false,false,false,true,false,true,true,true);
        var ca=new CombatCandidate(a,2,false,false,false,false,false,false,true,true,true);
        var cb=new CombatCandidate(b,2,false,false,false,false,false,false,true,true,true);
        var input=new ArrayList<>(List.of(cb,far,ca,ca));
        for(int flag=0;flag<8;flag++) input.add(new CombatCandidate(p,0,flag==0,flag==1,flag==2,flag==3,
                false,flag!=4,flag!=5,flag!=6,flag!=7));
        assertEquals(List.of(ca,cb),CombatCandidate.select(input,w,2,t->true));
        assertEquals(List.of(ca,cb,far),CombatCandidate.select(input,w,9,t->true));
        assertThrows(IllegalArgumentException.class,()->new NonPlayerTarget(a.id(),w,2,TargetKind.PLAYER));
    }
    @ParameterizedTest @CsvSource({"arcane_bolt,28","precise_shot,42"})
    void flightRevalidatesContactAtTheExactArrivalTime(String id,int speed) {
        var m=spawn(UUID.randomUUID(),1,TargetKind.MOB,500,100);aim(m);range=speed/2.;
        cast(owner,id);step(.499);assertTrue(reports.isEmpty());step(.001);
        assertEquals(1,reports.size());assertEquals(SkillPhase.Kind.PROJECTILE,reports.getFirst().phaseKind());
    }
    @ParameterizedTest @ValueSource(strings={"despawn","generation","targetWorld","killed","casterQuit","casterWorld","casterDeath","line","collision","safe"})
    void pendingProjectileCannotMutateAnInvalidatedTarget(String why) {
        var m=spawn(UUID.randomUUID(),1,TargetKind.MOB,500,100);aim(m);range=14;cast(owner,"arcane_bolt");
        switch(why) {
            case "despawn" -> registry.despawn(m);
            case "generation" -> aim(spawn(m.id(),2,TargetKind.MOB,500,100));
            case "targetWorld" -> identities.put(m.id(),new NonPlayerTarget(m.id(),UUID.randomUUID().toString(),2,m.kind()));
            case "killed" -> mobs.apply(m,500,0,false);case "casterQuit" -> life.quit(owner.session());
            case "casterDeath" -> life.claim(owner.session());
            case "casterWorld" -> lives.put(owner.id(),new Life(owner.session(),2,UUID.randomUUID()));
            case "line" -> los=false;case "collision" -> collision=false;case "safe" -> safe=true;
        }
        step(.5);assertTrue(reports.isEmpty());
        assertEquals(why.equals("killed")?0:500,registry.snapshot((NonPlayerTarget)target(m.id())).map(NonPlayerCombatRegistry.Snapshot::hp).orElse(500.));
    }
    @Test void dotAndWavesCheckCurrentPolicySkipLagAndRejectReplacementGeneration() {
        var m=spawn(UUID.randomUUID(),1,TargetKind.BOSS,500,500);aim(m);roll=0;
        cast(owner,"flame_burst");step(1);var dot=reports.getLast();
        assertEquals(SkillPhase.Kind.DOT,dot.phaseKind());assertFalse(dot.crit());assertEquals(0,dot.appliedPoise());
        safe=true;step(1);assertEquals(2,reports.size());safe=false;step(1);assertEquals(3,reports.size());
        cast(owner,"rain_of_arrows");step(1.5);var wave=reports.getLast();assertEquals(2,wave.impactId().ordinal());
        assertEquals(SkillPhase.Kind.GROUND_HIT,wave.phaseKind());assertEquals(4,reports.size());
        var next=spawn(m.id(),2,TargetKind.BOSS,500,500);aim(next);step(.5);assertEquals(4,reports.size());
        assertEquals(500,registry.snapshot(next).orElseThrow().hp());
    }
    @Test void claimedImpactOwnsFilteredEvadedAndDuplicateVanillaEvents() {
        var t=(PlayerTarget)target(victim.id());aim(t);var c=cast(owner,"basic_ranger");var first=reports.getFirst();
        var packet=new Impact(first.impactId(),c,playerView(t),"PHYSICAL",30,30,false,8,true,true,false);
        double hp=pool(victim,HP);var repeat=bridge.resolve(packet);
        assertTrue(repeat.cancelVanilla());assertFalse(repeat.committed());assertEquals(hp,pool(victim,HP));
        var throughHits=hits.hit(victim.session(),packet,new CombatHits.Policy(true,false,true,false,true));
        assertTrue(throughHits.blockedOrFiltered());assertEquals(hp,pool(victim,HP));assertEquals(1,reports.size());
        var ticket=bridge.ownership(c).orElseThrow();
        var key=new HitReport.ImpactId(c.id(),SkillPhase.Kind.PROJECTILE,1,victim.id());
        packet=new Impact(key,c,playerView(t),"PHYSICAL",30,30,false,8,true,true,false);
        safe=true;var filtered=bridge.resolve(packet);assertTrue(filtered.cancelVanilla());assertFalse(filtered.committed());
        safe=false;assertTrue(life.dodge(victim.session(),false,0));step(1);cast(owner,"basic_ranger");
        // A different player still inside the real iframe owns the filtered damage.
        var fresh=player();aim(target(fresh.id()));assertTrue(life.dodge(fresh.session(),false,0));
        step(0);cast(victim,"basic_ranger");assertTrue(reports.getLast().evaded());
        bridge.clearSession(owner);assertTrue(ticket.cancelVanilla(key));assertTrue(bridge.ownership(c).isEmpty());
        var other=new Cast(UUID.randomUUID(),c.actor(),c.skill());
        assertFalse(bridge.resolve(new Impact(key,other,playerView(t),"PHYSICAL",1,1,false,0,true,true,false)).cancelVanilla());
    }
    @Test void mobDrBossConversionSlowCapsSaturationAndRecoveryUseActualKind() {
        for(TargetKind kind:List.of(TargetKind.MOB,TargetKind.BOSS)) {
            var m=spawn(UUID.randomUUID(),1,kind,30,60);
            for(int i=0;i<4;i++) {
                var cc=mobs.control(m,new CcInput(i%2==0?CcInput.Kind.HARD_CC:CcInput.Kind.ROOT,1_000_000_000L,false,0,10));
                assertEquals(kind==TargetKind.BOSS || i==3?0:1_000_000_000L>>i,cc.effectiveDuration());
                assertEquals(kind==TargetKind.BOSS?10:0,cc.convertedPoiseDamage());
            }
            var kb=mobs.control(m,new CcInput(CcInput.Kind.KNOCKBACK,1,false,0,10));
            assertEquals(kind==TargetKind.BOSS?10:0,kb.convertedPoiseDamage());
            mobs.control(m,new CcInput(CcInput.Kind.SLOW,4_000_000_000L,false,.9,0));
            assertEquals(kind==TargetKind.BOSS?.30:.50,registry.snapshot(m).orElseThrow().slow());
            registry.casting(m,true);var broken=mobs.apply(m,0,100,true);
            assertTrue(broken.stagger().castInterrupted());assertEquals(0,registry.snapshot(m).orElseThrow().poise());
            step(kind==TargetKind.BOSS?2:1.5);assertEquals(60,registry.snapshot(m).orElseThrow().poise());
            assertEquals(30,mobs.apply(m,100,0,false).hp());assertEquals(0,mobs.apply(m,100,0,false).hp());assertFalse(registry.alive(m));
        }
    }

    @Test void bossKeepsTrapMarksWhileMobBashInterruptIsIndependentOfStunDr() {
        var boss=spawn(UUID.randomUUID(),1,TargetKind.BOSS,500,100);
        aim(boss);cast(owner,"hunter_trap");step(.6);
        assertEquals(1,bridge.casts().executor().effects().strongest(boss.id(),"trapped"));
        assertEquals(.15,bridge.casts().executor().effects().strongest(boss.id(),"exposed"));
        assertFalse(registry.snapshot(boss).orElseThrow().rooted());
        assertEquals(60,registry.snapshot(boss).orElseThrow().poise());
        var mob=spawn(UUID.randomUUID(),1,TargetKind.MOB,500,500);
        for(int n=0;n<3;n++) mobs.control(mob,new CcInput(CcInput.Kind.ROOT,100,false,0,0));
        registry.casting(mob,true);aim(mob);cast(owner,"shield_bash");
        assertTrue(reports.getLast().castInterrupted());assertFalse(registry.snapshot(mob).orElseThrow().stunned());
    }
    @Test void aLiveGroundContactLeavingWorldDelegatesUnmanagedEventAndNeverChargesHp() {
        var t=(PlayerTarget)target(victim.id());aim(t);var c=cast(owner,"basic_vanguard");double before=pool(victim,HP);
        var packet=new Impact(new HitReport.ImpactId(c.id(),SkillPhase.Kind.MELEE,1,t.id()),c,playerView(t),
                "PHYSICAL",30,30,false,8,true,true,false);
        var ticket=bridge.ownership(c).orElseThrow();
        inWorld=false;assertFalse(bridge.resolve(packet).cancelVanilla());assertFalse(ticket.cancelVanilla(packet.id()));assertFalse(bridge.resolve(packet).cancelVanilla());
        assertEquals(before,pool(victim,HP));
    }
}

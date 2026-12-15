package com.ashenrealms.rpg.skills;

import java.util.*;
import java.util.stream.*;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.*;
import static com.ashenrealms.rpg.skills.SkillPorts.*;
import static com.ashenrealms.rpg.skills.SkillPhase.Kind.*;
import static com.ashenrealms.rpg.skills.SkillDefinition.Resource.*;
import static org.junit.jupiter.api.Assertions.*;

class ClassKitsTest extends KitFixture {
    static Stream<Arguments> profiles() {
        return CATALOG.definitions().stream().filter(s->s.slot()!=6).sorted(Comparator.comparing(SkillDefinition::id))
                .flatMap(s->Stream.of(5,25,50).flatMap(level->Stream.of(false,true).map(crit->Arguments.of(s.id(),level,crit))));
    }
    @ParameterizedTest @MethodSource("profiles")
    void classKitAtThreeLevelsAndTwoRolls(String id,int level,boolean critical) {
        Actor a=forSkill(id,level); roll=critical?0:.999;
        Cast c=cast(a,id); SkillDefinition s=c.skill();
        int count=s.hits(); double damage=0;
        switch(s.behavior()) {
            case IRON_WALL -> {
                assertEquals(22,s.baseCost()); assertEquals(.35,effect(Effect.DR).value()); assertEquals(1,effects(Effect.TAUNT));
                assertEquals(1,effects(Effect.KB_IMMUNE)); count=0;
            }
            case COUNTER_STANCE -> {
                assertTrue(hits.isEmpty()); assertEquals(0,parry(owner,false,false,false));
                assertEquals(0,parry(owner,true,true,false)); assertEquals(0,parry(owner,true,false,true));
                assertEquals(.75,parry(owner,true,false,false)); assertEquals(7.5,restored(STA));
                assertEquals(1,effect(Effect.STAGGER).seconds()); assertEquals(0,parry(owner,true,false,false));
            }
            case HEALING_LIGHT -> { assertEquals(s.primaryPowerAtLevel(level)*2*1.4*1.04,effect(Effect.HEAL).value(),EPS); count=0; }
            case SACRED_SHIELD -> { assertEquals(Math.min(450,s.primaryPowerAtLevel(level)*2*1.3*1.04),shields.getFirst().amount(),EPS); count=0; }
            case ARCANE_SHIELD -> {
                assertEquals(54,shields.getFirst().amount()); assertEquals(.5,exec.poiseReduction(owner.id()));
                exec.onShield(shields.getFirst().event(ShieldGrantEvent.Kind.BROKEN,true,false));
                assertEquals(0,exec.poiseReduction(owner.id()));
            }
            case GUARDIAN_BOND -> { for(int i=0;i<8;i++) step(1); assertEquals(8,effects(Effect.HEAL)); count=0; }
            case SHADOW_STEP -> { assertEquals(1,effects(Effect.TELEPORT)); count=0; }
            case METEOR_FALL -> {
                assertTrue(hits.isEmpty()); step(.8); for(int i=0;i<4;i++) step(1);
                assertEquals(1,effects(Effect.STUN)); count=5;
            }
            case FLAME_BURST -> {
                for(int i=0;i<3;i++) step(1); count=4;
                assertEquals(.20*hits.getFirst().nonCritDamage(),hits.stream().skip(1).mapToDouble(Impact::damage).sum(),EPS);
            }
            case RAIN_OF_ARROWS -> { for(int i=0;i<7;i++) step(.5); assertEquals(7,effects(Effect.SLOW)); }
            case DIVINE_SANCTUARY -> { for(int i=0;i<6;i++) step(1); assertEquals(6,effects(Effect.HEAL)); }
            case HUNTER_TRAP -> { step(.599); assertTrue(hits.isEmpty());step(.001);assertEquals(1,effects(Effect.EXPOSED)); }
            case PURIFYING_WAVE -> { assertEquals(1.5,effect(Effect.KNOCKBACK).value()); assertEquals(1,effects(Effect.HEAL)); }
            case UNBREAKABLE -> { assertEquals(250,shields.getFirst().amount()); assertEquals(1,effects(Effect.POISE_IMMUNE)); }
            case BASIC_WARDEN -> assertEquals(3,restored(MP));
            case HEAVY_STRIKE -> assertEquals(-.15,effect(Effect.DEF).value());
            case SHIELD_BASH -> { assertEquals(1.2,effect(Effect.STUN).seconds()); assertTrue(hits.getFirst().interruptCast()); }
            default -> {}
        }
        assertEquals(count,hits.size(),id);
        for (Impact i:hits) {
            assertEquals(i.id().phase()!=DOT && critical,i.crit());
            if (i.id().phase()==DOT) { assertEquals(0,i.poise()); assertFalse(i.canDodge()); assertFalse(i.canParry()); continue; }
            var phase=s.phases().stream().filter(p->p.kind()==i.id().phase()).findFirst().orElseThrow();
            assertEquals(phase.appliesPoise()?s.basePoise()*(1+.03*(level-1)):0,i.poise(),EPS);
            double base=s.slot()==1 ? (level==5?13:level==25?18:30) : s.basePower()*(1+(id.equals("arcane_shield")?.03:.05)*(level-1));
            damage=base*(1+.025*a.stat(s.scalingStat()))*s.multiplier();
            assertEquals(damage*(critical?1.5:1),i.damage(),EPS,id);
        }
        assertEquals(count==0?0:hits.stream().filter(i->i.id().phase()!=DOT).count(),rollCount);
        assertTrue(holds.isEmpty()); assertEquals(s.baseCost()==0?0:1,charges.size());
    }
    @Test void orderedCleaveUsesAbsoluteSecondaryAndWardenIcdIsIndependentOfCadence() {
        foes.add(target(UUID.randomUUID(),mob.kind(),1)); foes.add(target(UUID.randomUUID(),mob.kind(),1)); foes.add(foes.getFirst());
        cast("basic_vanguard"); assertEquals(3,hits.size());
        assertEquals(hits.getFirst().damage()*.40/.72,hits.get(2).damage(),EPS);
        var w=forSkill("basic_warden",5); step(2);
        cast(w,"basic_warden"); step(1.1); cast(w,"basic_warden"); assertEquals(3,restored(MP));
        step(1.1); cast(w,"basic_warden"); assertEquals(6,restored(MP));
    }
    @Test void flightChecksCurrentDefenseAndLagSkipsMissedWaves() {
        distance=14; cast("arcane_bolt"); assertTrue(hits.isEmpty());
        foes.set(0,new Target(mob.id(),mob.kind(),"human",0,150,1000,1,1)); step(.5);
        assertEquals(12*1.2*1.5*1.35*.5,hits.getFirst().damage(),EPS);
        cast("rain_of_arrows"); step(1.5);
        assertEquals(2,hits.size()); assertEquals(2,hits.getLast().id().ordinal());
        step(.5); assertEquals(3,hits.size());
        arb.clearSession(owner); step(2); assertEquals(3,hits.size());
    }
    @Test void heavyStrikeAddsStunBonusAndWaveCleansTwoOldestOnly() {
        stun=true; var c=cast("heavy_strike");
        assertEquals(14*1.2*1.25*1.7*1.2,hits.getFirst().damage(),EPS);
        for(String n:List.of("first","second","third")) exec.effects().buff(ActiveEffectRegistry.key(c,owner.id(),
                ActiveEffectRegistry.Kind.MARK,n),1,9,true);
        step(.5);cast("purifying_wave");assertEquals(List.of("first","second"),removed);
        exec.effects().buff(ActiveEffectRegistry.key(c,owner.id(),ActiveEffectRegistry.Kind.MARK,"fourth"),1,9,true);
        assertEquals(1,exec.effects().strongest(owner.id(),"third"));assertEquals(0,exec.effects().strongest(owner.id(),"fourth"));
    }

    @Test void bossTrapConvertsRootAndKeepsSeparateTrappedAndCriticalBonuses() {
        foes.set(0,target(mob.id(),com.ashenrealms.rpg.combat.TargetKind.BOSS,1));
        cast("hunter_trap");step(.6);
        assertEquals(1,effects(Effect.BOSS_POISE));assertEquals(0,effects(Effect.ROOT));
        assertEquals(1,effects(Effect.TRAPPED));assertEquals(1,effects(Effect.EXPOSED));
        cast("precise_shot");assertEquals(15*1.2*1.75*1.85*1.2,hits.getLast().damage(),EPS);
        roll=0;cast("basic_ranger");assertEquals(13*1.75*.8*1.5*1.15,hits.getLast().damage(),EPS);
    }
    @Test void volleySharesEachArrowsRollAcrossItsContactsAndTreatsOtherArrowsIndependently() {
        foes.add(target(UUID.randomUUID(),mob.kind(),1));
        rolls.addAll(List.of(0.,.99,.99,0.,0.));cast("rapid_volley");
        assertEquals(5,rollCount);assertEquals(10,hits.size());
        for(int n=0;n<5;n++) assertEquals(hits.get(n*2).crit(),hits.get(n*2+1).crit());
        assertEquals(4,restored(STA));
    }
    @Test void expiredBuffDuringWindupDoesNotChangeOffensiveSnapshotAndResourcesCanRejectEveryKit() {
        cast("human_resolve"); step(4.9); cast("heavy_strike");
        assertEquals(14*1.2*1.25*1.7*1.08,hits.getLast().damage(),EPS);
        for(var s:CATALOG.definitions()) {
            if(s.baseCost()==0)continue;
            var empty=new KitFixture();empty.denied=true;
            assertTrue(empty.arb.start(empty.forSkill(s.id(),25),s.slot(),s.id()).isEmpty(),s.id());
            assertTrue(empty.hits.isEmpty());assertTrue(empty.applied.isEmpty());assertTrue(empty.holds.isEmpty());
        }
    }
    @Test void defensiveLayersRespectBothSignedCaps() {
        var c=cast("mountain_stance");
        var victim=target(owner.id(),mob.kind(),1);
        foes.clear();foes.add(victim);
        var attacker=new Life(new com.ashenrealms.rpg.combat.SessionKey(UUID.randomUUID(),1),1,realm);
        lives.put(attacker.id(),attacker);Actor ranger=actor(attacker,"ranger","human",5);
        for(String name:List.of("wall","sanctuary")) exec.effects().buff(ActiveEffectRegistry.key(c,owner.id(),
                ActiveEffectRegistry.Kind.TEMP_BUFF,name),.6,10,false);
        cast(ranger,"basic_ranger");assertEquals(13*1.75*.8*.35,hits.getLast().damage(),EPS);
        exec.effects().buff(ActiveEffectRegistry.key(c,owner.id(),ActiveEffectRegistry.Kind.TEMP_BUFF,"unbreakable"),.35,10,false);
        step(1);cast(ranger,"basic_ranger");assertEquals(13*1.75*.8*.25,hits.getLast().damage(),EPS);
    }

    @Test void replacementTrapMustArmAgainAndOldLifeCannotDeliverAProjectile() {
        foes.clear();cast("hunter_trap");step(14);cast("hunter_trap");foes.add(mob);
        step(.599);assertTrue(hits.isEmpty());step(.001);assertEquals(1,hits.size());
        step(1);distance=14;cast("arcane_bolt");arb.clearSession(owner);
        lives.put(owner.id(),new Life(owner.session(),owner.generation()+1,realm));
        step(.5);assertEquals(1,hits.size());assertEquals(0,exec.effects().strongest(mob.id(),"arcane-mark"));
    }
}

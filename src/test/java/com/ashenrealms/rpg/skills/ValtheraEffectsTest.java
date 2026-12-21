package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.stats.DamageType;
import com.ashenrealms.rpg.world.valthera.Valthera;
import java.util.*;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.EnumSource;
import static com.ashenrealms.rpg.resources.ResourceType.*;
import static com.ashenrealms.rpg.skills.SkillPorts.*;
import static com.ashenrealms.rpg.skills.ValtheraEffects.Status.*;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraEffectsTest extends BridgeFixture {
    final UUID mob=UUID.randomUUID();
    final ActiveEffectRegistry effects=bridge.casts().executor().effects();
    ValtheraEffects.Push strike(ValtheraEffects.Status status) {
        return ValtheraEffects.strike(bridge,hits,victim,mob,status,20,4,1,DamageType.PHYSICAL,false,
                ()->new CombatHits.Policy(inWorld,safe,false,false,false));
    }
    @Test void allTwentyFourSkillsMap() throws Exception {
        var rules=Valthera.load();
        var found=EnumSet.noneOf(ValtheraEffects.Status.class);
        for(var m:rules.registry().values()) if(m.tier()==Valthera.Tier.NORMAL || m.tier()==Valthera.Tier.ELITE)
            for(var move:rules.behaviour(m.id()).moves()) found.add(parse(move.status()));
        assertEquals(EnumSet.complementOf(EnumSet.of(PISTON_PULL)),found);
        var mines=new com.ashenrealms.rpg.world.valthera.Khazrund(com.ashenrealms.rpg.world.TowerBestiary.load());
        var hook=mines.style("khazdrumm_clockwork_sovereign").moves().stream()
                .filter(move->move.clip().equals("piston_hook_pull")).findFirst().orElseThrow();
        assertEquals(PISTON_PULL,parse(hook.status()));
        found.add(parse(hook.status()));
        assertEquals(EnumSet.allOf(ValtheraEffects.Status.class),found);
        assertThrows(IllegalArgumentException.class,()->parse("unknown"));
    }
    @Test void pistonHookPullsOnlyOnConfirmedHit(){
        assertTrue(life.dodge(victim.session(),false,0));
        assertEquals(0,strike(PISTON_PULL).horizontal());
        assertTrue(reports.getLast().evaded());
        step(1);
        var push=strike(PISTON_PULL);
        assertTrue(reports.getLast().landed());
        assertEquals(-.65,push.horizontal());
        assertEquals(.12,push.vertical());
    }
    @Test void evadeAndParry() {
        assertTrue(life.dodge(victim.session(),false,0));
        strike(STUN);
        assertTrue(reports.getLast().evaded());
        assertFalse(bridge.stunned(victim.id()));
        step(1);
        aim(target(owner.id()));
        cast(victim,"counter_stance");
        strike(BLEED);
        assertTrue(reports.stream().anyMatch(r->mob.equals(r.sourceId()) && r.parried()));
        step(.5);
        assertTrue(reports.stream().noneMatch(r->r.phaseKind()==SkillPhase.Kind.DOT));
    }
    @Test void shieldAbsorbedHitAndImmuneControl() {
        cast(victim,"sacred_shield");
        strike(ROOT);
        assertEquals(0,reports.getLast().appliedHp());
        assertEquals(0,effects.strongest(victim.id(),"control-ROOT"));
        step(12);
        effects.buff(new ActiveEffectRegistry.Key(victim,victim.id(),ActiveEffectRegistry.Kind.TEMP_BUFF,"cc-immune"),1,3,false);
        assertEquals(0,strike(UP).vertical());
        strike(STUN);
        assertFalse(bridge.stunned(victim.id()));
        assertTrue(reports.getLast().appliedHp()>0);
    }
    @Test void bondDoesNotSpreadDebuff() {
        party.add(playerView((CombatTarget.PlayerTarget)target(victim.id())));
        cast(owner,"guardian_bond");
        strike(HEAVY_BREAK);
        assertTrue(reports.stream().anyMatch(r->r.targetId().equals(owner.id()) && r.skillId().equals("legacy_BOND")));
        assertEquals(.15,effects.strongest(victim.id(),"def-down"));
        assertEquals(0,effects.strongest(owner.id(),"def-down"));
        step(5);
        assertEquals(0,effects.strongest(victim.id(),"def-down"));
    }
    @Test void rootAndCleanse() {
        strike(ROOT);
        assertEquals(1_200_000_000L,life.peekStatus(victim.session(),now).rootRemainingNanos());
        assertFalse(life.dodge(victim.session(),false,0));
        party.add(playerView((CombatTarget.PlayerTarget)target(victim.id())));
        cast(owner,"purifying_wave");
        assertEquals(0,life.peekStatus(victim.session(),now).rootRemainingNanos());
        strike(STUN);
        assertFalse(bridge.stunned(victim.id()));
    }
    @Test void stunDiminishesAndExpires() {
        strike(STUN);
        assertTrue(bridge.stunned(victim.id()));
        step(.8);
        assertFalse(bridge.stunned(victim.id()));
        strike(STUN);
        assertEquals(400_000_000L,life.peekStatus(victim.session(),now).stunRemainingNanos());
    }
    @Test void stunPreventsNewCastsWithoutChargingButRootStillAllowsThem() {
        var actor=new Actor(victim,"vanguard","human",1,100,100,0,Map.of());
        double before=pool(victim,STA);
        strike(STUN);
        assertTrue(bridge.casts().start(actor,KitFixture.CATALOG.get("heavy_strike").slot(),"heavy_strike").isEmpty());
        assertEquals(before,pool(victim,STA));
        step(.8);
        strike(ROOT);
        assertTrue(bridge.casts().start(actor,KitFixture.CATALOG.get("heavy_strike").slot(),"heavy_strike").isPresent());
    }
    @Test void crushAppliesExtraPoiseOnlyOnce() {
        double before=pool(victim,POISE);
        strike(CRUSH);
        assertEquals(6,before-pool(victim,POISE),1e-8);
        assertEquals(1,reports.size());
    }
    @Test void staleReportCannotAffectReplacementLife() {
        hits.observe(r->lives.put(victim.id(),new Life(victim.session(),2,realm)));
        assertEquals(0,strike(SHOVE).horizontal());
        assertEquals(0,effects.strongest(victim.id(),"control-STAGGER"));
    }
    @Test void piercingUsesTheCurrentArmorAndDoesNotMutateLaterHits() {
        var local=new CombatHits(life,resources,new CombatHits.Hooks() {
            public com.ashenrealms.rpg.stats.DamageInput.Armor armor(SessionKey k) {
                return new com.ashenrealms.rpg.stats.DamageInput.Armor(50,0,0,0);
            }
            public void lethal(SessionKey k,boolean exempt) { fail(); }
        });
        local.observe(reports::add);
        for (var status:List.of(PIERCE,NONE))
            ValtheraEffects.strike(bridge,local,victim,mob,status,20,20,1,DamageType.PHYSICAL,true,
                    ()->new CombatHits.Policy(true,false,false,false,false));
        assertEquals(16,reports.getFirst().appliedHp(),1e-8);
        assertEquals(15,reports.getLast().appliedHp(),1e-8);
    }
    @Test void noReplayAcrossLife() {
        strike(POISON);
        var next=new Life(victim.session(),victim.generation()+1,realm);
        lives.put(victim.id(),next);
        step(.5);
        strike(WEAKEN);
        assertEquals(1,reports.size());
        assertEquals(0,effects.strongest(victim.id(),"valthera-weaken"));
    }
    @Test void safeZoneEndsScheduledDamage() {
        strike(HEAVY_BLEED);
        safe=true;
        step(.5);
        safe=false;
        step(.5);
        assertEquals(1,reports.size());
    }
    @Test void deathCannotScheduleAfterLethal() {
        resources.consume(victim.id(),HP,pool(victim,HP)-1);
        strike(POISON);
        assertFalse(life.alive(victim.session()));
        step(.5);
        assertEquals(1,reports.size());
    }
    @ParameterizedTest @EnumSource(value=ValtheraEffects.Status.class,names={"BLEED","BLEED_SHORT","BLEED_LONG","HEAVY_BLEED","SNIPE","POISON"})
    void timedPulses(ValtheraEffects.Status status) {
        strike(status);
        double poise=pool(victim,POISE);
        for(int i=0;i<10;i++) step(.5);
        int expected=switch(status){case BLEED_SHORT->5;case BLEED_LONG->7;case HEAVY_BLEED->8;default->6;};
        assertEquals(expected+1,reports.size());
        assertEquals(poise,pool(victim,POISE));
        assertTrue(reports.stream().allMatch(r->r.sourceId().equals(mob) && r.targetId().equals(victim.id())));
    }
    @Test void refreshDoesNotStackAndCleanseStopsTicks() {
        strike(BLEED);
        strike(BLEED);
        step(.5);
        assertEquals(3,reports.size());
        assertEquals(List.of("valthera-bleed"),effects.cleanse(victim.id(),1));
        step(.5);
        assertEquals(3,reports.size());
    }
    @Test void slowAndPush() {
        strike(HEAVY_SLOW);
        strike(SLOW_ARROW);
        assertEquals(.30,bridge.casts().executor().strongestSlow(victim.id()));
        step(3);
        assertEquals(0,bridge.casts().executor().strongestSlow(victim.id()));
        assertTrue(strike(HEAVY_PUSH).horizontal()>strike(PUSH).horizontal());
        assertTrue(strike(UP).vertical()>0);
    }
    @Test void weakenAffectsCastSnapshot() {
        strike(WEAKEN);
        var c=start(victim,"heavy_strike").cast();
        assertEquals(-.1,bridge.casts().executor().snapshot(c).outgoing());
        step(4);
        assertEquals(0,bridge.casts().executor().snapshot(c).outgoing());
    }
    @Test void healReductionExpires() {
        resources.consume(victim.id(),HP,60);
        strike(WOUND);
        var c=cast(victim,"healing_light");
        resources.consume(victim.id(),HP,25);
        double before=pool(victim,HP);
        bridge.effect(c,victim.id(),Effect.HEAL,10,0);
        assertEquals(before+8.5,pool(victim,HP),1e-8);
        step(3);
        assertEquals(0,effects.strongest(victim.id(),"valthera-wound"));
    }
}

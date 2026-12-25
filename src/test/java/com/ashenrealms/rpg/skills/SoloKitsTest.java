package com.ashenrealms.rpg.skills;

import java.util.*;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import static com.ashenrealms.rpg.skills.SkillPorts.*;
import static com.ashenrealms.rpg.combat.TargetKind.*;
import static org.junit.jupiter.api.Assertions.*;

class SoloKitsTest extends KitFixture {
    @ParameterizedTest @ValueSource(strings={"healing_light","sacred_shield","purifying_wave","guardian_bond","divine_sanctuary","celestial_blessing"})
    void soloFallbacksNeverTouchStranger(String id) {
        var stranger=target(UUID.randomUUID(),PLAYER,.1);party.add(stranger);
        var c=cast(id);
        switch(id) {
            case "sacred_shield" -> {exec.onShield(shields.getFirst().event(ShieldGrantEvent.Kind.ABSORBED,true,true));
                assertEquals(9.6,hits.getFirst().damage(),EPS);assertEquals("HOLY",hits.getFirst().element());}
            case "guardian_bond" -> {assertTrue(exec.redirect(owner.id(),100,false).isEmpty());
                assertEquals(.2,exec.poiseReduction(owner.id()));for(int i=0;i<8;i++)step(1);assertEquals(8,effects(Effect.HEAL));}
            case "divine_sanctuary" -> {for(int i=0;i<6;i++) step(1); assertEquals(6,hits.size());
                assertEquals(6,effects(Effect.HEAL));assertEquals(6,effects(Effect.KB_IMMUNE));assertEquals(.20,effect(Effect.SLOW).value());}
            case "purifying_wave" -> {assertEquals(1,hits.size());assertEquals(1,effects(Effect.CLEANSE_IMMUNE));}
            case "celestial_blessing" -> assertEquals(78,shields.getFirst().amount());
            case "healing_light" -> assertEquals(18*1.12*2*1.4*1.04,effect(Effect.HEAL).value(),EPS);
        }
        assertTrue(applied.stream().noneMatch(x->x.target().equals(stranger.id())));
        assertTrue(shields.stream().allMatch(x->x.target().equals(c.life().id())));
        assertTrue(hits.stream().allMatch(x->x.target().id().equals(mob.id())));
    }
    Life friend(UUID id) {
        Life life=new Life(new com.ashenrealms.rpg.combat.SessionKey(id,1),1,realm);
        lives.put(id,life);return life;
    }
    @ParameterizedTest @ValueSource(booleans={false,true})
    void bondIsOneHopRejectsCyclesAndBreaksAtEitherBoundary(boolean health) {
        var ally=friend(UUID.randomUUID());partyOn=true;party.add(target(ally.id(),PLAYER,1));cast("guardian_bond");
        var split=exec.redirect(ally.id(),80,false).orElseThrow();
        assertEquals(owner.id(),split.warden());assertEquals(60,split.retained());assertEquals(20,split.redirected());
        assertTrue(exec.redirect(ally.id(),80,true).isEmpty());
        party.clear();party.add(target(owner.id(),PLAYER,1));
        cast(actor(ally,"warden","human",5),"guardian_bond");assertTrue(exec.redirect(owner.id(),80,false).isEmpty());
        var third=friend(UUID.randomUUID());party.clear();party.add(target(ally.id(),PLAYER,1));
        cast(actor(third,"warden","human",5),"guardian_bond");
        assertEquals(owner.id(),exec.redirect(ally.id(),80,false).orElseThrow().warden());
        distance=16;hp=.20;assertTrue(exec.redirect(ally.id(),1,false).isPresent());
        if(health)hp=.199;else distance=16.01;
        assertTrue(exec.redirect(ally.id(),1,false).isEmpty());
        distance=0;hp=1;assertTrue(exec.redirect(ally.id(),1,false).isEmpty());
    }
    @Test void celestialOrdersTiesAndLocksEachRecipientAcrossCastersForFifteenSeconds() {
        partyOn=true;
        var a=target(new UUID(0,1),PLAYER,.2);var b=target(new UUID(0,2),PLAYER,.2);var d=target(new UUID(0,3),PLAYER,.9);
        party.addAll(List.of(d,b,a,a));cast("celestial_blessing");
        assertEquals(List.of(owner.id(),a.id(),b.id()),shields.stream().map(Shield::target).toList());
        assertEquals(39,shields.get(1).amount());
        var other=friend(UUID.randomUUID());step(14.999);cast(actor(other,"warden","seraphim",5),"celestial_blessing");
        assertEquals(4,shields.size());step(.001);var third=friend(UUID.randomUUID());
        cast(actor(third,"warden","seraphim",5),"celestial_blessing");assertEquals(7,shields.size());
    }
    @Test void partyChangesDuringWindupAndSanctuaryReplacementUseOnlyCurrentRecipients() {
        var a=forSkill("healing_light",5);var token=start(a,"healing_light");
        var ally=target(UUID.randomUUID(),PLAYER,.2);party.add(ally);partyOn=true;step(.4);
        var heals=applied.stream().filter(v->v.kind()==Effect.HEAL).toList();
        assertEquals(ally.id(),heals.getFirst().target());assertEquals(heals.getFirst().value()*.25,heals.getLast().value(),EPS);
        step(.5);cast("sacred_shield");assertEquals(shields.getFirst().amount()*.5,shields.getLast().amount(),EPS);
        step(.5);Cast c=cast("divine_sanctuary");
        exec.execute(new Cast(UUID.randomUUID(),c.actor(),c.skill()));step(1);assertEquals(1,hits.size());assertEquals(2,effects(Effect.DR));
    }
}

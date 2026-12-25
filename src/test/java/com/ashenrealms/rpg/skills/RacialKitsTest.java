package com.ashenrealms.rpg.skills;

import java.util.*;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import static com.ashenrealms.rpg.skills.SkillPorts.*;
import static com.ashenrealms.rpg.combat.TargetKind.*;
import static org.junit.jupiter.api.Assertions.*;

class RacialKitsTest extends KitFixture {
    @ParameterizedTest @ValueSource(strings={"human_resolve","elven_focus","mountain_stance","dragon_roar",
            "predator_instinct","veil_of_shadow","celestial_blessing"})
    void eachRacialCastUsesItsOwnDynamicHook(String id) {
        Actor a=forSkill(id,5);
        switch(id) {
            case "human_resolve" -> {
                cast(a,id);cast(a,"basic_warden");assertEquals(13*2*.75*1.08,hits.getFirst().damage(),EPS);
                assertEquals(.08,effect(Effect.OUTGOING).value());
            }
            case "elven_focus" -> {
                cast(a,id);assertEquals(12,charges.getFirst());step(.5);cast(a,"healing_light");
                assertEquals(6_375_000_000L,arb.remaining(owner.id(),"healing_light"));
            }
            case "mountain_stance" -> {
                cast(a,id);assertEquals(.20,effect(Effect.DR).value());assertEquals(0,effects(Effect.KB_IMMUNE));
                assertEquals(.97,MovementSpeedResolver.ratio(a.race(),false,false,PLAYER,0));
            }
            case "dragon_roar" -> {
                var mage=actor(owner,"arcanist","drakari",5);cast(mage,"frost_nova");step(.5);cast(mage,id);
                assertEquals(14*1.2*2*1.15*1.04,hits.getLast().damage(),EPS);
                assertEquals(.35,exec.effects().strongest(mob.id(),"chill"));
                assertEquals(0,RaceModifierResolver.fireBonus("human","FIRE"));
                assertEquals(0,RaceModifierResolver.fireBonus("drakari","FROST"));
                assertEquals(-.03,RaceModifierResolver.frostResistance("drakari","FROST"));
                assertEquals(0,RaceModifierResolver.frostResistance("drakari","FIRE"));
            }
            case "predator_instinct" -> {
                cast(a,id);roll=.61;cast(a,"basic_warden");assertTrue(hits.getFirst().crit());
                assertEquals(100,RaceModifierResolver.critChance(98,true,25));assertEquals(50,a.stat("CRIT"));
                assertEquals(1.04,MovementSpeedResolver.ratio(a.race(),false,false,PLAYER,0));
            }
            case "veil_of_shadow" -> {
                cast(a,id);assertEquals(3,effect(Effect.STEALTH).seconds());assertEquals(.3,effect(Effect.TRAIL).seconds());
                assertEquals(1.5,effect(Effect.LOST_SIGHT).seconds());assertEquals(0,effects(Effect.SLOW));assertTrue(hits.isEmpty());
                assertEquals(22.5,RaceModifierResolver.dodgeCost(a.race()));step(.5);cast(a,"healing_light");
                assertEquals(18*1.12*2*1.4*1.04*.97,effect(Effect.HEAL).value(),EPS);
                step(.5);cast(a,"sacred_shield");assertEquals(22*1.12*2*1.3*1.08,shields.getFirst().amount(),EPS);
            }
            case "celestial_blessing" -> {
                cast(a,id);assertEquals(78,shields.getFirst().amount());assertEquals(5,shields.getFirst().seconds());
                assertEquals(30_000_000_000L,arb.remaining(owner.id(),id));roll=0;cast(a,"basic_warden");
                assertEquals(hits.getFirst().nonCritDamage()*1.47,hits.getFirst().damage(),EPS);
            }
            default -> fail(id);
        }
    }
    @ParameterizedTest @ValueSource(strings={"windup","basic","trap","dodge","blink","victim"})
    void veilBreaksOnceOnEachQualifyingAction(String trigger) {
        var a=actor(owner,"ranger","umbrakin",5);Cast c=cast(a,"veil_of_shadow");step(.5);
        var r=new HitReport(new HitReport.ImpactId(UUID.randomUUID(),SkillPhase.Kind.MELEE,0,owner.id()),
                "external",false,mob.id(),PLAYER,"PHYSICAL",false,false,false,false,2,0,null,false);
        arb.dodge(owner,false);assertEquals(0,effects(Effect.BREAK_STEALTH));
        switch(trigger) {
            case "windup" -> start(a,"precise_shot");case "basic" -> cast(a,"basic_ranger"); case "trap" -> cast(a,"hunter_trap");
            case "dodge" -> arb.dodge(owner,true);case "blink" -> cast(a,"shadow_step");case "victim" -> exec.incoming(c.life(),r);
        }
        exec.incoming(c.life(),r);assertEquals(1,effects(Effect.BREAK_STEALTH));assertEquals(0,exec.effects().strongest(owner.id(),"veil"));
    }
    @Test void strongestSlowCapsAndMovementFloorApplyToOneCombinedRatio() {
        assertEquals(.40,MovementSpeedResolver.ratio("dwarf",false,true,PLAYER,1));
        assertEquals(1.04*1.15*.75*.70,MovementSpeedResolver.ratio("beastfolk",true,true,BOSS,.8),EPS);
    }
    @Test void physicalAndFrostDefenseUseVictimBuffsAndRaceOnlyOnce() {
        var d=forSkill("mountain_stance",5);cast(d,"mountain_stance");step(.5);cast(actor(owner,"vanguard","dwarf",5),"iron_wall");
        var enemy=new Life(new com.ashenrealms.rpg.combat.SessionKey(mob.id(),1),1,realm);lives.put(enemy.id(),enemy);
        foes.clear();foes.add(new Target(owner.id(),PLAYER,"drakari",0,0,1000,1,1));
        cast(actor(enemy,"arcanist","human",5),"frost_nova");
        assertEquals(10*1.2*1.5*1.05*1.03*.8*.65,hits.getLast().damage(),EPS);
    }
}

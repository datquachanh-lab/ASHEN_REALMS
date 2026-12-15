package com.ashenrealms.rpg.skills;
import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.stats.*;
import org.junit.jupiter.api.Test;
import static com.ashenrealms.rpg.skills.SkillPorts.*;
import static com.ashenrealms.rpg.resources.ResourceType.*;
import static org.junit.jupiter.api.Assertions.*;
import static com.ashenrealms.rpg.combat.CombatHits.Cause.*;

class DefenseWTest extends PaperBridgeHarness {
    double armor;
    @Override public Target playerView(CombatTarget.PlayerTarget p) {
        var t=super.playerView(p);
        return new Target(t.id(),t.kind(),t.race(),armor,0,t.maxHp(),t.hpFraction(),t.distance());
    }
    HitReport incoming(CombatHits.Cause cause,double damage) {
        var attack=new CombatHits.Attack(DamageType.PHYSICAL,new DamageInput.Power(damage,0,1),
            DamageInput.Critical.disabled(),0,15,1,false,false,null);
        int n=events.size();
        pipeline.hit(defender.session(),caster.session(),cause,new CombatHits.Policy(true,false,true,true,true),false,attack,0);
        return events.subList(n,events.size()).stream().filter(e->e.targetId().equals(defender.id())).findFirst().orElseThrow();
    }
    double buff(Life l,String id) {return bridge.casts().executor().effects().strongest(l.id(),id);}
    @Test void concurrentCountersCannotLoopOrConsumePeer() {
        targetPlayer(caster);
        cast(caster,"counter_stance");cast(defender,"counter_stance");
        double sta=value(defender,STA);
        var first=incoming(DIRECT,12);var second=incoming(PROJECTILE,12);
        assertTrue(first.parried());assertFalse(second.parried());
        assertEquals(3,first.appliedHp(),1e-8);assertEquals(12,second.appliedHp(),1e-8);
        assertEquals(3,events.size());
        var reply=events.stream().filter(r->r.skillId().equals("counter_stance")).findFirst().orElseThrow();
        assertEquals(caster.id(),reply.targetId());assertFalse(reply.parried());
        assertEquals(sta+7.5,value(defender,STA),1e-8);
        assertTrue(buff(caster,"counter")>0);assertEquals(0,buff(defender,"counter"));
    }
    @Test void dotDoesNotConsumeAndProjectileWithoutLocalTargetDoesNotRiposte() {
        aim();cast(defender,"counter_stance");
        assertFalse(incoming(DOT,8).parried());assertTrue(buff(defender,"counter")>0);
        assertTrue(incoming(PROJECTILE,12).parried());
        assertEquals(0,buff(defender,"counter"));assertEquals(2,events.size());
    }
    @Test void parryExclusiveEnd() {
        cast(defender,"counter_stance");ticks(1.5);
        assertFalse(incoming(DIRECT,12).parried());assertEquals(0,buff(defender,"counter"));
    }
    @Test void noConsumptionOnIFrame() {
        cast(defender,"counter_stance");assertTrue(life.dodge(defender.session(),false,10));
        assertTrue(incoming(PROJECTILE,12).evaded());assertTrue(buff(defender,"counter")>0);
        ticks(1);assertTrue(incoming(DIRECT,12).parried());
    }
    @Test void wallExactEndSolo() {
        cast(defender,"iron_wall");assertEquals(0,life.shieldTotal(defender.session()));
        ticks(4.499999999);assertEquals(1,buff(defender,"wall-kb"));
        assertEquals(13,incoming(DIRECT,20).appliedHp(),1e-8);
        ticks(1e-9);assertEquals(0,buff(defender,"wall-kb"));
        assertEquals(20,incoming(DIRECT,20).appliedHp(),1e-8);
    }
    @Test void partyWallReducesWithoutSoloKnockbackImmunity() {
        party.add(playerView((CombatTarget.PlayerTarget)target(caster.id())));
        cast(defender,"iron_wall");assertEquals(0,buff(defender,"wall-kb"));
        assertEquals(13,incoming(DIRECT,20).appliedHp(),1e-8);
    }
    @Test void shieldSmallThenBreakAndBashDuringImmunity() {
        targetPlayer(caster);var token=start(defender,"unbreakable");
        ticks(.249999999);assertTrue(events.isEmpty());assertEquals(0,life.shieldTotal(defender.session()));
        ticks(1e-9);assertEquals(CastArbiter.State.COMMITTED,token.state());assertEquals(1,events.size());
        assertEquals("unbreakable",events.getFirst().skillId());
        double grant=pools.getMax(defender.id(),HP)*.25;
        assertEquals(grant,life.shieldTotal(defender.session()),1e-8);
        var first=incoming(DIRECT,10);
        assertEquals(0,first.appliedHp());assertEquals(0,first.appliedPoise());
        assertEquals(grant-6.5,life.shieldTotal(defender.session()),1e-8);
        var broken=incoming(DIRECT,(grant+3.5)/.65);
        assertEquals(10,broken.appliedHp(),1e-8);assertEquals(0,broken.appliedPoise());
        assertEquals(0,life.shieldTotal(defender.session()));
        targetPlayer(defender);cast(caster,"shield_bash");
        assertTrue(events.getLast().landed());assertEquals(0,events.getLast().appliedPoise());
        assertFalse(bridge.stunned(defender.id()));assertEquals(4,events.size());
        ticks(6);assertEquals(0,buff(defender,"unbreakable"));
        assertEquals(10,incoming(DIRECT,10).appliedHp(),1e-8);
    }
    @Test void pvpArmorOnceAndDebuffExpires() {
        for(double d:new double[]{10,30}) {
            var h=new DefenseWTest();h.armor=d;h.targetPlayer(h.defender);
            h.cast(h.caster,"heavy_strike");
            assertEquals(.15,h.buff(h.defender,"def-down"),1e-8);
            h.ticks(1);h.cast(h.caster,"shield_bash");
            assertEquals(15.75*150/(150+d*.85),h.events.getLast().appliedHp(),1e-8);
            h.ticks(8);h.cast(h.caster,"shield_bash");
            assertEquals(0,h.buff(h.defender,"def-down"));
            assertEquals(15.75*150/(150+d),h.events.getLast().appliedHp(),1e-8);
        }
    }
}
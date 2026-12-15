package com.ashenrealms.rpg.skills;
import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.stats.*;
import org.junit.jupiter.api.Test;
import static com.ashenrealms.rpg.resources.ResourceType.*;
import static org.junit.jupiter.api.Assertions.*;
import static com.ashenrealms.rpg.combat.CombatHits.Cause.*;

class SourceLessAJTest extends PaperBridgeHarness {
    HitReport hit(CombatHits.Cause cause,double damage) {
        var a=new CombatHits.Attack(DamageType.PHYSICAL,new DamageInput.Power(damage,0,1),
            DamageInput.Critical.disabled(),.75,cause==DOT?0:damage,1,false,false,null);
        int n=events.size();
        pipeline.hit(defender.session(),null,cause,new CombatHits.Policy(true,false,true,true,true),false,a,0);
        var received=events.subList(n,events.size()).stream().filter(e->e.targetId().equals(defender.id())).toList();
        assertEquals(1,received.size());
        var r=received.getFirst();
        assertNull(r.sourceId());
        assertEquals("legacy_"+cause.name(),r.skillId());
        return r;
    }
    @Test void directNullSourceProfile() {
        double hp=value(defender,HP);
        cast(defender,"iron_wall");
        assertEquals(3.25,hit(DIRECT,5).appliedHp(),1e-8);
        ticks(4.5);
        assertEquals(5,hit(DIRECT,5).appliedHp(),1e-8);
        assertEquals(hp-8.25,value(defender,HP),1e-8);
    }
    @Test void dotThenProjectileUnattributed() {
        aim();cast(defender,"counter_stance");
        double sta=value(defender,STA);
        assertFalse(hit(DOT,5).parried());
        assertEquals(sta,value(defender,STA));
        var r=hit(PROJECTILE,12);
        assertTrue(r.parried());assertEquals(3,r.appliedHp(),1e-8);
        assertEquals(sta+7.5,value(defender,STA),1e-8);
        assertFalse(hit(DIRECT,5).parried());
        assertEquals(sta+7.5,value(defender,STA),1e-8);
        assertEquals(3,events.size());
    }
    @Test void unattributedMeleeTriggersOnlyOneReplyToLocalMob() {
        var m=targetMob();cast(defender,"counter_stance");
        assertTrue(hit(DIRECT,12).parried());
        assertFalse(hit(DIRECT,12).parried());
        var replies=events.stream().filter(h->h.skillId().equals("counter_stance")).toList();
        assertEquals(1,replies.size());
        assertEquals(defender.id(),replies.getFirst().sourceId());
        assertEquals(m.id(),replies.getFirst().targetId());
    }
    @Test void sharedShieldFromTwoUnattributedHits() {
        aim();start(defender,"unbreakable");ticks(.25);
        double hp=value(defender,HP), grant=pools.getMax(defender.id(),HP)*.25;
        assertEquals(grant,life.shieldTotal(defender.session()),1e-8);
        for(var cause:new CombatHits.Cause[]{DIRECT,PROJECTILE}){
            var r=hit(cause,10);assertEquals(0,r.appliedHp());assertEquals(0,r.appliedPoise());
        }
        assertEquals(grant-13,life.shieldTotal(defender.session()),1e-8);
        assertEquals(hp,value(defender,HP),1e-8);
        ticks(6);assertEquals(0,life.shieldTotal(defender.session()),1e-8);
        assertEquals(10,hit(DIRECT,10).appliedHp(),1e-8);
    }
}
package com.ashenrealms.rpg.skills;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import static com.ashenrealms.rpg.skills.ActiveEffectRegistry.*;
import static com.ashenrealms.rpg.skills.SkillPorts.*;

class StunOwnerTest extends BridgeFixture {
    final ActiveEffectRegistry effects=bridge.casts().executor().effects();
    void bash(Life from) {
        aim(target(victim.id()));
        cast(from,"shield_bash");
        assertTrue(bridge.stunned(victim.id()));
    }
    void quit(Life who) {
        bridge.clearSession(who);
        life.quit(who.session());
        lives.remove(who.id());
        identities.remove(who.id());
    }
    long stun() {return life.peekStatus(victim.session(),now).stunRemainingNanos();}
    @Test void casterLeaves() {
        bash(owner);
        long duration=stun();
        assertEquals(1_200_000_000L,duration);
        quit(owner);
        now+=duration-1;
        bridge.advance();
        assertEquals(1,stun());
        assertTrue(bridge.stunned(victim.id()));
        now++;
        assertEquals(0,stun());
        assertFalse(bridge.stunned(victim.id()));
    }
    @Test void targetLeavesThenReturns() {
        bash(owner);
        quit(owner);
        quit(victim);
        var next=sessions.beginSession(victim.id());
        assertNotEquals(victim.session(),next);
        life.enter(next);
        var replacement=new Life(next,1,realm);
        lives.put(victim.id(),replacement);
        identities.put(victim.id(),new com.ashenrealms.rpg.combat.CombatTarget.PlayerTarget(next,realm.toString()));
        assertTrue(effects.peekEffects(victim,now).isEmpty());
        assertFalse(bridge.stunned(victim.id()));
        assertEquals(0,life.peekStatus(next,now).stunRemainingNanos());
    }
    @Test void sourcesKeepSeparateOriginalDeadlines() {
        var other=player();
        bash(owner);
        long firstEnd=now+stun();
        bash(other);
        quit(owner);
        quit(other);
        assertTrue(firstEnd-now>600_000_000L);
        now+=600_000_000L;
        bridge.advance();
        assertTrue(bridge.stunned(victim.id()));
        now=firstEnd;
        assertFalse(bridge.stunned(victim.id()));
    }
    @Test void detachedMarkIsStillCleanseable() {
        bash(owner);
        quit(owner);
        assertEquals(java.util.List.of("control-STUN"),effects.cleanse(victim.id(),1));
        assertFalse(bridge.stunned(victim.id()));
    }
    @Test void noScheduledActionOrBuffSurvivesCaster() {
        bash(owner);
        effects.schedule(new Key(owner,victim.id(),Kind.DOT,"dot"),.1,.1,2,true,n->fail("stale DOT"));
        effects.buff(new Key(owner,victim.id(),Kind.TEMP_BUFF,"other"),1,3,false);
        quit(owner);
        step(.1);
        assertEquals(0,effects.strongest(victim.id(),"other"));
        assertTrue(bridge.stunned(victim.id()));
    }
    @Test void mobRemainsSourceBound() {
        var mob=spawn(java.util.UUID.randomUUID(),1,com.ashenrealms.rpg.combat.TargetKind.MOB,900,120);
        aim(mob);
        cast(owner,"shield_bash");
        assertTrue(effects.strongest(mob.id(),"control-STUN")>0);
        quit(owner);
        assertEquals(0,effects.strongest(mob.id(),"control-STUN"));
    }
}

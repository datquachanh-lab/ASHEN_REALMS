package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.world.valthera.*;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import static com.ashenrealms.rpg.world.valthera.Warhound.*;
import static com.ashenrealms.rpg.world.valthera.ValtheraBehaviour.*;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraWarhoundTest extends BridgeFixture {
    final CombatTarget.NonPlayerTarget wolf=new CombatTarget.NonPlayerTarget(UUID.randomUUID(),realm.toString(),1,TargetKind.BOSS);
    final Warhound boss;
    final Brain brain=new Brain(profile());
    final ActiveEffectRegistry effects=bridge.casts().executor().effects();
    ValtheraWarhoundTest() {
        registry.spawn(wolf,1300,190,8,12);
        identities.put(wolf.id(),wolf);
        boss=registry.bindWarhound(wolf);
    }
    void hit(String clip) {
        ValtheraEffects.houndStrike(bridge,hits,victim,wolf.id(),boss,clip,31,5,6,
            ()->new CombatHits.Policy(true,false,false,false,false));
    }
    @Test void flankChainPaysWindupAndCooldown() throws Exception {
        assertEquals(190,Valthera.load().registry().get(ID).poise());
        assertEquals(FLANK,boss.choose(brain,0,4,"warden").clip());
        assertNull(brain.followFlank(4,2));
        assertEquals(0,brain.advance(5));
        assertNull(brain.followFlank(6,8));
        assertEquals(JAW,brain.followFlank(12,2).clip());
        assertEquals(-1,brain.advance(17));
        assertEquals(0,brain.advance(18));
        brain.advance(25);
        assertEquals(TAIL,boss.choose(brain,35,2,"ranger").clip());
    }
    @Test void meleeBiteThenFrenzyExpires() {
        assertEquals(JAW,boss.choose(brain,0,3,"vanguard").clip());
        brain.advance(20);
        assertEquals(HOWL,boss.choose(brain,21,6,"vanguard").clip());
        boss.howl();
        assertEquals(1.25,boss.power());
        step(7);
        assertEquals(1,boss.power());
    }
    @Test void interruptHowl() {
        boss.choose(brain,0,6,"ranger");
        brain.advance(20);
        assertEquals(HOWL,boss.choose(brain,21,6,"ranger").clip());
        mobs.control(wolf,new CcInput(CcInput.Kind.HARD_CC,1,true,0,60));
        assertTrue(boss.disrupted());
        boss.howl();
        assertEquals(1,boss.power());
    }
    @Test void naturalEndKeepsScentUntilSixSeconds() {
        hit(JAW);
        assertEquals(1.15,boss.speed(victim));
        assertEquals(1,boss.speed(owner));
        for(int i=0;i<10;i++) step(.5);
        assertEquals(10,reports.stream().filter(r->r.phaseKind()==SkillPhase.Kind.DOT).count());
        assertTrue(effects.cleanse(victim.id(),2).isEmpty());
        assertEquals(victim,boss.prey());
        step(1);
        assertNull(boss.prey());
        assertFalse(boss.exposed());
    }
    @Test void explicitCleanseOpensWindowAndCancelsDot() {
        hit(TAIL);
        assertEquals(.30,effects.strongest(victim.id(),"valthera-slow"));
        effects.cleanse(victim.id(),2);
        assertNull(boss.prey());
        assertEquals(0,registry.snapshot(wolf).orElseThrow().armor());
        step(1.199);
        assertNull(boss.choose(brain,23,2,"ranger"));
        step(.001);
        assertEquals(8,registry.snapshot(wolf).orElseThrow().armor());
        assertEquals(1,reports.size());
    }
    @Test void otherPreyAndOldLifeCannotExpose() {
        hit(JAW);
        boss.mark(owner);
        effects.cleanse(victim.id(),2);
        assertEquals(owner,boss.prey());
        hit(JAW);
        lives.remove(victim.id());
        effects.cleanse(victim.id(),2);
        assertFalse(boss.exposed());
    }
    @Test void dodgeOpensOnlyOnBite() {
        assertTrue(life.dodge(victim.session(),false,0));
        hit(TAIL);
        assertFalse(boss.exposed());
        hit(JAW);
        assertTrue(boss.exposed());
        assertNull(boss.prey());
    }
    @Test void counterDoesNotBleed() {
        aim(target(owner.id()));
        cast(victim,"counter_stance");
        hit(JAW);
        assertTrue(reports.stream().anyMatch(HitReport::parried));
        assertNull(boss.prey());
        assertFalse(boss.exposed());
    }
}

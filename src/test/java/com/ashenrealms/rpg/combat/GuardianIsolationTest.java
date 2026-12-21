package com.ashenrealms.rpg.combat;

import com.ashenrealms.rpg.combat.CombatHits.*;
import com.ashenrealms.rpg.resources.ResourceType;
import java.util.List;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class GuardianIsolationTest {
    @Test void outsiderAndParticipantCannotHitEitherWayEvenInDuel(){
        for(var cause:List.of(Cause.DIRECT,Cause.PROJECTILE,Cause.DOT)){
            for(int mask=1;mask<=3;mask++){
                for(boolean duel:List.of(true,false)){
                    var f=new Wp04CombatBridgeTest();
                    var attacker=f.open();
                    var open=new Policy(true,false,true,!duel,duel);
                    var closed=open.isolateGuardian((mask&1)!=0,(mask&2)!=0);
                    double hp=f.value(ResourceType.HP),poise=f.value(ResourceType.POISE);
                    var strike=f.hit(7,6,null);
                    assertTrue(closed.rejected());
                    assertEquals(Outcome.BLOCKED,f.hits.hit(f.key,attacker,cause,closed,false,strike,0));
                    assertEquals(hp,f.value(ResourceType.HP));
                    assertEquals(poise,f.value(ResourceType.POISE));
                    assertEquals(0,f.parries);
                    assertEquals(0,f.bonds);
                    assertEquals(0,f.deaths.get());
                    assertEquals(Outcome.APPLIED,f.hits.hit(f.key,attacker,cause,open.isolateGuardian(false,false),false,strike,0));
                    assertTrue(f.value(ResourceType.HP)<hp);
                }
            }
        }
    }

    @Test void skillCandidateEligibilityFollowsCurrentMembership(){
        var f=new Wp04CombatBridgeTest();
        var target=new CombatTarget.PlayerTarget(f.key,"floor_01_valthera");
        var hostile=new Policy(true,false,true,true,false);
        for(boolean inTrial:List.of(false,true,false)){
            var now=hostile.isolateGuardian(false,inTrial);
            var candidate=new CombatCandidate(target,2,false,now.rejected(),false,false,
                    now.exempt(),now.pvpEnabled(),true,true,true);
            assertEquals(!inTrial,candidate.eligible(target.worldId()));
            assertEquals(inTrial?0:1,CombatCandidate.select(List.of(candidate),target.worldId(),1,t->true).size());
        }
    }

    @Test void bossDamageAndPriorRulesRemainIntact(){
        var f=new Wp04CombatBridgeTest();
        assertSame(f.allowed,f.allowed.isolateGuardian(false,true));
        double hp=f.value(ResourceType.HP);
        assertTrue(f.hits.mobHit(UUID.randomUUID(),f.key,Cause.DIRECT,
                f.allowed.isolateGuardian(false,true),f.hit(7,6,null),0).landed());
        assertTrue(f.value(ResourceType.HP)<hp);
        var off=new Policy(true,false,true,false,false);
        assertTrue(off.isolateGuardian(false,false).denied());
        var rejected=new Policy(true,true,true,true,true);
        assertSame(rejected,rejected.isolateGuardian(true,false));
        var unmanaged=new Policy(false,false,true,true,false);
        assertSame(unmanaged,unmanaged.isolateGuardian(true,true));
    }
}

package com.ashenrealms.rpg.skills;
import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.stats.*;
import java.util.*;
import org.junit.jupiter.api.Test;
import static com.ashenrealms.rpg.resources.ResourceType.*;
import static org.junit.jupiter.api.Assertions.*;
import static com.ashenrealms.rpg.skills.SkillPorts.*;
import static com.ashenrealms.rpg.combat.CombatHits.Cause.*;

class DualCounterALTest extends PaperBridgeHarness {
    final CombatTarget m1=spawn(UUID.randomUUID(),1,TargetKind.MOB,800,120);
    final CombatTarget m2=spawn(UUID.randomUUID(),1,TargetKind.MOB,800,120);
    @Override public CombatCandidate inspect(Cast c,CombatTarget t,SkillPhase.Kind phase,int n) {
        return new CombatCandidate(t,t.equals(m1)?2.5:t.equals(m2)?2.6:1.95,false,false,false,false,true,false,true,true,true);
    }
    void strike(double d) {
        var attack=new CombatHits.Attack(DamageType.PHYSICAL,new DamageInput.Power(d,0,1),
            DamageInput.Critical.disabled(),.9,d,1,false,false,null);
        pipeline.hit(defender.session(),null,DIRECT,new CombatHits.Policy(true,false,true,true,true),false,attack,0);
    }
    void check(boolean reverse) {
        var rival=target(caster.id());
        if(reverse)aim(m2,m1,rival);else aim(rival,m1,m2);
        cast(caster,"counter_stance");
        ticks(.5);
        Cast reply=cast(defender,"counter_stance");
        double sta=value(defender,STA),peerSta=value(caster,STA),hp=value(defender,HP);
        strike(10);strike(10);
        assertEquals(4,events.size());
        var hits=events.stream().filter(h->h.sourceId()==null).toList();
        assertEquals(2,hits.size());
        assertTrue(hits.getFirst().parried());assertFalse(hits.getLast().parried());
        assertEquals(12.5,hp-value(defender,HP),1e-8);
        Set<UUID> targets=new HashSet<>();
        for(var e:events)if(e.sourceId()!=null){
            assertEquals(reply.id(),e.castId());
            assertEquals(defender.id(),e.sourceId());
            assertFalse(e.parried());
            assertTrue(targets.add(e.targetId()));
        }
        assertEquals(Set.of(caster.id(),m1.id()),targets);
        assertEquals(sta+7.5,value(defender,STA),1e-8);
        assertEquals(peerSta,value(caster,STA),1e-8);
        var fx=bridge.casts().executor().effects();
        assertEquals(0,fx.strongest(defender.id(),"counter"));
        assertTrue(fx.strongest(caster.id(),"counter")>0);
        ticks(1);
        assertEquals(0,fx.strongest(caster.id(),"counter"));
        assertEquals(4,events.size());
    }
    @Test void twoSimultaneousHitsThreeCandidates(){check(false);}
    @Test void reversedEnumeration(){check(true);}
}
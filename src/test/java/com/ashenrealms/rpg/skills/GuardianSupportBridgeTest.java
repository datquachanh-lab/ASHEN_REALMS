package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.combat.CombatTarget.PlayerTarget;
import com.ashenrealms.rpg.combat.CombatHits;
import com.ashenrealms.rpg.stats.*;
import java.util.*;
import org.junit.jupiter.api.Test;
import static com.ashenrealms.rpg.resources.ResourceType.HP;
import static org.junit.jupiter.api.Assertions.*;

class GuardianSupportBridgeTest extends BridgeFixture {
    private final List<Double> gains=new ArrayList<>();
    private UUID encounter=UUID.randomUUID();
    private void strike(CombatHits.Cause cause){
        hits.mobHit(encounter,victim.session(),cause,new CombatHits.Policy(true,false,false,false,false),
                new CombatHits.Attack(DamageType.TRUE,new DamageInput.Power(20,0,1),DamageInput.Critical.disabled(),
                    0,0,1,false,false,null),0);
    }
    @Test void protectionComesFromOneActualMobImpact(){
        ally();
        cast(owner,"guardian_bond");
        var events=new ArrayList<CombatHits.Protection>();
        var close=hits.observeProtection(events::add);
        double hp=pool(owner,HP);
        strike(CombatHits.Cause.DIRECT);
        strike(CombatHits.Cause.PROJECTILE);
        assertEquals(2,events.size());
        assertEquals(10,hp-pool(owner,HP),1e-8);
        for(var e:events){
            assertEquals(victim.session(),e.ally());
            assertEquals(owner.session(),e.protector());
            assertEquals(encounter,e.primary().sourceId());
            assertEquals(encounter,e.redirected().sourceId());
            assertEquals(e.primary().castId(),e.redirected().castId());
            assertEquals(5,e.redirected().appliedHp(),1e-8);
            assertEquals(15,e.primary().appliedHp(),1e-8);
        }
        strike(CombatHits.Cause.DOT);
        vanilla(victim,1,0);
        assertEquals(2,events.size());
        close.run();
        strike(CombatHits.Cause.DIRECT);
        assertEquals(2,events.size());
    }
    @Test void noCreditWhenShieldAbsorbsEntireTransfer(){
        ally();
        var bond=cast(owner,"guardian_bond");
        bridge.shield(bond,owner.id(),UUID.randomUUID(),10,2);
        var events=new ArrayList<CombatHits.Protection>();
        hits.observeProtection(events::add);
        double hp=pool(owner,HP);
        strike(CombatHits.Cause.DIRECT);
        assertEquals(hp,pool(owner,HP));
        assertTrue(events.isEmpty());
        assertTrue(reports.stream().anyMatch(r->r.skillId().equals("legacy_BOND")));
    }
    @Override public UUID encounter(SkillPorts.Life owner,UUID target){return encounter;}
    @Test void sameGroupCannotCarryBondIntoNextFight(){
        ally();
        cast(owner,"guardian_bond");
        assertTrue(bridge.casts().executor().redirect(victim.id(),10,false).isPresent());
        encounter=UUID.randomUUID();
        assertTrue(bridge.casts().executor().redirect(victim.id(),10,false).isEmpty());
    }
    @Override public void supported(SkillPorts.Cast cast,UUID id,double gain){
        assertEquals(owner,cast.life());
        assertEquals(victim.id(),id);
        gains.add(gain);
    }
    private void ally(){party.add(playerView((PlayerTarget)target(victim.id())));}
    @Test void healCreditsActualDeltaOnly(){
        vanilla(victim,5,0);
        double before=pool(victim,HP);
        ally();
        cast(owner,"healing_light");
        assertTrue(pool(victim,HP)>before);
        assertEquals(List.of(pool(victim,HP)-before),gains);
    }
    @Test void overhealIsNotSupport(){
        ally();
        cast(owner,"healing_light");
        assertTrue(gains.isEmpty());
    }
    @Test void shieldCreditsOnlyNewCapacity(){
        ally();
        var cast=cast(owner,"sacred_shield");
        assertEquals(1,gains.size());
        assertTrue(gains.getFirst()>0);
        bridge.shield(cast,victim.id(),UUID.randomUUID(),gains.getFirst(),2);
        assertEquals(1,gains.size());
    }
    @Test void soloShieldIsNotSupport(){
        cast(owner,"sacred_shield");
        assertTrue(gains.isEmpty());
    }
}

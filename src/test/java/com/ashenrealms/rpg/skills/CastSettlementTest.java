package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.combat.StaggerResult;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import static com.ashenrealms.rpg.skills.SkillPorts.*;
import static org.junit.jupiter.api.Assertions.*;

class CastSettlementTest extends KitFixture {
    static final StaggerResult BREAK=new StaggerResult(true,1_000_000_000L,0,true,.5,2_000_000_000L);
    @ParameterizedTest @ValueSource(strings={"commit","dodge","stagger","quit","death","world","close"})
    void firstTerminalOutcomeOwnsQuoteAndAllReplays(String outcome) {
        String id="heavy_strike";
        var a=forSkill(id,5);
        var token=start(a,id);
        assertTrue(arb.start(a,3,id).isEmpty());
        assertEquals(.5,arb.windupPoiseDr(owner.session()));
        assertEquals(1,holds.size());
        arb.dodge(owner,false);
        arb.stagger(owner,new StaggerResult(false,0,0,false,0,0));
        assertEquals(CastArbiter.State.WINDUP,token.state());
        inSettle=()->{arb.commit(token);arb.dodge(owner,true);arb.stagger(owner,BREAK);};
        switch(outcome) {
            case "commit" -> step(.55); case "dodge" -> arb.dodge(owner,true); case "stagger" -> arb.stagger(owner,BREAK);
            case "quit" -> arb.clearSession(owner); case "death" -> arb.onDeath(owner);
            case "world" -> {lives.remove(owner.id());step(.55);} case "close" -> arb.close();
        }
        long cd=arb.remaining(owner.id(),id);
        arb.commit(token); arb.stagger(owner,BREAK); arb.dodge(owner,true);
        assertTrue(holds.isEmpty()); assertEquals(1,charges.size());
        assertEquals(0,arb.windupPoiseDr(owner.session()));
        assertEquals(switch(outcome){case "commit" -> (double)token.quote();case "stagger" -> token.quote()*.5;default -> 0.;},charges.getFirst());
        assertEquals(outcome.equals("commit")?1:0,hits.size());
        switch(outcome) {
            case "commit" -> assertTrue(cd>2_000_000_000L);
            case "dodge" -> assertEquals(1_500_000_000L,cd);
            case "stagger" -> assertEquals(2_000_000_000L,cd);
            default -> assertEquals(0,cd);
        }
    }
    @Test void admissionAndReentrantShutdownReleaseOnlyTheAcceptedHold() {
        var a=forSkill("heavy_strike",5);
        assertTrue(arb.start(a,1,"heavy_strike").isEmpty()); assertTrue(arb.start(a,2,"arcane_bolt").isEmpty());
        denied=true; assertTrue(arb.start(a,3,"heavy_strike").isEmpty()); assertTrue(holds.isEmpty());
        denied=false; inReserve=()->{assertTrue(arb.start(a,3,"heavy_strike").isEmpty());arb.close();};
        assertTrue(arb.start(a,3,"heavy_strike").isEmpty());
        assertEquals(java.util.List.of(0.),charges); assertTrue(hits.isEmpty()); assertTrue(holds.isEmpty());
    }
    @Test void elvenFocusSurvivesCancellationAndIsConsumedAtCommit() {
        Actor elf=actor(owner,"vanguard","high_elf",5); cast(elf,"elven_focus"); step(.5);
        start(elf,"heavy_strike"); arb.dodge(owner,true); step(1.5);
        start(elf,"heavy_strike"); arb.stagger(owner,BREAK); step(2);
        cast(elf,"heavy_strike");
        assertEquals(Math.round(CATALOG.get("heavy_strike").cooldownSec()*.85e9),arb.remaining(owner.id(),"heavy_strike"));
        assertTrue(arb.remaining(owner.id(),"elven_focus")>0);
    }

    @Test void dodgeChargesItsOwnPoolOnceAndLeavesTheReservedSkillFree() {
        double stamina=50;
        var token=start(forSkill("heavy_strike",5),"heavy_strike");
        double dodgeCost=RaceModifierResolver.dodgeCost("human");
        if (stamina>=dodgeCost) { stamina-=dodgeCost; last=java.util.OptionalLong.of(now); arb.dodge(owner,true); }
        arb.commit(token);arb.dodge(owner,true);step(.55);
        assertEquals(25,stamina);assertEquals(java.util.List.of(0.),charges);assertTrue(hits.isEmpty());
    }

    @Test void delayedTerminalCallbacksCannotSettleTheNextWindup() {
        var actor=forSkill("heavy_strike",5);
        var first=start(actor,"heavy_strike"); arb.dodge(first,true);
        step(1.5);var second=start(actor,"heavy_strike");
        arb.stagger(first,BREAK);arb.commit(first);arb.dodge(first,true);
        assertEquals(CastArbiter.State.WINDUP,second.state());
        assertEquals(1,holds.size()); assertEquals(java.util.List.of(0.),charges);
        step(.55);assertEquals(CastArbiter.State.COMMITTED,second.state());assertEquals(1,hits.size());
    }
}

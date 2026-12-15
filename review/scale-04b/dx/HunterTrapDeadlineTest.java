package com.ashenrealms.rpg.skills;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

final class HunterTrapDeadlineTest extends PaperBridgeHarness {
    double mark(String name){return skills.casts().executor().effects().strongest(defender.id(),name);}
    long left(){return life.peekStatus(defender.session(),now).rootRemainingNanos();}
    void quit(){
        skills.clearSession(caster);
        life.quit(caster.session());
        assertTrue(sessions.endSession(caster.id(),caster.session().sessionEpoch()));
    }
    void arm(){
        targetPlayer(defender);
        cast(caster,"hunter_trap");
        step(.599);
        assertEquals(0,left());
        assertEquals(0,mark("control-ROOT"));
        assertTrue(events.isEmpty());
    }
    void trigger(){
        arm();step(.001);aim();
        assertEquals(1,events.size());
        assertEquals(1800000000L,left());
        assertEquals(1,mark("control-ROOT"));
        assertEquals(1,mark("trapped"));
        assertEquals(.15,mark("exposed"));
        assertFalse(life.staggered(defender.session()));
    }
    @Test void quitBeforeContactCannotRoot(){
        arm();quit();step(.001);step(1);
        assertEquals(0,left());
        assertEquals(0,mark("control-ROOT"));
        assertTrue(events.isEmpty());
        assertTrue(life.dodge(defender.session(),false,0));
    }
    @Test void landedRootOnlySurvivesUntilOriginalDeadline(){
        trigger();quit();step(.3);
        assertEquals(0,mark("trapped"));
        assertEquals(0,mark("exposed"));
        assertEquals(1500000000L,left());
        now+=left()-1;
        assertEquals(1,mark("control-ROOT"));
        assertFalse(life.dodge(defender.session(),false,0));
        now++;
        assertEquals(0,mark("control-ROOT"));
        assertEquals(0,left());
        assertTrue(life.dodge(defender.session(),false,0));
    }
    @Test void cleanseRemovesOnlyTwoOldest(){
        trigger();cast(defender,"purifying_wave");
        assertEquals(0,mark("control-ROOT"));
        assertEquals(0,mark("trapped"));
        assertEquals(.15,mark("exposed"));
        assertEquals(0,left());
        assertTrue(life.dodge(defender.session(),false,0));
    }
    @Test void cleanseAfterQuitRemovesRootAndDoesNotResetDr(){
        trigger();quit();cast(defender,"purifying_wave");
        assertEquals(0,mark("control-ROOT"));
        assertEquals(0,left());
        step(1.6);targetPlayer(defender);
        cast(player(),"hunter_trap");step(.6);
        assertEquals(900000000L,left());
        assertEquals(1,mark("control-ROOT"));
    }
}

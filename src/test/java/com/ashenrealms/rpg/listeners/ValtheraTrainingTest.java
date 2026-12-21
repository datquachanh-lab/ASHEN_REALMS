package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.skills.HitReport;
import com.ashenrealms.rpg.skills.SkillPhase;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

import java.util.UUID;

import static com.ashenrealms.rpg.listeners.ValtheraTraining.Result.*;
import static com.ashenrealms.rpg.listeners.ValtheraTraining.Step.*;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraTrainingTest {
    private final ValtheraTraining training = new ValtheraTraining();
    private final Life life = new Life(new SessionKey(UUID.randomUUID(), 1), 1, UUID.randomUUID());

    @Test void directionsRetireWithLifeWithoutAwardingAnObjective(){
        String road="Test trail";
        String first=training.fieldHint(life,1,true,road);
        assertTrue(first.contains("0/2") && first.contains(road) && first.contains("an toàn"));
        assertEquals(STARTED,training.advance(life,1,INTRO));
        assertEquals(NEED_BLADE,training.advance(life,1,DODGE));
        assertTrue(training.fieldHint(life,1,false,road).contains(road));
        assertNull(training.fieldHint(life,2,false,road));
        training.retire(life);
        Life revived=new Life(life.session(),2,life.world());
        assertEquals(first,training.fieldHint(revived,1,true,road));
        assertEquals(NEED_DODGE,training.advance(revived,1,BLADE));
        assertFalse(training.fieldHint(revived,1,true,road).contains(road));
        assertEquals(SUBMIT,training.advance(revived,1,DODGE));
        assertEquals(training.hint(revived,1),training.fieldHint(revived,1,true,road));
    }

    @ParameterizedTest @ValueSource(booleans = {true, false})
    void eitherOrderAndNoRepeat(boolean dodgeFirst) {
        var a = dodgeFirst ? DODGE : BLADE;
        var b = dodgeFirst ? BLADE : DODGE;
        assertEquals(STARTED, training.advance(life, 1, INTRO));
        assertEquals(NONE, training.advance(life, 1, INTRO));
        assertEquals(dodgeFirst ? NEED_BLADE : NEED_DODGE, training.advance(life, 1, a));
        assertEquals(NONE, training.advance(life, 1, a));
        assertEquals(SUBMIT, training.advance(life, 1, b));
        assertEquals(NONE, training.advance(life, 1, a));
        assertEquals(NONE, training.advance(life, 1, b));
    }

    @ParameterizedTest @ValueSource(booleans = {true, false})
    void journalDoesNotAdvanceOrConfirmTraining(boolean dodgeFirst) {
        assertTrue(training.hint(life, 1).contains("0/2"));
        assertEquals(STARTED, training.advance(life, 1, INTRO));
        training.advance(life, 1, dodgeFirst ? DODGE : BLADE);
        String hint = training.hint(life, 1);
        assertTrue(hint.contains("1/2"));
        assertTrue(hint.contains(dodgeFirst ? "quái thường" : "nhấn F"));
        assertEquals(hint, training.hint(life, 1));
        assertEquals(SUBMIT, training.advance(life, 1, dodgeFirst ? BLADE : DODGE));
        assertTrue(training.hint(life, 1).contains("Chưa xác nhận"));
        assertEquals(NONE, training.advance(life, 1, BLADE));
    }

    @Test void journalIsScopedToGenerationAndLife() {
        training.advance(life, 1, DODGE);
        assertNull(training.hint(life, 2));
        assertNull(training.hint(null, 1));
        assertNull(training.hint(life, 0));
        for (Life other : new Life[] {
                new Life(life.session(), 2, life.world()),
                new Life(life.session(), 1, UUID.randomUUID()),
                new Life(new SessionKey(life.id(), 2), 1, life.world())
        }) assertTrue(training.hint(other, 1).contains("0/2"));
        training.retire(life);
        assertTrue(training.hint(life, 1).contains("0/2"));
    }

    @Test void isolatesLifeSessionWorldAndGeneration() {
        assertEquals(NONE, training.advance(life, 0, DODGE));
        assertEquals(NEED_DODGE, training.advance(life, 2, BLADE));
        assertEquals(NONE, training.advance(life, 1, DODGE));
        for (var different : new Life[] {
                new Life(life.session(), 2, life.world()),
                new Life(life.session(), 1, UUID.randomUUID()),
                new Life(new SessionKey(life.id(), 2), 1, life.world()),
                new Life(new SessionKey(UUID.randomUUID(), 1), 1, life.world())
        }) assertEquals(NEED_BLADE, training.advance(different, 2, DODGE));
        training.retire(life);
        assertEquals(NEED_BLADE, training.advance(life, 2, DODGE));
    }

    @ParameterizedTest
    @ValueSource(strings = {"valid","pvp","boss","other","blocked","evade","parry","zero","nan","spell","notBasic"})
    void requiresConfirmedMobDamage(String test) {
        var key = new HitReport.ImpactId(UUID.randomUUID(), SkillPhase.Kind.MELEE, 0, UUID.randomUUID());
        var hit = new HitReport(key, test.equals("spell") ? "heavy_strike" : "tutorial_blade",
                !test.equals("notBasic"), test.equals("other") ? UUID.randomUUID() : life.id(),
                test.equals("pvp") ? TargetKind.PLAYER : test.equals("boss") ? TargetKind.BOSS : TargetKind.MOB,
                "PHYSICAL", test.equals("blocked"), test.equals("evade"), test.equals("parry"), false,
                test.equals("nan") ? Double.NaN : test.equals("zero") ? 0 : 1, 0, new StaggerResult(false, 0, 0, false, 0, 0), false);
        assertEquals(test.equals("valid"), ValtheraTraining.counts(life, hit));
    }
}

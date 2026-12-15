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
